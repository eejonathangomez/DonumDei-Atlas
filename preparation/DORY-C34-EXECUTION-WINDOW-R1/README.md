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
   - Launcher behavior (unchanged approved R2): requires `os.geteuid() == 0` and zero arguments (`len(sys.argv) == 1`), verifies prior R1 evidence at `/root/dory-c34-evidence.xgET7gRq`, validates archive/manifest/ASCII integrity, stages into `/root/dory-c34-*`, creates a new `/root/dory-c34-r2-evidence-*` directory for this invocation, writes `provenance.txt` as `<staged_path>\n<ARCHIVE_PIN>\n<MANIFEST_PIN>\n`, executes `c3.py preflight` + `c3.py validate` ONLY, prints `Staged at <staged>; evidence at <evidence>`, and stops before `apply`.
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
7. **Attach ISO, start VM & open console (ONLY inside an explicitly Founder-authorized window; Cursor executes these host mutations after Founder authorization — Founder does not run routine Windows commands):**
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
   - **Safeguard 10:** Enforce guest interface isolation BEFORE launcher execution (fail closed; **explicit RCs — never depend exclusively on `set -e`/`set +e`**): only `lo` + one physical NIC (`eth0`), `eth0` administratively DOWN with no IPv4/IPv6 addresses, and `nft list tables` succeeds with empty output. Display-only `ip`/`nft` output is not sufficient; a failed `ip`/`nft` command must abort.
   - **Safeguard 11:** Validate-only execution (`python3 -IB` on the verified optical `stage.py`; runs `c3.py preflight` + `c3.py validate` ONLY and stops before `apply`)
   - **Safeguard 12:** Bind and verify evidence to **this exact launcher invocation** (never accept the newest `dory-c34-r2-evidence-*` directory by mtime alone). Capture the evidence path printed as `Staged at <staged>; evidence at <evidence>`, then verify `provenance.txt` matches `<staged>\ncc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56\n5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf\n`, required files exist and are non-empty, `preflight.exit`/`validate.exit` are `0` for a PASS run, and record SHA-256 fingerprints before shutdown.
   - **Safeguard 13:** Confirm guest isolation AFTER execution on **both success and failure paths** with explicit RC capture from every isolation assertion (still only `lo` + `eth0`, `eth0` DOWN, no addresses, `nft list tables` succeeds empty). Isolation failure after validation must never be classified PASS.
   - **Safeguard 14:** Safe unmount and shutdown — always attempt `umount /mnt/c34r2` even when isolation verification fails; confirm unmount (no mount remaining) before `sudo poweroff`. Unmount failure must never be classified PASS. Cleanup failure yields nonzero final RC (`3` isolation / `2` unmount) while a successful cleanup preserves the original validation RC.

   Canonical testable implementation: `preparation/DORY-C34-EXECUTION-WINDOW-R1/guest_r2_validate.sh` (behavioral fixtures in `test_guest_r2_validate_behavior.py`). Approved R2 ISO/launcher remain unmodified.

   Single copy-pasteable Founder guest command (fail-closed; explicit RCs; preserves original validation RC only when cleanup PASS; attempts unmount even if isolation fails):
   ```bash
   sudo bash -c '
   assert_isolated() {
     ip -br link >/dev/null
     IP_RC=$?
     [ "$IP_RC" -eq 0 ] || { echo "assert_isolated: ip -br link failed (rc=$IP_RC)" >&2; return 1; }
     LINES="$(ip -br link)"
     IP_RC=$?
     [ "$IP_RC" -eq 0 ] || { echo "assert_isolated: ip -br link capture failed (rc=$IP_RC)" >&2; return 1; }
     printf "%s\n" "$LINES" | grep -Eq "^lo[[:space:]]" || { echo "assert_isolated: lo missing" >&2; return 1; }
     PHYS="$(printf "%s\n" "$LINES" | awk "\$1!=\"lo\" {print \$1}")"
     COUNT="$(printf "%s\n" "$PHYS" | sed "/^$/d" | wc -l | tr -d "[:space:]")"
     [ "$COUNT" = "1" ] || { echo "assert_isolated: unexpected NIC inventory: [$PHYS]" >&2; return 1; }
     [ "$PHYS" = "eth0" ] || { echo "assert_isolated: expected eth0, got [$PHYS]" >&2; return 1; }
     printf "%s\n" "$LINES" | grep -Eq "^eth0[[:space:]]+DOWN([[:space:]]|$)" || { echo "assert_isolated: eth0 is not administratively DOWN" >&2; return 1; }
     ADDR="$(ip -br addr show eth0)"
     IP_RC=$?
     [ "$IP_RC" -eq 0 ] || { echo "assert_isolated: ip -br addr show eth0 failed (rc=$IP_RC)" >&2; return 1; }
     if printf "%s\n" "$ADDR" | grep -Eq "[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+"; then
       echo "assert_isolated: eth0 still addressed: $ADDR" >&2; return 1
     fi
     if printf "%s\n" "$ADDR" | awk "{for (i=3;i<=NF;i++) if (\$i ~ /::/ || (gsub(/:/,\"&\",\$i)>5)) found=1} END {exit found?0:1}"; then
       echo "assert_isolated: eth0 still addressed: $ADDR" >&2; return 1
     fi
     NFT_OUT="$(nft list tables 2>/dev/null)"
     NFT_RC=$?
     [ "$NFT_RC" -eq 0 ] || { echo "assert_isolated: nft list tables failed (rc=$NFT_RC)" >&2; return 1; }
     [ -z "$NFT_OUT" ] || { echo "assert_isolated: unexpected nftables tables: [$NFT_OUT]" >&2; return 1; }
     return 0
   }
   MOUNTED=0
   RC=1
   CLEANUP_ISO_RC=0
   CLEANUP_UMOUNT_RC=0
   FINAL_RC=0
   cleanup() {
     assert_isolated
     CLEANUP_ISO_RC=$?
     if [ "$MOUNTED" -eq 1 ]; then
       if umount /mnt/c34r2; then
         if mountpoint -q /mnt/c34r2; then
           echo "cleanup: /mnt/c34r2 still mounted after umount" >&2
           CLEANUP_UMOUNT_RC=2
         else
           MOUNTED=0
           CLEANUP_UMOUNT_RC=0
         fi
       else
         echo "cleanup: umount /mnt/c34r2 failed" >&2
         CLEANUP_UMOUNT_RC=2
       fi
     else
       CLEANUP_UMOUNT_RC=0
     fi
     if [ "$CLEANUP_ISO_RC" -ne 0 ] || [ "$CLEANUP_UMOUNT_RC" -ne 0 ]; then
       if [ "$CLEANUP_ISO_RC" -ne 0 ]; then FINAL_RC=3; else FINAL_RC="$CLEANUP_UMOUNT_RC"; fi
       echo "cleanup: FAIL isolation_rc=$CLEANUP_ISO_RC umount_rc=$CLEANUP_UMOUNT_RC final=$FINAL_RC (validation_rc=$RC)" >&2
       return "$FINAL_RC"
     fi
     FINAL_RC="$RC"
     echo "cleanup: PASS isolation+umount; preserving validation_rc=$FINAL_RC" >&2
     return "$FINAL_RC"
   }
   assert_isolated || exit 1
   [ "$(blkid -s LABEL -o value /dev/sr0)" = "DORYC34R2" ] || exit 1
   mkdir -p /mnt/c34r2 || exit 1
   mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34r2 || exit 1
   MOUNTED=1
   [ "$(ls -1A /mnt/c34r2 | tr A-Z a-z | sort | tr "\n" " ")" = "payload.zip stage.py " ] || { RC=1; cleanup; exit $?; }
   STAGE_PATH="$(find /mnt/c34r2 -maxdepth 1 -iname stage.py -print)"
   [ -n "$STAGE_PATH" ] || { RC=1; cleanup; exit $?; }
   echo "809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7  $STAGE_PATH" | sha256sum -c - || { RC=1; cleanup; exit $?; }
   OUT="$(mktemp)"
   python3 -IB "$STAGE_PATH" >"$OUT" 2>&1
   RC=$?
   cat "$OUT"
   STAGE_LINE="$(grep -E "^Staged at .*evidence at " "$OUT" | tail -n 1 || true)"
   [ -n "$STAGE_LINE" ] || { RC=1; cleanup; exit $?; }
   EVDIR="${STAGE_LINE##*evidence at }"
   STAGED="${STAGE_LINE#Staged at }"
   STAGED="${STAGED%%; evidence at *}"
   [ -d "$EVDIR" ] && [ -d "$STAGED" ] || { RC=1; cleanup; exit $?; }
   printf "%s\n" "$STAGED" "cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56" "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf" | cmp -s - "$EVDIR/provenance.txt" || { echo "provenance.txt does not match this invocation" >&2; RC=1; cleanup; exit $?; }
   for f in provenance.txt preflight.log preflight.exit validate.log validate.exit; do
     [ -f "$EVDIR/$f" ] && [ -s "$EVDIR/$f" ] || { echo "missing or empty evidence file: $f" >&2; RC=1; cleanup; exit $?; }
   done
   [ "$(tr -d "[:space:]" <"$EVDIR/preflight.exit")" = "0" ] || { RC=1; cleanup; exit $?; }
   if [ "$RC" -eq 0 ]; then
     [ "$(tr -d "[:space:]" <"$EVDIR/validate.exit")" = "0" ] || { RC=1; cleanup; exit $?; }
   else
     [ "$(tr -d "[:space:]" <"$EVDIR/validate.exit")" != "0" ] || { echo "validate.exit must be nonzero when launcher rc!=0" >&2; cleanup; exit $?; }
   fi
   sync
   ls -la "$EVDIR"
   sha256sum "$EVDIR"/provenance.txt "$EVDIR"/preflight.log "$EVDIR"/preflight.exit "$EVDIR"/validate.log "$EVDIR"/validate.exit
   cleanup
   exit $?'
   ```
   After recording console output/hashes (and confirming cleanup reported `PASS` with successful unmount + post-execution isolation — never treat isolation/unmount FAIL as PASS), shut down cleanly:
   ```bash
   sudo poweroff
   ```
9. **Safeguard 15 — DVD restoration (`$null`) and final host preflight:**
   Once `DORY-Pilot-Gateway` reaches `Off`, restore empty DVD and re-run host preflight:
   ```powershell
   Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path $null
   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1
   ```
   Confirm exit code `0` (`PASS`, 11/11 checks). Retain console/host evidence in the Founder session transcript / Atlas continuity reports only. Do **not** write evidence into `DORY_LOOP_CONTROL` or `atlas/manual-results` under this authorization.

## 4. Minimum Founder Intervention Metrics

- **Host clicks / commands required from Founder (if Cursor pre-stages ISO/VM/`vmconnect`/eject under explicit window authorization):** `0`.
- **Guest console interactions required from Founder:** `1` login + `1` single compound verification/validation command + `sudo poweroff`.
- **Evidence publication:** Not authorized into DORY control / `atlas/manual-results` for this Gate C.3.4 R2 window.
