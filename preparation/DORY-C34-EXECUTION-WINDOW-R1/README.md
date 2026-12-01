# Gate C.3.4 R2 Execution-Window Preparation (`DORY-C34-EXECUTION-WINDOW-R1`)

Status: `PREPARED / STOP-GATED` (`AUTO-READY: NO`, `v2/STOP = STOP`).
Authority Grant: `NONE` (read-only host verification + runbook preparation only; no VM boot, no ISO attachment, no guest execution performed).

## 1. Existing Qualified Mechanisms & Pinned Artifact Facts (`VERIFIED`)

1. **Automated Host Safety Preflight (Isolated Worktree Path):**
   - Script: `C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1`
   - Note: Never invoke `C:\Users\eejon\DonumDei-Atlas\preparation\...` — that file does not exist in the protected primary checkout (`ac676ce9`). Always resolve the isolated continuity worktree script path above.
2. **Approved R2 Validation-Only ISO Artifact (`C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso`):**
   - Size: `71,680` bytes
   - ISO SHA-256: `CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D`
   - ISO9660 Volume Label: `DORYC34R2`
   - Exact ISO Inventory (2 files only):
     - `PAYLOAD.ZIP`: `21,068` bytes, SHA-256 `CC50D3991FC106E7AC7C65FA330FA8B40FAB954AB1CC832F9DA2046E7D735C56`
     - `STAGE.PY`: `5,864` bytes, SHA-256 `809C9098AFCAF6A29A0A3F9B725D507F3444A4E251C95155DA5833FA5EE4EAC7`
   - Manifest Pin inside `PAYLOAD.ZIP`: `MANIFEST_PIN=5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf`
   - Launcher behavior: requires `os.geteuid() == 0` and zero arguments (`len(sys.argv) == 1`), verifies prior R1 evidence at `/root/dory-c34-evidence.xgET7gRq`, validates archive/manifest/ASCII integrity, stages into `/root/dory-c34-*`, writes `/root/dory-c34-r2-evidence-*`, executes `c3.py preflight` + `c3.py validate` ONLY, and stops before `apply`.
3. **Gateway Firmware & EFI Boot Order (`Get-VMFirmware -VMName DORY-Pilot-Gateway`):**
   - `SecureBoot`: `On` (`MicrosoftUEFICertificateAuthority`)
   - `BootOrder[0]`: `File` (`Ubuntu`, `...\EFI\ubuntu\shimx64.efi`) — boots installed Ubuntu OS first, ahead of `BootOrder[1]` (`Drive`, `Scsi(0,1)` DVD).

## 2. Offline / Host-to-Guest Interaction Capability Audit (`VERIFIED` Read-Only)

- `Get-VMIntegrationService -VMName DORY-Pilot-Gateway`: `Shutdown=True`; `Guest Service Interface=False`, `Heartbeat=False`, `Key-Value Pair Exchange=False`, `Time Synchronization=False`, `VSS=False`.
- `DORY-Pilot-Gateway` (`9a6e591c-73ed-4e47-be52-763723eafae4`, `State=Off`, `Generation=2`, `Version=12.0`).
- `vmconnect.exe` and `hvc.exe` are present (`C:\WINDOWS\system32\`). PowerShell Direct does **not** support Linux guests; SSH is absent inside `dory-pilot-gateway`; `DORY-Pilot-Private` has no host adapter.
- **Least-Privilege Boundary:** Do **not** grant `BUILTIN\Hyper-V Administrators` membership merely for read-only preflight checks. Target least-privilege separation: run Cursor IDE/worker at non-elevated `Medium` Integrity Level, use a constrained read-only JEA PowerShell endpoint (`Get-VM*`, `Get-Disk`, `Get-Volume`, `Get-NetAdapter`, `Get-FileHash`) for preflight, and keep host mutations behind a separately authorized mutation controller.

## 3. Shortest Safe Single-Invocation Procedure (All 15 Mandatory Safeguards)

1. **Safeguard 1 — Fresh actual host preflight immediately before execution (isolated worktree path):**
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1
   ```
   Confirm exit code `0` (`PASS`, all `11/11` checks).
2. **Safeguard 2 — Fresh published STOP verification (`git ls-remote` + fresh fetch, not stale cache):**
   Preflight check `dory_stop_state` runs `git -C C:\Users\eejon\OneDrive\Desktop\DORY_LOOP_CONTROL ls-remote --heads origin main` + `git fetch origin main` and verifies `live_remote_verified = true` and `origin/main:v2/STOP == STOP`.
3. **Safeguard 3 — Local STOP asserted throughout the entire pilot window:**
   Verify `C:\Users\eejon\OneDrive\Desktop\DORY_LOOP_CONTROL\v2\STOP` contains `STOP` and `v2/READY`, `v2/SYNC_STOP`, `v2/AUTO-READY` remain absent before, during, and after the session (never clear `v2/STOP` for manual Gate C.3.4 R2 validation).
4. **Safeguard 4 — Exact Gateway identity:**
   Verify `DORY-Pilot-Gateway` GUID `9a6e591c-73ed-4e47-be52-763723eafae4` (`Off`, Generation `2`, 1 NIC on `DORY-Pilot-Private` MAC `00155D013402`, root `DORY-Pilot-Gateway.vhdx` `SCSI 0:0`, transfer `DORY-Pilot-Transfer-V1.vhdx` `SCSI 0:2`, DVD `SCSI 0:1`).
5. **Safeguard 5 — Qualified EFI boot order verification:**
   Confirmed by preflight check `gateway_firmware`: `SecureBoot=On` (`MicrosoftUEFICertificateAuthority`), `BootOrder[0]` = `Ubuntu` (`\EFI\ubuntu\shimx64.efi`) ahead of `BootOrder[1]` = `Scsi(0,1)` DVD.
6. **Safeguard 6 — Exact approved R2 ISO fingerprint:**
   Confirmed by preflight check `r2_iso_integrity`: `C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso`, `71,680` bytes, SHA-256 `CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D`.
7. **Attach ISO, start VM & open console (ONLY inside an explicitly Founder-authorized window):**
   ```powershell
   Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path 'C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso'
   Start-VM -Name DORY-Pilot-Gateway
   vmconnect.exe localhost DORY-Pilot-Gateway
   ```
8. **Safeguards 7–14 — Single-invocation Founder guest console verification, validate-only execution, evidence sync & safe shutdown:**
   Inside `DORY-Pilot-Gateway` console, run ONE compound command enforcing:
   - **Safeguard 7:** Secure optical mount (`mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34r2`)
   - **Safeguard 8:** Verify optical label (`blkid -s LABEL -o value /dev/sr0` == `DORYC34R2`) and exact 2-file inventory in `/mnt/c34r2` (`payload.zip`, `stage.py`, case-insensitive)
   - **Safeguard 9:** Independently verify pinned `STAGE.PY` SHA-256 (`809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7`) BEFORE executing `python3 -IB`
   - **Safeguard 10:** Confirm guest interface isolation BEFORE launcher execution (`ip -br link`, `eth0` DOWN with no IP addresses, `nft list tables` empty)
   - **Safeguard 11:** Validate-only execution (`python3 -IB /mnt/c34r2/stage.py`, which runs `c3.py preflight` + `c3.py validate` ONLY and stops before `apply`)
   - **Safeguard 12:** Persistent evidence retention (`sync`, verify `/root/dory-c34-r2-evidence-*/provenance.txt`, `preflight.log`, `preflight.exit`, `validate.log`, `validate.exit` non-empty and record SHA-256s before shutdown)
   - **Safeguard 13:** Confirm guest isolation AFTER execution (`ip -br link` still `eth0` DOWN, `nft list tables` still empty)
   - **Safeguard 14:** Safe unmount and shutdown (`umount /mnt/c34r2` then `sudo poweroff`)

   Single copy-pasteable Founder guest command:
   ```bash
   sudo sh -c 'set -eu
   ip -br link; [ -z "$(nft list tables)" ]
   [ "$(blkid -s LABEL -o value /dev/sr0)" = "DORYC34R2" ]
   mkdir -p /mnt/c34r2
   mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34r2
   trap "umount /mnt/c34r2 || true" EXIT
   [ "$(ls -1A /mnt/c34r2 | tr A-Z a-z | sort | tr "\n" " ")" = "payload.zip stage.py " ]
   STAGE_PATH="$(find /mnt/c34r2 -maxdepth 1 -iname stage.py)"
   echo "809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7  $STAGE_PATH" | sha256sum -c -
   python3 -IB "$STAGE_PATH"
   EVDIR="$(ls -1dt /root/dory-c34-r2-evidence-* | head -n 1)"
   sync
   ls -la "$EVDIR" && sha256sum "$EVDIR"/*
   ip -br link; [ -z "$(nft list tables)" ]'
   ```
   After recording console output/hashes, shut down cleanly:
   ```bash
   sudo poweroff
   ```
9. **Safeguard 15 — DVD restoration (`$null`) and final host preflight:**
   Once `DORY-Pilot-Gateway` reaches `Off`, restore empty DVD and re-run host preflight:
   ```powershell
   Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path $null
   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1
   ```
   Confirm exit code `0` (`PASS`, 11/11 checks) and record evidence into `dory-loop-control` (`atlas/manual-results`).

## 4. Minimum Founder Intervention Metrics

- **Host clicks / commands required from Founder (if Cursor pre-stages ISO/VM/eject under explicit window authorization):** `0`.
- **Guest console interactions required from Founder:** `1` login + `1` single compound verification/validation command + `sudo poweroff`.
