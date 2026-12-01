<#
.SYNOPSIS
    Read-only consolidated host safety preflight for Gate C.3.4 R2.
.DESCRIPTION
    Inspects Hyper-V VMs, Gateway GUID, virtual switches, VM/host network adapters
    and MACs, Gateway DVD state, VHDX attachments, R2 ISO size/SHA-256, local and
    published DORY STOP state, and external Seagate attachment state.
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

function Get-PrivilegeContext {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    return [ordered]@{
        user     = $identity.Name
        is_admin = $isAdmin
    }
}

function Get-LiveHostSnapshot {
    $snap = [ordered]@{
        mode                = 'LIVE'
        privilege_context   = (Get-PrivilegeContext)
        vms                 = $null
        vms_error           = $null
        switches            = $null
        switches_error      = $null
        vm_adapters         = $null
        vm_adapters_error   = $null
        host_adapters       = $null
        host_adapters_error = $null
        gateway_dvd         = $null
        gateway_dvd_error   = $null
        vhdx                = $null
        vhdx_error          = $null
        r2_iso              = $null
        r2_iso_error        = $null
        control             = [ordered]@{
            local_stop         = $null
            local_stop_error   = $null
            published_stop     = $null
            published_stop_err = $null
            ready_present      = $null
            sync_stop_present  = $null
            auto_ready_present = $null
        }
        disks               = $null
        disks_error         = $null
        volumes             = $null
        volumes_error       = $null
    }

    $vmNames = @('DORY-Pilot-Staging', 'DORY-Pilot-Gateway', 'DORY-Pilot-Worker', 'DORY-Recovery-Test')

    try {
        $rows = @(Get-VM -Name $vmNames -ErrorAction Stop | ForEach-Object {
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
        $rows = @(Get-VMNetworkAdapter -VMName $vmNames -ErrorAction Stop | ForEach-Object {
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
        $rows = @(Get-VMDvdDrive -VMName 'DORY-Pilot-Gateway' -ErrorAction Stop | ForEach-Object {
            [ordered]@{
                vm_name             = $_.VMName
                controller_type     = $_.ControllerType.ToString()
                controller_number   = $_.ControllerNumber
                controller_location = $_.ControllerLocation
                path                = if ($null -eq $_.Path) { '' } else { [string]$_.Path }
            }
        })
        $snap.gateway_dvd = $rows
    } catch {
        $snap.gateway_dvd_error = $_.Exception.Message
    }

    try {
        $rows = @(Get-VMHardDiskDrive -VMName $vmNames -ErrorAction Stop | ForEach-Object {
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
        $pubOut = & git -C $ControlRepoPath show 'origin/main:v2/STOP' 2>&1
        if ($LASTEXITCODE -ne 0) {
            $snap.control.published_stop_err = ($pubOut | Out-String).Trim()
        } else {
            $snap.control.published_stop = (($pubOut | Out-String).Trim())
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

    # 1. All four VM power states
    $requiredVms = @('DORY-Pilot-Staging', 'DORY-Pilot-Gateway', 'DORY-Pilot-Worker', 'DORY-Recovery-Test')
    if ($Snap.vms_error -or $null -eq $Snap.vms) {
        $checks.Add((New-CheckResult -Id 'vm_power_states' -Name 'All four VM power states (Off)' -Status 'UNKNOWN' `
            -Summary 'Unable to query Hyper-V VMs' -Observed $null `
            -Command 'Get-VM -Name DORY-Pilot-Staging,DORY-Pilot-Gateway,DORY-Pilot-Worker,DORY-Recovery-Test' `
            -ErrorDetail ([string]$Snap.vms_error)))
    } else {
        $byName = @{}
        foreach ($vm in @($Snap.vms)) { $byName[$vm.name] = $vm }
        $missing = @($requiredVms | Where-Object { -not $byName.ContainsKey($_) })
        $notOff = @($requiredVms | Where-Object { $byName.ContainsKey($_) -and $byName[$_].state -ne 'Off' })
        if ($missing.Count -gt 0 -or $notOff.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'vm_power_states' -Name 'All four VM power states (Off)' -Status 'FAIL' `
                -Summary ("Missing: [{0}]; Not Off: [{1}]" -f ($missing -join ','), ($notOff -join ',')) `
                -Observed $Snap.vms -Command 'Get-VM'))
        } else {
            $checks.Add((New-CheckResult -Id 'vm_power_states' -Name 'All four VM power states (Off)' -Status 'PASS' `
                -Summary 'All 4 required VMs exist and are Off' -Observed $Snap.vms -Command 'Get-VM'))
        }
    }

    # 2. Gateway GUID
    if ($Snap.vms_error -or $null -eq $Snap.vms) {
        $checks.Add((New-CheckResult -Id 'gateway_guid' -Name 'DORY-Pilot-Gateway GUID' -Status 'UNKNOWN' `
            -Summary 'Gateway GUID could not be read' -Command 'Get-VM -Name DORY-Pilot-Gateway' `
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

    # 3. Virtual switch types
    if ($Snap.switches_error -or $null -eq $Snap.switches) {
        $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'UNKNOWN' `
            -Summary 'Unable to query Hyper-V virtual switches' -Command 'Get-VMSwitch' `
            -ErrorDetail ([string]$Snap.switches_error)))
    } else {
        $swMap = @{}
        foreach ($sw in @($Snap.switches)) { $swMap[$sw.name] = $sw.switch_type }
        $externalSwitches = @($Snap.switches | Where-Object { $_.switch_type -eq 'External' })
        if (-not $swMap.ContainsKey('DORY-Pilot-Private') -or $swMap['DORY-Pilot-Private'] -ne 'Private') {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'FAIL' `
                -Summary 'DORY-Pilot-Private missing or not Private' -Observed $Snap.switches -Command 'Get-VMSwitch'))
        } elseif ($externalSwitches.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'FAIL' `
                -Summary 'Unexpected External virtual switch present' -Observed $Snap.switches -Command 'Get-VMSwitch'))
        } else {
            $checks.Add((New-CheckResult -Id 'virtual_switches' -Name 'Virtual switch types' -Status 'PASS' `
                -Summary 'DORY-Pilot-Private is Private; no External switch attached' -Observed $Snap.switches -Command 'Get-VMSwitch'))
        }
    }

    # 4. Network adapter inventory & MAC addresses
    if ($Snap.vm_adapters_error -or $null -eq $Snap.vm_adapters) {
        $checks.Add((New-CheckResult -Id 'network_adapters' -Name 'VM & host network adapter inventory and MACs' -Status 'UNKNOWN' `
            -Summary 'Unable to query VM network adapters' -Command 'Get-VMNetworkAdapter' `
            -ErrorDetail ([string]$Snap.vm_adapters_error)))
    } else {
        $gwNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Pilot-Gateway' })
        $wkNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Pilot-Worker' })
        $stNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Pilot-Staging' })
        $rcNic = @($Snap.vm_adapters | Where-Object { $_.vm_name -eq 'DORY-Recovery-Test' })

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

        $obs = [ordered]@{ vm_adapters = $Snap.vm_adapters; host_adapters = $Snap.host_adapters }
        if ($reasons.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'network_adapters' -Name 'VM & host network adapter inventory and MACs' -Status 'FAIL' `
                -Summary ($reasons -join '; ') -Observed $obs -Command 'Get-VMNetworkAdapter; Get-NetAdapter'))
        } else {
            $checks.Add((New-CheckResult -Id 'network_adapters' -Name 'VM & host network adapter inventory and MACs' -Status 'PASS' `
                -Summary 'All VM NICs, switches, and MACs match isolated pilot inventory' -Observed $obs -Command 'Get-VMNetworkAdapter; Get-NetAdapter'))
        }
    }

    # 5. Gateway DVD state (must be empty prior to explicit C.3.4 window)
    if ($Snap.gateway_dvd_error -or $null -eq $Snap.gateway_dvd) {
        $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty' -Status 'UNKNOWN' `
            -Summary 'Unable to query Gateway DVD drive' -Command 'Get-VMDvdDrive -VMName DORY-Pilot-Gateway' `
            -ErrorDetail ([string]$Snap.gateway_dvd_error)))
    } else {
        $nonEmpty = @($Snap.gateway_dvd | Where-Object { -not [string]::IsNullOrWhiteSpace($_.path) })
        if ($Snap.gateway_dvd.Count -eq 0) {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty' -Status 'FAIL' `
                -Summary 'No DVD drive configured on DORY-Pilot-Gateway' -Observed $Snap.gateway_dvd))
        } elseif ($nonEmpty.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty' -Status 'FAIL' `
                -Summary "Gateway DVD is not empty: $($nonEmpty[0].path)" -Observed $Snap.gateway_dvd))
        } else {
            $checks.Add((New-CheckResult -Id 'gateway_dvd' -Name 'DORY-Pilot-Gateway DVD empty' -Status 'PASS' `
                -Summary 'Gateway DVD drive is present and empty' -Observed $Snap.gateway_dvd))
        }
    }

    # 6. VHDX attachments
    if ($Snap.vhdx_error -or $null -eq $Snap.vhdx) {
        $checks.Add((New-CheckResult -Id 'vhdx_attachments' -Name 'VM VHDX attachments' -Status 'UNKNOWN' `
            -Summary 'Unable to query VM hard disk drives' -Command 'Get-VMHardDiskDrive' `
            -ErrorDetail ([string]$Snap.vhdx_error)))
    } else {
        $gwDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Pilot-Gateway' })
        $wkDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Pilot-Worker' })
        $stDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Pilot-Staging' })
        $rcDisks = @($Snap.vhdx | Where-Object { $_.vm_name -eq 'DORY-Recovery-Test' })

        $gwHasRoot = @($gwDisks | Where-Object { $_.path -like '*\DORY-Pilot-Gateway.vhdx' }).Count -eq 1
        $gwHasTransfer = @($gwDisks | Where-Object { $_.path -like '*\DORY-Pilot-Transfer-V1.vhdx' }).Count -eq 1
        $wkOk = $wkDisks.Count -eq 1 -and $wkDisks[0].path -like '*\DORY-Pilot-Worker.vhdx'
        $stOk = $stDisks.Count -eq 1 -and $stDisks[0].path -like '*DORY-Pilot-Package-Staging-V1*'
        $rcOk = $rcDisks.Count -eq 1 -and $rcDisks[0].path -like '*\DORY-Recovery-System.vhdx'

        if ($gwDisks.Count -eq 2 -and $gwHasRoot -and $gwHasTransfer -and $wkOk -and $stOk -and $rcOk) {
            $checks.Add((New-CheckResult -Id 'vhdx_attachments' -Name 'VM VHDX attachments' -Status 'PASS' `
                -Summary 'All 5 expected VHDX/AVHDX attachments match recorded pilot and recovery layout' `
                -Observed $Snap.vhdx -Command 'Get-VMHardDiskDrive'))
        } else {
            $checks.Add((New-CheckResult -Id 'vhdx_attachments' -Name 'VM VHDX attachments' -Status 'FAIL' `
                -Summary 'Unexpected or missing VHDX attachment layout' -Observed $Snap.vhdx -Command 'Get-VMHardDiskDrive'))
        }
    }

    # 7. R2 ISO size and SHA-256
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

    # 8. Local and published DORY v2/STOP
    $ctrl = $Snap.control
    if ($ctrl.local_stop_error -or $ctrl.published_stop_err -or $null -eq $ctrl.local_stop -or $null -eq $ctrl.published_stop) {
        $errParts = @($ctrl.local_stop_error, $ctrl.published_stop_err) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
        $checks.Add((New-CheckResult -Id 'dory_stop_state' -Name 'Local and published v2/STOP asserted' -Status 'UNKNOWN' `
            -Summary 'Unable to verify both local and published v2/STOP' -Observed $ctrl `
            -Command 'Get-Content v2/STOP; git show origin/main:v2/STOP' -ErrorDetail ($errParts -join '; ')))
    } elseif ($ctrl.local_stop -ne 'STOP' -or $ctrl.published_stop -ne 'STOP' -or $ctrl.ready_present -or $ctrl.sync_stop_present -or $ctrl.auto_ready_present) {
        $checks.Add((New-CheckResult -Id 'dory_stop_state' -Name 'Local and published v2/STOP asserted' -Status 'FAIL' `
            -Summary ("Safety gate violation: local_stop=$($ctrl.local_stop), published_stop=$($ctrl.published_stop), ready=$($ctrl.ready_present), sync_stop=$($ctrl.sync_stop_present), auto_ready=$($ctrl.auto_ready_present)") `
            -Observed $ctrl))
    } else {
        $checks.Add((New-CheckResult -Id 'dory_stop_state' -Name 'Local and published v2/STOP asserted' -Status 'PASS' `
            -Summary 'Both local and published v2/STOP are STOP; READY/SYNC_STOP/AUTO-READY absent' -Observed $ctrl))
    }

    # 9. External Seagate attachment state
    if ($Snap.disks_error -or $Snap.volumes_error -or $null -eq $Snap.disks -or $null -eq $Snap.volumes) {
        $errParts = @($Snap.disks_error, $Snap.volumes_error) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
        $checks.Add((New-CheckResult -Id 'seagate_disconnected' -Name 'External Seagate disconnected' -Status 'UNKNOWN' `
            -Summary 'Unable to query physical disks/volumes' -Command 'Get-Disk; Get-Volume' `
            -ErrorDetail ($errParts -join '; ')))
    } else {
        $usbOrSeagateDisks = @($Snap.disks | Where-Object { $_.bus_type -eq 'USB' -or $_.friendly_name -like '*Seagate*' })
        $seagateVols = @($Snap.volumes | Where-Object { $_.label -like '*Seagate*' -or $_.drive_type -eq 'Removable' })
        $obs = [ordered]@{ disks = $Snap.disks; volumes = $Snap.volumes }
        if ($usbOrSeagateDisks.Count -gt 0 -or $seagateVols.Count -gt 0) {
            $checks.Add((New-CheckResult -Id 'seagate_disconnected' -Name 'External Seagate disconnected' -Status 'FAIL' `
                -Summary 'External USB or Seagate drive/volume detected' -Observed $obs -Command 'Get-Disk; Get-Volume'))
        } else {
            $checks.Add((New-CheckResult -Id 'seagate_disconnected' -Name 'External Seagate disconnected' -Status 'PASS' `
                -Summary 'No USB or Seagate drive/volume attached' -Observed $obs -Command 'Get-Disk; Get-Volume'))
        }
    }

    $statuses = @($checks | ForEach-Object { $_.status })
    $verdict = 'PASS'
    if ($statuses -contains 'FAIL') {
        $verdict = 'FAIL'
    } elseif ($statuses -contains 'UNKNOWN') {
        $verdict = 'UNKNOWN'
    }

    return [ordered]@{
        schema            = 'dory-c34-host-preflight-v1'
        evaluated_at_pst  = [DateTimeOffset]::Now.ToOffset([TimeSpan]::FromHours(-8)).ToString('o')
        mode              = $Snap.mode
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
