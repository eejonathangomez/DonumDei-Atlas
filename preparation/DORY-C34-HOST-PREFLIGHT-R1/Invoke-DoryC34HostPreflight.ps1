<#
.SYNOPSIS
    Read-only consolidated host safety preflight for Gate C.3.4 R2.
.DESCRIPTION
    Inspects Hyper-V VMs, Gateway GUID, Gateway EFI firmware boot order and Secure Boot,
    virtual switches, VM/host network adapters and MACs, Gateway DVD controller/location
    and emptiness, VHDX attachments, R2 ISO size/SHA-256, local and freshly fetched
    published DORY STOP state (via git ls-remote + git fetch), external/unknown disk
    attachment state, and unexpected additional infrastructure.
    Strictly read-only; never escalates privileges, starts/stops VMs, or mutates files.
    Fail-closed exit codes: 0 = PASS, 1 = FAIL, 2 = UNKNOWN.
#>
[CmdletBinding()]
param(
    [string]$ControlRepoPath = 'C:\Users\eejon\OneDrive\Desktop\DORY_LOOP_CONTROL',
    [string]$R2IsoPath = 'C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso',
    [string]$ExpectedR2IsoSha256 = 'CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D',
    [long]$ExpectedR2IsoSize = 71680,
    [string]$ExpectedGatewayGuid = '9a6e591c-73ed-4e47-be52-763723eafae4',
    [string]$FixtureJsonPath = '',
    [string]$JsonOutputPath = ''
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function New-CheckResult {
    param(
        [string]$Id,
        [string]$Name,
        [ValidateSet('PASS', 'FAIL', 'UNKNOWN')]
        [string]$Status,
        [string]$Summary,
        $Observed = $null,
        [string]$Command = '',
        [string]$ErrorDetail = ''
    )
    return [ordered]@{
        id           = $Id
        name         = $Name
        status       = $Status
        summary      = $Summary
        observed     = $Observed
        command      = $Command
        error_detail = $ErrorDetail
    }
}

function Normalize-Mac {
    param([string]$Mac)
    if ([string]::IsNullOrWhiteSpace($Mac)) { return '' }
    return ($Mac -replace '[:-]', '').ToUpperInvariant()
}

function Get-OptionalProp {
    param(
        $Obj,
        [string]$Name
    )
    if ($null -eq $Obj) { return $null }
    if ($Obj -is [System.Collections.IDictionary]) {
        if ($Obj.Contains($Name)) { return $Obj[$Name] }
        return $null
    }
    $prop = $Obj.PSObject.Properties[$Name]
    if ($null -ne $prop) { return $prop.Value }
    return $null
}

function Get-PrivilegeContext {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    $il = 'Unknown'
    try {
        $who = (& whoami /groups 2>$null | Out-String)
        if ($who -match 'S-1-16-12288') { $il = 'High' }
        elseif ($who -match 'S-1-16-8192') { $il = 'Medium' }
        elseif ($who -match 'S-1-16-16384') { $il = 'System' }
        elseif ($who -match 'S-1-16-4096') { $il = 'Low' }
    } catch {
        $il = 'Unknown'
    }
    return [ordered]@{
        user            = $identity.Name
        is_admin        = $isAdmin
        integrity_level = $il
    }
}

function Get-LiveHostSnapshot {
    $snap = [ordered]@{
        mode                   = 'LIVE'
        script_path            = $PSCommandPath
        privilege_context      = (Get-PrivilegeContext)
        vms                    = $null
        vms_error              = $null
        gateway_firmware       = $null
        gateway_firmware_error = $null
        switches               = $null
        switches_error         = $null
        vm_adapters            = $null
        vm_adapters_error      = $null
        host_adapters          = $null
        host_adapters_error    = $null
        gateway_dvd            = $null
        gateway_dvd_error      = $null
        all_dvds               = $null
        all_dvds_error         = $null
        vhdx                   = $null
        vhdx_error             = $null
        r2_iso                 = $null
        r2_iso_error           = $null
        control                = [ordered]@{
            local_stop           = $null
            local_stop_error     = $null
            published_stop       = $null
            published_stop_err   = $null
            remote_main_sha      = $null
            fetched_main_sha     = $null
            live_remote_verified = $false
            ready_present        = $null
            sync_stop_present    = $null
            auto_ready_present   = $null
        }
        disks                  = $null
        disks_error            = $null
        volumes                = $null
        volumes_error          = $null
    }

    try {
        $rows = @(Get-VM -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                name       = $_.Name
                id         = $_.Id.ToString().ToLowerInvariant()
                state      = $_.State.ToString()
                generation = $_.Generation
            }
        })
        $snap.vms = $rows
    } catch {
        $snap.vms_error = $_.Exception.Message
    }

    try {
        $fw = Get-VMFirmware -VMName 'DORY-Pilot-Gateway' -ErrorAction Stop
        $bootRows = @($fw.BootOrder | ForEach-Object {
            [ordered]@{
                boot_type     = $_.BootType.ToString()
                description   = [string]$_.Description
                firmware_path = [string]$_.FirmwarePath
            }
        })
        $snap.gateway_firmware = [ordered]@{
            secure_boot                   = $fw.SecureBoot.ToString()
            secure_boot_template          = [string]$fw.SecureBootTemplate
            preferred_network_boot        = $fw.PreferredNetworkBootProtocol.ToString()
            boot_order                    = $bootRows
        }
    } catch {
        $snap.gateway_firmware_error = $_.Exception.Message
    }

    try {
        $rows = @(Get-VMSwitch -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                name        = $_.Name
                switch_type = $_.SwitchType.ToString()
            }
        })
        $snap.switches = $rows
    } catch {
        $snap.switches_error = $_.Exception.Message
    }

    try {
        $rows = @(Get-VMNetworkAdapter -VMName * -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                vm_name     = $_.VMName
                name        = $_.Name
                switch_name = if ($null -eq $_.SwitchName) { '' } else { [string]$_.SwitchName }
                mac_address = Normalize-Mac $_.MacAddress
            }
        })
        $snap.vm_adapters = $rows
    } catch {
        $snap.vm_adapters_error = $_.Exception.Message
    }

    try {
        $rows = @(Get-NetAdapter -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                name        = $_.Name
                description = $_.InterfaceDescription
                status      = $_.Status.ToString()
                mac_address = Normalize-Mac $_.MacAddress
            }
        })
        $snap.host_adapters = $rows
    } catch {
        $snap.host_adapters_error = $_.Exception.Message
    }

    try {
        $allDvdRows = @(Get-VMDvdDrive -VMName * -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                vm_name             = $_.VMName
                controller_type     = $_.ControllerType.ToString()
                controller_number   = $_.ControllerNumber
                controller_location = $_.ControllerLocation
                path                = if ($null -eq $_.Path) { '' } else { [string]$_.Path }
            }
        })
        $snap.all_dvds = $allDvdRows
        $snap.gateway_dvd = @($allDvdRows | Where-Object { $_.vm_name -eq 'DORY-Pilot-Gateway' })
    } catch {
        $snap.gateway_dvd_error = $_.Exception.Message
        $snap.all_dvds_error = $_.Exception.Message
    }

    try {
        $rows = @(Get-VMHardDiskDrive -VMName * -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                vm_name             = $_.VMName
                controller_type     = $_.ControllerType.ToString()
                controller_number   = $_.ControllerNumber
                controller_location = $_.ControllerLocation
                path                = [string]$_.Path
            }
        })
        $snap.vhdx = $rows
    } catch {
        $snap.vhdx_error = $_.Exception.Message
    }

    try {
        if (-not (Test-Path -LiteralPath $R2IsoPath -PathType Leaf)) {
            $snap.r2_iso_error = "File not found: $R2IsoPath"
        } else {
            $item = Get-Item -LiteralPath $R2IsoPath -ErrorAction Stop
            $hash = (Get-FileHash -LiteralPath $R2IsoPath -Algorithm SHA256 -ErrorAction Stop).Hash.ToUpperInvariant()
            $snap.r2_iso = [ordered]@{
                path            = $item.FullName
                size_bytes      = [long]$item.Length
                sha256          = $hash
                last_write_time = $item.LastWriteTime.ToString('o')
            }
        }
    } catch {
        $snap.r2_iso_error = $_.Exception.Message
    }

    try {
        $stopPath = Join-Path $ControlRepoPath 'v2\STOP'
        if (-not (Test-Path -LiteralPath $stopPath -PathType Leaf)) {
            $snap.control.local_stop_error = "Missing local v2/STOP at $stopPath"
        } else {
            $snap.control.local_stop = ((Get-Content -LiteralPath $stopPath -Raw -ErrorAction Stop).Trim())
        }
        $snap.control.ready_present = Test-Path -LiteralPath (Join-Path $ControlRepoPath 'v2\READY')
        $snap.control.sync_stop_present = Test-Path -LiteralPath (Join-Path $ControlRepoPath 'v2\SYNC_STOP')
        $snap.control.auto_ready_present = Test-Path -LiteralPath (Join-Path $ControlRepoPath 'v2\AUTO-READY')
    } catch {
        $snap.control.local_stop_error = $_.Exception.Message
    }

    try {
        $lsRemoteOut = & git -C $ControlRepoPath ls-remote --heads origin main 2>&1
        if ($LASTEXITCODE -ne 0) {
            $snap.control.published_stop_err = "git ls-remote failed: $(($lsRemoteOut | Out-String).Trim())"
        } else {
            $lsLine = (($lsRemoteOut | Out-String).Trim() -split "`r?`n" | Where-Object { $_ -match 'refs/heads/main$' } | Select-Object -First 1)
            if ([string]::IsNullOrWhiteSpace($lsLine)) {
                $snap.control.published_stop_err = 'git ls-remote did not return refs/heads/main'
            } else {
                $remoteSha = ($lsLine -split '\s+')[0].Trim()
                $snap.control.remote_main_sha = $remoteSha
                $fetchOut = & git -C $ControlRepoPath fetch --quiet origin main 2>&1
                if ($LASTEXITCODE -ne 0) {
                    $snap.control.published_stop_err = "git fetch origin main failed: $(($fetchOut | Out-String).Trim())"
                } else {
                    $fetchedSha = ((& git -C $ControlRepoPath rev-parse origin/main 2>&1 | Out-String).Trim())
                    $snap.control.fetched_main_sha = $fetchedSha
                    $pubOut = & git -C $ControlRepoPath show "${remoteSha}:v2/STOP" 2>&1
                    if ($LASTEXITCODE -ne 0) {
                        $snap.control.published_stop_err = ($pubOut | Out-String).Trim()
                    } else {
                        $snap.control.published_stop = (($pubOut | Out-String).Trim())
                        $snap.control.live_remote_verified = ($remoteSha -eq $fetchedSha)
                    }
                }
            }
        }
    } catch {
        $snap.control.published_stop_err = $_.Exception.Message
    }

    try {
        $rows = @(Get-Disk -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                number             = $_.Number
                friendly_name      = $_.FriendlyName
                bus_type           = $_.BusType.ToString()
                operational_status = $_.OperationalStatus.ToString()
                size_bytes         = [long]$_.Size
            }
        })
        $snap.disks = $rows
    } catch {
        $snap.disks_error = $_.Exception.Message
    }

    try {
        $rows = @(Get-Volume -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                drive_letter = if ($null -eq $_.DriveLetter) { '' } else { [string]$_.DriveLetter }
                label        = if ($null -eq $_.FileSystemLabel) { '' } else { [string]$_.FileSystemLabel }
                drive_type   = $_.DriveType.ToString()
                size_bytes   = [long]$_.Size
            }
        })
        $snap.volumes = $rows
    } catch {
        $snap.volumes_error = $_.Exception.Message
    }

    return $snap
}

function Evaluate-PreflightSnapshot {
    param($Snap)

    $checks = New-Object System.Collections.Generic.List[object]
    $requiredVms = @('DORY-Pilot-Staging', 'DORY-Pilot-Gateway', 'DORY-Pilot-Worker', 'DORY-Recovery-Test')
    $allowedSwitches = @('DORY-Pilot-Private', 'Default Switch')

    $expectedVmIds = @{
        'DORY-Pilot-Gateway' = $ExpectedGatewayGuid.ToLowerInvariant()
        'DORY-Pilot-Staging' = '11fa58ec-d3e2-4f35-b450-33cab4e990ac'
        'DORY-Pilot-Worker'  = 'b427c316-ba98-4a38-93aa-2aed713f8983'
        'DORY-Recovery-Test' = 'fc9d6546-2baf-4d00-9f11-d4520a86c41d'
    }

    # 1. All four VM power states, generations, and no unauthorized extra VMs
    if ($Snap.vms_error -or $null -eq $Snap.vms) {
        $checks.Add((New-CheckResult -Id 'vm_power_states' -Name 'All four VM power states (Off)' -Status 'UNKNOWN' `
            -Summary 'Unable to query Hyper-V VMs' -Observed $null `
            -Command 'Get-VM' `
            -ErrorDetail ([string]$Snap.vms_error)))
    } else {
        $byName = @{}
        $dupNames = New-Object System.Collections.Generic.List[string]
        foreach ($vm in @($Snap.vms)) {
            if ($byName.ContainsKey($vm.name)) { $dupNames.Add($vm.name) }
            $byName[$vm.name] = $vm
        }
        $missing = @($requiredVms | Where-Object { -not $byName.ContainsKey($_) })
        $notOff = @($requiredVms | Where-Object { $byName.ContainsKey($_) -and $byName[$_].state -ne 'Off' })
        $badGen = @($requiredVms | Where-Object { $byName.ContainsKey($_) -and $byName[$_].generation -ne 2 })
        $badId = @($requiredVms | Where-Object { $byName.ContainsKey($_) -and ($byName[$_].id.ToLowerInvariant() -ne $expectedVmIds[$_]) })
        $extraVms = @($Snap.vms | Where-Object { $requiredVms -notcontains $_.name } | ForEach-Object { $_.name })
        if ($missing.Count -gt 0 -or $notOff.Count -gt 0 -or $badGen.Count -gt 0 -or $badId.Count -gt 0 -or $extraVms.Count -gt 0 -or $dupNames.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'vm_power_states' -Name 'All four VM power states (Off)' -Status 'FAIL' `
                -Summary ("Missing: [{0}]; Not Off: [{1}]; BadGen: [{2}]; BadId: [{3}]; Extra: [{4}]; Dup: [{5}]" -f ($missing -join ','), ($notOff -join ','), ($badGen -join ','), ($badId -join ','), ($extraVms -join ','), ($dupNames -join ',')) `
                -Observed $Snap.vms -Command 'Get-VM'))
        } else {
            $checks.Add((New-CheckResult -Id 'vm_power_states' -Name 'All four VM power states (Off)' -Status 'PASS' `
                -Summary 'Exact 4 required Gen-2 VMs exist with expected GUIDs and are Off' -Observed $Snap.vms -Command 'Get-VM'))
        }
    }

    # 2. Gateway GUID
    if ($Snap.vms_error -or $null -eq $Snap.vms) {
        $checks.Add((New-CheckResult -Id 'gateway_guid' -Name 'DORY-Pilot-Gateway GUID' -Status 'UNKNOWN' `
            -Summary 'Gateway GUID could not be read' -Command 'Get-VM' `
            -ErrorDetail ([string]$Snap.vms_error)))
    } else {
        $gw = @($Snap.vms | Where-Object { $_.name -eq 'DORY-Pilot-Gateway' })
        if ($gw.Count -ne 1) {
            $checks.Add((New-CheckResult -Id 'gateway_guid' -Name 'DORY-Pilot-Gateway GUID' -Status 'FAIL' `
                -Summary "Expected 1 DORY-Pilot-Gateway VM, found $($gw.Count)" -Observed $gw))
        } elseif ($gw[0].id.ToLowerInvariant() -ne $ExpectedGatewayGuid.ToLowerInvariant()) {
            $checks.Add((New-CheckResult -Id 'gateway_guid' -Name 'DORY-Pilot-Gateway GUID' -Status 'FAIL' `
                -Summary "Gateway GUID $($gw[0].id) != expected $ExpectedGatewayGuid" -Observed $gw[0]))
        } else {
            $checks.Add((New-CheckResult -Id 'gateway_guid' -Name 'DORY-Pilot-Gateway GUID' -Status 'PASS' `
                -Summary "Gateway GUID matches $ExpectedGatewayGuid" -Observed $gw[0]))
        }
    }

    # 3. Gateway EFI firmware & boot order
    $gwFw = Get-OptionalProp -Obj $Snap -Name 'gateway_firmware'
    $gwFwErr = Get-OptionalProp -Obj $Snap -Name 'gateway_firmware_error'
    if ($gwFwErr -or $null -eq $gwFw) {
        $checks.Add((New-CheckResult -Id 'gateway_firmware' -Name 'DORY-Pilot-Gateway EFI firmware & boot order' -Status 'UNKNOWN' `
            -Summary 'Unable to query DORY-Pilot-Gateway EFI firmware' -Command 'Get-VMFirmware -VMName DORY-Pilot-Gateway' `
            -ErrorDetail ([string]$gwFwErr)))
    } else {
        $boot = @($gwFw.boot_order)
        $firstOk = $boot.Count -ge 4 -and $boot[0].boot_type -eq 'File' -and $boot[0].description -eq 'Ubuntu' -and $boot[0].firmware_path -like '*\EFI\ubuntu\shimx64.efi'
        $dvdOk = $boot.Count -ge 4 -and $boot[1].boot_type -eq 'Drive' -and $boot[1].firmware_path -like '*/Scsi(0,1)'
        $sbTemplate = Get-OptionalProp -Obj $gwFw -Name 'secure_boot_template'
        $secureBootOk = ($gwFw.secure_boot -eq 'On') -and ($sbTemplate -eq 'MicrosoftUEFICertificateAuthority')
        if (-not ($secureBootOk -and $firstOk -and $dvdOk)) {
            $checks.Add((New-CheckResult -Id 'gateway_firmware' -Name 'DORY-Pilot-Gateway EFI firmware & boot order' -Status 'FAIL' `
                -Summary ("Unexpected Gateway firmware/boot order: SecureBoot=$($gwFw.secure_boot) ($sbTemplate), Boot0=$($boot[0].description), Boot1=$($boot[1].firmware_path)") `
                -Observed $gwFw -Command 'Get-VMFirmware -VMName DORY-Pilot-Gateway'))
        } else {
            $checks.Add((New-CheckResult -Id 'gateway_firmware' -Name 'DORY-Pilot-Gateway EFI firmware & boot order' -Status 'PASS' `
                -Summary 'SecureBoot On (MicrosoftUEFICertificateAuthority); Ubuntu shimx64.efi boots first ahead of DVD Scsi(0,1)' `
                -Observed $gwFw -Command 'Get-VMFirmware -VMName DORY-Pilot-Gateway'))
        }
    }

    # 4. Virtual switch types (no External, no extra unexpected switches)
    if ($Snap.switches_error -or $null -eq $Snap.switches) {
        $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'UNKNOWN' `
            -Summary 'Unable to query Hyper-V virtual switches' -Command 'Get-VMSwitch' `
            -ErrorDetail ([string]$Snap.switches_error)))
    } else {
        $swMap = @{}
        foreach ($sw in @($Snap.switches)) { $swMap[$sw.name] = $sw.switch_type }
        $externalSwitches = @($Snap.switches | Where-Object { $_.switch_type -eq 'External' })
        $extraSwitches = @($Snap.switches | Where-Object { $allowedSwitches -notcontains $_.name })
        if (-not $swMap.ContainsKey('DORY-Pilot-Private') -or $swMap['DORY-Pilot-Private'] -ne 'Private') {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'FAIL' `
                -Summary 'DORY-Pilot-Private missing or not Private' -Observed $Snap.switches -Command 'Get-VMSwitch'))
        } elseif ($externalSwitches.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'FAIL' `
                -Summary 'Unexpected External virtual switch present' -Observed $Snap.switches -Command 'Get-VMSwitch'))
        } elseif ($extraSwitches.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'FAIL' `
                -Summary ("Unexpected virtual switch(es): {0}" -f (($extraSwitches | ForEach-Object { $_.name }) -join ',')) `
                -Observed $Snap.switches -Command 'Get-VMSwitch'))
        } else {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'PASS' `
                -Summary 'DORY-Pilot-Private is Private; no External or unexpected switches' -Observed $Snap.switches -Command 'Get-VMSwitch'))
        }
    }

    # 5. Network adapter inventory & MAC addresses
    if ($Snap.vm_adapters_error -or $null -eq $Snap.vm_adapters -or $Snap.host_adapters_error) {
        $errParts = @($Snap.vm_adapters_error, $Snap.host_adapters_error) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
        $checks.Add((New-CheckResult -Id 'network_adapters' -Name 'VM & host network adapter inventory and MACs' -Status 'UNKNOWN' `
            -Summary 'Unable to query VM or host network adapters' -Command 'Get-VMNetworkAdapter -VMName *; Get-NetAdapter' `
            -ErrorDetail ($errParts -join '; ')))
    } else {
        $gwNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Pilot-Gateway' })
        $wkNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Pilot-Worker' })
        $stNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Pilot-Staging' })
        $rcNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Recovery-Test' })
        $otherNic = @($Snap.vm_adapters | Where-Object { $requiredVms -notcontains $_.vm_name })
        $hostPrivateBridge = @($Snap.host_adapters | Where-Object { $_.name -like '*DORY-Pilot-Private*' -or $_.description -like '*DORY-Pilot-Private*' })

        $reasons = New-Object System.Collections.Generic.List[string]
        if ($gwNic.Count -ne 1 -or $gwNic[0].switch_name -ne 'DORY-Pilot-Private' -or (Normalize-Mac $gwNic[0].mac_address) -ne '00155D013402') {
            $reasons.Add('Gateway NIC/switch/MAC mismatch (expected 1 NIC on DORY-Pilot-Private MAC 00155D013402)')
        }
        if ($wkNic.Count -ne 1 -or $wkNic[0].switch_name -ne 'DORY-Pilot-Private' -or (Normalize-Mac $wkNic[0].mac_address) -ne '00155D013401') {
            $reasons.Add('Worker NIC/switch/MAC mismatch (expected 1 NIC on DORY-Pilot-Private MAC 00155D013401)')
        }
        if ($stNic.Count -ne 1 -or -not [string]::IsNullOrEmpty($stNic[0].switch_name) -or (Normalize-Mac $stNic[0].mac_address) -ne '00155D013403') {
            $reasons.Add('Staging NIC must be disconnected with MAC 00155D013403')
        }
        if ($rcNic.Count -ne 0) {
            $reasons.Add('DORY-Recovery-Test must have 0 network adapters')
        }
        if ($otherNic.Count -gt 0) {
            $reasons.Add("Unexpected adapter(s) on additional VM(s): $($otherNic.Count)")
        }
        if ($hostPrivateBridge.Count -gt 0) {
            $reasons.Add('Unexpected host adapter bridged to DORY-Pilot-Private')
        }

        $obs = [ordered]@{ vm_adapters = $Snap.vm_adapters; host_adapters = $Snap.host_adapters }
        if ($reasons.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'network_adapters' -Name 'VM & host network adapter inventory and MACs' -Status 'FAIL' `
                -Summary ($reasons -join '; ') -Observed $obs -Command 'Get-VMNetworkAdapter -VMName *; Get-NetAdapter'))
        } else {
            $checks.Add((New-CheckResult -Id 'network_adapters' -Name 'VM & host network adapter inventory and MACs' -Status 'PASS' `
                -Summary 'All VM NICs, switches, and MACs match isolated pilot inventory' -Observed $obs -Command 'Get-VMNetworkAdapter -VMName *; Get-NetAdapter'))
        }
    }

    # 6. Gateway DVD controller/location and emptiness across all VMs
    $allDvds = Get-OptionalProp -Obj $Snap -Name 'all_dvds'
    $allDvdsErr = Get-OptionalProp -Obj $Snap -Name 'all_dvds_error'
    if ($Snap.gateway_dvd_error -or $allDvdsErr -or $null -eq $Snap.gateway_dvd) {
        $errParts = @($Snap.gateway_dvd_error, $allDvdsErr) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
        $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty at SCSI 0:1' -Status 'UNKNOWN' `
            -Summary 'Unable to query VM DVD drives' -Command 'Get-VMDvdDrive -VMName *' `
            -ErrorDetail ($errParts -join '; ')))
    } else {
        $nonEmptyGw = @($Snap.gateway_dvd | Where-Object { -not [string]::IsNullOrWhiteSpace($_.path) })
        $badLocGw = @($Snap.gateway_dvd | Where-Object {
            $_.controller_type -ne 'SCSI' -or $_.controller_number -ne 0 -or $_.controller_location -ne 1
        })
        $nonEmptyOther = @()
        if ($null -ne $allDvds) {
            $nonEmptyOther = @($allDvds | Where-Object { -not [string]::IsNullOrWhiteSpace($_.path) })
        }
        if ($Snap.gateway_dvd.Count -ne 1) {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty at SCSI 0:1' -Status 'FAIL' `
                -Summary "Expected exactly 1 DVD drive on DORY-Pilot-Gateway, found $($Snap.gateway_dvd.Count)" -Observed $Snap.gateway_dvd))
        } elseif ($badLocGw.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty at SCSI 0:1' -Status 'FAIL' `
                -Summary "Gateway DVD controller/location invalid: $($badLocGw[0].controller_type) $($badLocGw[0].controller_number):$($badLocGw[0].controller_location) (expected SCSI 0:1)" `
                -Observed $Snap.gateway_dvd))
        } elseif ($nonEmptyGw.Count -gt 0 -or $nonEmptyOther.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty at SCSI 0:1' -Status 'FAIL' `
                -Summary 'One or more VM DVD drives are non-empty prior to explicit R2 window' -Observed (@{ gateway_dvd = $Snap.gateway_dvd; all_dvds = $allDvds })))
        } else {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty at SCSI 0:1' -Status 'PASS' `
                -Summary 'Gateway DVD drive is present at SCSI 0:1 and all VM DVDs are empty' -Observed $Snap.gateway_dvd))
        }
    }

    # 7. VHDX attachments (exact 5 attachments, controller/location verified)
    if ($Snap.vhdx_error -or $null -eq $Snap.vhdx) {
        $checks.Add((New-CheckResult -Id 'vhdx_attachments' -Name 'VM VHDX attachments' -Status 'UNKNOWN' `
            -Summary 'Unable to query VM hard disk drives' -Command 'Get-VMHardDiskDrive -VMName *' `
            -ErrorDetail ([string]$Snap.vhdx_error)))
    } else {
        $gwDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Pilot-Gateway' })
        $wkDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Pilot-Worker' })
        $stDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Pilot-Staging' })
        $rcDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Recovery-Test' })

        $gwHasRoot = @($gwDisks | Where-Object { $_.controller_type -eq 'SCSI' -and $_.controller_number -eq 0 -and $_.controller_location -eq 0 -and $_.path -like '*\DORY-Pilot-Gateway.vhdx' }).Count -eq 1
        $gwHasTransfer = @($gwDisks | Where-Object { $_.controller_type -eq 'SCSI' -and $_.controller_number -eq 0 -and $_.controller_location -eq 2 -and $_.path -like '*\DORY-Pilot-Transfer-V1.vhdx' }).Count -eq 1
        $wkOk = $wkDisks.Count -eq 1 -and $wkDisks[0].controller_type -eq 'SCSI' -and $wkDisks[0].controller_number -eq 0 -and $wkDisks[0].controller_location -eq 0 -and $wkDisks[0].path -like '*\DORY-Pilot-Worker.vhdx'
        $stOk = $stDisks.Count -eq 1 -and $stDisks[0].controller_type -eq 'SCSI' -and $stDisks[0].controller_number -eq 0 -and $stDisks[0].controller_location -eq 0 -and $stDisks[0].path -like '*DORY-Pilot-Package-Staging-V1*'
        $rcOk = $rcDisks.Count -eq 1 -and $rcDisks[0].controller_type -eq 'SCSI' -and $rcDisks[0].controller_number -eq 0 -and $rcDisks[0].controller_location -eq 0 -and $rcDisks[0].path -like '*\DORY-Recovery-System.vhdx'
        $totalCountOk = @($Snap.vhdx).Count -eq 5

        if ($totalCountOk -and $gwDisks.Count -eq 2 -and $gwHasRoot -and $gwHasTransfer -and $wkOk -and $stOk -and $rcOk) {
            $checks.Add((New-CheckResult -Id 'vhdx_attachments' -Name 'VM VHDX attachments' -Status 'PASS' `
                -Summary 'Exact 5 expected VHDX/AVHDX attachments match recorded pilot and recovery layout' `
                -Observed $Snap.vhdx -Command 'Get-VMHardDiskDrive -VMName *'))
        } else {
            $checks.Add((New-CheckResult -Id 'vhdx_attachments' -Name 'VM VHDX attachments' -Status 'FAIL' `
                -Summary 'Unexpected, missing, or mis-located VHDX attachment layout' -Observed $Snap.vhdx -Command 'Get-VMHardDiskDrive -VMName *'))
        }
    }

    # 8. R2 ISO size and SHA-256
    if ($Snap.r2_iso_error -or $null -eq $Snap.r2_iso) {
        $checks.Add((New-CheckResult -Id 'r2_iso_integrity' -Name 'Approved R2 ISO size and SHA-256' -Status 'UNKNOWN' `
            -Summary 'Unable to inspect R2 ISO' -Command 'Get-Item; Get-FileHash -Algorithm SHA256' `
            -ErrorDetail ([string]$Snap.r2_iso_error)))
    } elseif ([long]$Snap.r2_iso.size_bytes -ne $ExpectedR2IsoSize -or ([string]$Snap.r2_iso.sha256).ToUpperInvariant() -ne $ExpectedR2IsoSha256.ToUpperInvariant()) {
        $checks.Add((New-CheckResult -Id 'r2_iso_integrity' -Name 'Approved R2 ISO size and SHA-256' -Status 'FAIL' `
            -Summary "R2 ISO size/hash mismatch (observed size=$($Snap.r2_iso.size_bytes), sha256=$($Snap.r2_iso.sha256))" `
            -Observed $Snap.r2_iso))
    } else {
        $checks.Add((New-CheckResult -Id 'r2_iso_integrity' -Name 'Approved R2 ISO size and SHA-256' -Status 'PASS' `
            -Summary "R2 ISO matches $ExpectedR2IsoSize bytes and $ExpectedR2IsoSha256" `
            -Observed $Snap.r2_iso))
    }

    # 9. Local and freshly verified live remote DORY v2/STOP
    $ctrl = $Snap.control
    $liveRemoteVerified = Get-OptionalProp -Obj $ctrl -Name 'live_remote_verified'
    $remoteMainSha = Get-OptionalProp -Obj $ctrl -Name 'remote_main_sha'
    $fetchedMainSha = Get-OptionalProp -Obj $ctrl -Name 'fetched_main_sha'
    if ($null -eq $ctrl -or $ctrl.local_stop_error -or $ctrl.published_stop_err -or $null -eq $ctrl.local_stop -or $null -eq $ctrl.published_stop -or $null -eq $ctrl.ready_present -or $null -eq $ctrl.sync_stop_present -or $null -eq $ctrl.auto_ready_present -or ($liveRemoteVerified -ne $true)) {
        $errParts = @()
        if ($null -ne $ctrl) {
            $errParts = @(@($ctrl.local_stop_error, $ctrl.published_stop_err) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
            if ($liveRemoteVerified -ne $true -and $errParts.Count -eq 0) {
                $errParts = @('Remote STOP was not freshly verified via git ls-remote + git fetch origin main')
            }
        }
        $checks.Add((New-CheckResult -Id 'dory_stop_state' -Name 'Local and freshly fetched remote v2/STOP asserted' -Status 'UNKNOWN' `
            -Summary 'Unable to verify local and freshly fetched remote v2/STOP' -Observed $ctrl `
            -Command 'Get-Content v2/STOP; git ls-remote --heads origin main; git fetch origin main; git show <remote_sha>:v2/STOP' -ErrorDetail ($errParts -join '; ')))
    } elseif ($ctrl.local_stop -ne 'STOP' -or $ctrl.published_stop -ne 'STOP' -or $ctrl.ready_present -or $ctrl.sync_stop_present -or $ctrl.auto_ready_present -or ($remoteMainSha -ne $fetchedMainSha)) {
        $checks.Add((New-CheckResult -Id 'dory_stop_state' -Name 'Local and freshly fetched remote v2/STOP asserted' -Status 'FAIL' `
            -Summary ("Safety gate violation: local_stop=$($ctrl.local_stop), published_stop=$($ctrl.published_stop), remote_sha=$remoteMainSha, fetched_sha=$fetchedMainSha, ready=$($ctrl.ready_present), sync_stop=$($ctrl.sync_stop_present), auto_ready=$($ctrl.auto_ready_present)") `
            -Observed $ctrl))
    } else {
        $checks.Add((New-CheckResult -Id 'dory_stop_state' -Name 'Local and freshly fetched remote v2/STOP asserted' -Status 'PASS' `
            -Summary "Local and live remote ($remoteMainSha) v2/STOP are STOP; READY/SYNC_STOP/AUTO-READY absent" -Observed $ctrl))
    }

    # 10. External Seagate and unknown physical disk attachment state
    if ($Snap.disks_error -or $Snap.volumes_error -or $null -eq $Snap.disks -or $null -eq $Snap.volumes) {
        $errParts = @($Snap.disks_error, $Snap.volumes_error) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
        $checks.Add((New-CheckResult -Id 'seagate_disconnected' -Name 'External Seagate & unknown disks disconnected' -Status 'UNKNOWN' `
            -Summary 'Unable to query physical disks/volumes' -Command 'Get-Disk; Get-Volume' `
            -ErrorDetail ($errParts -join '; ')))
    } else {
        $usbOrSeagateDisks = @($Snap.disks | Where-Object { $_.bus_type -eq 'USB' -or $_.friendly_name -like '*Seagate*' })
        $unknownDisks = @($Snap.disks | Where-Object { $_.number -ne 0 -or $_.bus_type -ne 'NVMe' })
        $seagateVols = @($Snap.volumes | Where-Object { $_.label -like '*Seagate*' -or $_.drive_type -eq 'Removable' })
        $obs = [ordered]@{ disks = $Snap.disks; volumes = $Snap.volumes }
        if ($usbOrSeagateDisks.Count -gt 0 -or $seagateVols.Count -gt 0 -or $unknownDisks.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'seagate_disconnected' -Name 'External Seagate & unknown disks disconnected' -Status 'FAIL' `
                -Summary 'External USB, Seagate, removable volume, or unknown non-NVMe/extra disk detected' -Observed $obs -Command 'Get-Disk; Get-Volume'))
        } else {
            $checks.Add((New-CheckResult -Id 'seagate_disconnected' -Name 'External Seagate & unknown disks disconnected' -Status 'PASS' `
                -Summary 'Only baseline Disk 0 NVMe attached; no USB, Seagate, or unknown disk present' -Observed $obs -Command 'Get-Disk; Get-Volume'))
        }
    }

    # 11. Unexpected additional infrastructure (fail-closed across VMs, switches, NICs, DVDs, disks)
    if ($Snap.vms_error -or $Snap.switches_error -or $Snap.vm_adapters_error -or $Snap.vhdx_error -or $Snap.disks_error -or $null -eq $Snap.vms -or $null -eq $Snap.switches -or $null -eq $Snap.vm_adapters -or $null -eq $Snap.vhdx -or $null -eq $Snap.disks) {
        $errParts = @($Snap.vms_error, $Snap.switches_error, $Snap.vm_adapters_error, $Snap.vhdx_error, $Snap.disks_error) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
        $checks.Add((New-CheckResult -Id 'extra_infrastructure' -Name 'No unexpected additional infrastructure' -Status 'UNKNOWN' `
            -Summary 'Incomplete infrastructure inventory prevents certifying absence of unexpected resources' `
            -Command 'Get-VM; Get-VMSwitch; Get-VMNetworkAdapter -VMName *; Get-VMHardDiskDrive -VMName *; Get-Disk' `
            -ErrorDetail ($errParts -join '; ')))
    } else {
        $extraVms = @($Snap.vms | Where-Object { $requiredVms -notcontains $_.name })
        $extraSwitches = @($Snap.switches | Where-Object { $allowedSwitches -notcontains $_.name })
        $extraNics = @($Snap.vm_adapters | Where-Object { $requiredVms -notcontains $_.vm_name })
        $extraDisks = @($Snap.disks | Where-Object { $_.number -ne 0 })
        $extraVhdx = @($Snap.vhdx | Where-Object { $requiredVms -notcontains $_.vm_name })
        $extraReasons = New-Object System.Collections.Generic.List[string]
        if ($extraVms.Count -gt 0) { $extraReasons.Add("Extra VMs: $((@($extraVms | ForEach-Object { $_.name })) -join ',')") }
        if ($extraSwitches.Count -gt 0) { $extraReasons.Add("Extra switches: $((@($extraSwitches | ForEach-Object { $_.name })) -join ',')") }
        if ($extraNics.Count -gt 0) { $extraReasons.Add("Extra VM NICs: $($extraNics.Count)") }
        if ($extraVhdx.Count -gt 0) { $extraReasons.Add("Extra VM VHDXs: $($extraVhdx.Count)") }
        if ($extraDisks.Count -gt 0) { $extraReasons.Add("Extra physical disks: $($extraDisks.Count)") }
        $extraObs = [ordered]@{
            vm_count       = @($Snap.vms).Count
            switch_count   = @($Snap.switches).Count
            vm_nic_count   = @($Snap.vm_adapters).Count
            vhdx_count     = @($Snap.vhdx).Count
            disk_count     = @($Snap.disks).Count
        }
        if ($extraReasons.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'extra_infrastructure' -Name 'No unexpected additional infrastructure' -Status 'FAIL' `
                -Summary ($extraReasons -join '; ') -Observed $extraObs))
        } else {
            $checks.Add((New-CheckResult -Id 'extra_infrastructure' -Name 'No unexpected additional infrastructure' -Status 'PASS' `
                -Summary 'Exact baseline inventory (4 VMs, 2 switches, 3 VM NICs, 5 VHDXs, 1 physical disk)' -Observed $extraObs))
        }
    }

    $statuses = @($checks | ForEach-Object { $_.status })
    $verdict = 'PASS'
    if ($statuses -contains 'FAIL') {
        $verdict = 'FAIL'
    } elseif ($statuses -contains 'UNKNOWN') {
        $verdict = 'UNKNOWN'
    }

    $scriptPath = Get-OptionalProp -Obj $Snap -Name 'script_path'
    return [ordered]@{
        schema            = 'dory-c34-host-preflight-v1'
        evaluated_at_pst  = [DateTimeOffset]::Now.ToOffset([TimeSpan]::FromHours(-8)).ToString('o')
        mode              = $Snap.mode
        script_path       = if ($null -eq $scriptPath) { $PSCommandPath } else { [string]$scriptPath }
        privilege_context = $Snap.privilege_context
        verdict           = $verdict
        authority_grant   = 'none'
        checks            = $checks
    }
}

$snapshot = $null
if (-not [string]::IsNullOrWhiteSpace($FixtureJsonPath)) {
    $raw = Get-Content -LiteralPath $FixtureJsonPath -Raw -ErrorAction Stop
    $snapshot = $raw | ConvertFrom-Json
} else {
    $snapshot = Get-LiveHostSnapshot
}

$report = Evaluate-PreflightSnapshot -Snap $snapshot
$json = $report | ConvertTo-Json -Depth 8

if (-not [string]::IsNullOrWhiteSpace($JsonOutputPath)) {
    $parent = Split-Path -Parent $JsonOutputPath
    if (-not [string]::IsNullOrWhiteSpace($parent) -and -not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    Set-Content -LiteralPath $JsonOutputPath -Value $json -Encoding UTF8
}

Write-Output $json

switch ($report.verdict) {
    'PASS'    { exit 0 }
    'FAIL'    { exit 1 }
    default   { exit 2 }
}
