# DORY Gate C.3.4 Host Safety Preflight R1

Read-only consolidated host safety preflight for Gate C.3.4 R2 (`DORY-Pilot-Gateway`).
LOCAL CANDIDATE ONLY. Not authorized for VM start, ISO attachment, STOP release, or Git publication.

## Usage

Live host preflight (read-only, resolved in the isolated continuity worktree):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1
```

Optional JSON artifact output:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Invoke-DoryC34HostPreflight.ps1 -JsonOutputPath .\preflight-result.json
```

Fixture-driven synthetic test mode:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Invoke-DoryC34HostPreflight.ps1 -FixtureJsonPath .\fixture.json
```

## Checks Enforced (11 Check Groups)

1. `vm_power_states`: Exact 4 Gen-2 VMs (`DORY-Pilot-Gateway`, `DORY-Pilot-Staging`, `DORY-Pilot-Worker`, `DORY-Recovery-Test`) with expected GUIDs and `Off` state.
2. `gateway_guid`: `DORY-Pilot-Gateway` GUID `9a6e591c-73ed-4e47-be52-763723eafae4`.
3. `gateway_firmware`: `Get-VMFirmware -VMName DORY-Pilot-Gateway` confirms `SecureBoot=On` (`MicrosoftUEFICertificateAuthority`) and `BootOrder[0]` (`Ubuntu` `\EFI\ubuntu\shimx64.efi`) boots first ahead of `BootOrder[1]` (`Scsi(0,1)` DVD).
4. `virtual_switches`: `DORY-Pilot-Private` (`Private`), no `External` or unexpected switches.
5. `network_adapters`: Exact VM NICs, switches, and MACs (`00155D013402`, `00155D013401`, `00155D013403`), zero NICs on `DORY-Recovery-Test`, no host adapter bridged to `DORY-Pilot-Private`.
6. `gateway_dvd`: Gateway DVD at `SCSI 0:1` and all VM DVD drives empty.
7. `vhdx_attachments`: Exact 5 expected VHDX/AVHDX attachments at expected SCSI locations.
8. `r2_iso_integrity`: `C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso` is `71,680` bytes with SHA-256 `CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D`.
9. `dory_stop_state`: Local `v2/STOP == STOP`, `v2/READY`/`v2/SYNC_STOP`/`v2/AUTO-READY` absent, AND live remote `v2/STOP == STOP` verified via `git ls-remote --heads origin main` + `git fetch origin main` (stale cached `origin/main` fails closed as `UNKNOWN`).
10. `seagate_disconnected`: Only baseline Disk 0 (`NVMe`) attached; no USB, Seagate, or unknown disk/volume present.
11. `extra_infrastructure`: Exact baseline infrastructure counts (4 VMs, 2 switches, 3 VM NICs, 5 VHDXs, 1 physical disk).

## Exit codes (fail-closed)

- `0`: Overall verdict `PASS` (all 11 check groups `PASS`)
- `1`: Overall verdict `FAIL` (one or more check groups `FAIL`)
- `2`: Overall verdict `UNKNOWN` (no `FAIL`, one or more check groups `UNKNOWN`, e.g. privilege-denied, missing file, or unverified remote `STOP`)

## Least-Privilege & Remote Operability Boundary (WS3)

- **Observed current execution context (`PGOMEZGONZALEZ`):** `Cursor.exe` (`PID 22448`) currently runs elevated (`High` Integrity Level, `BUILTIN\Administrators`), so `Get-VM*` / `Get-Disk` / `Get-Volume` succeed live today without changing group memberships or UAC.
- **Hard policy constraint:** Do **NOT** grant `BUILTIN\Hyper-V Administrators` membership merely for read-only preflight checks (that group grants full Hyper-V VM mutation authority).
- **Target least-privilege transition:**
  1. Run Cursor IDE / Atlas worker at non-elevated `Medium` Integrity Level.
  2. Expose a constrained, read-only JEA PowerShell endpoint permitting only read-only inspection cmdlets (`Get-VM*`, `Get-Disk`, `Get-Volume`, `Get-NetAdapter`, `Get-FileHash`) for automated preflight.
  3. Keep any Hyper-V state mutation (`Set-VMDvdDrive`, `Start-VM`, `Stop-VM`) behind a separately authorized mutation controller invoked only during an explicit Founder-authorized window.
