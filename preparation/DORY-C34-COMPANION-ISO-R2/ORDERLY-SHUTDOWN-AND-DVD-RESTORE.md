# Orderly shutdown + original DVD restoration

**Document only** under this task. Do **not** execute unless the Founder later authorizes. No forced power-off.

## Current live window (observed 2026-12-01 America/Los_Angeles)

| Item | Value |
| --- | --- |
| VM | `DORY-Pilot-Gateway` |
| GUID | `9a6e591c-73ed-4e47-be52-763723eafae4` |
| State | Running |
| DVD (SCSI 0:1) | `C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso` |
| Prior companion attach | None this correction |
| Forced power-off | Forbidden |

## Prior validation verdict

**UNKNOWN** — host evidence only. GSI/`Copy-VMFile` not usable for guest `/root` evidence. Treat prior keyboard inject as not guest-qualified.

## Procedure (Founder-authorized window only)

1. **Guest orderly halt** (inside authorized console, as root after any evidence capture the Founder wants):
   ```bash
   sync; poweroff
   ```
   Wait until Hyper-V reports **Off** (do not `Stop-VM -Force` / Turn Off unless Founder explicitly overrides).

2. **Confirm Off**:
   ```powershell
   Get-VM -Name DORY-Pilot-Gateway | Select-Object Name, State
   ```

3. **Restore original approved DVD** (idempotent if already attached):
   ```powershell
   $r2 = 'C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso'
   Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path $r2
   Get-VMDvdDrive -VMName DORY-Pilot-Gateway | Format-List ControllerNumber, ControllerLocation, Path
   Get-FileHash $r2 -Algorithm SHA256  # expect CC0260EE… / 71680 bytes
   ```

4. **Optional post-restore preflight** — only if Founder requests a new window; otherwise leave VM Off with R2 path restored.

## Explicit non-actions

- Do not swap to C1/C2 companion media in this procedure unless a later authorization says so.
- Do not retry keyboard injection.
- Do not execute companion under the correction task.
