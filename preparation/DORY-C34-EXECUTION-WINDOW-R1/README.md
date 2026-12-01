# Gate C.3.4 R2 Execution-Window Preparation (`DORY-C34-EXECUTION-WINDOW-R1`)

Status: `PREPARED / STOP-GATED` (`AUTO-READY: NO`, `v2/STOP = STOP`).
Authority Grant: `NONE` (read-only host verification + runbook preparation only; no VM boot, no ISO attachment, no guest execution performed).

## 1. Existing Qualified Mechanisms Reused

1. **Automated Host Safety Preflight:**
   - Script: `preparation/DORY-C34-HOST-PREFLIGHT-R1/Invoke-DoryC34HostPreflight.ps1`
   - Verified `2026-12-01T08:18:47-08:00 (PST)` (`PASS`, exit `0`, 10/10 checks).
2. **Approved R2 Validation-Only ISO Artifact:**
   - Path: `C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso`
   - Size: `71680` bytes
   - SHA-256: `CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D`
   - Contents: exactly 2 files (`STAGE.PY` + `PAYLOAD.ZIP`), pinning `ARCHIVE_PIN=cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56` and `MANIFEST_PIN=5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf`.
   - Launcher behavior: verifies prior R1 evidence at `/root/dory-c34-evidence.xgET7gRq`, validates pins & ASCII integrity, stages into `/root/dory-c34-*`, writes `/root/dory-c34-r2-evidence-*`, executes `c3.py preflight` + `c3.py validate` ONLY, and stops before `apply`.

## 2. Offline / Host-to-Guest Interaction Capability Audit (`VERIFIED` Read-Only)

Inspected on host `PGOMEZGONZALEZ` (`2026-12-01`, read-only):

- `Get-VMIntegrationService -VMName DORY-Pilot-Gateway`:
  - `Shutdown`: `Enabled = True`
  - `Guest Service Interface`: `Enabled = False`
  - `Heartbeat`: `Enabled = False`
  - `Key-Value Pair Exchange`: `Enabled = False`
  - `Time Synchronization`: `Enabled = False`
  - `VSS`: `Enabled = False`
- VM configuration: `DORY-Pilot-Gateway` (`9a6e591c-73ed-4e47-be52-763723eafae4`), `State = Off`, `Generation = 2`, `Version = 12.0`, `AutomaticStartAction = Nothing`, `AutomaticStopAction = ShutDown`, `CheckpointType = Disabled`.
- Host tools: `vmconnect.exe` and `hvc.exe` are present (`C:\WINDOWS\system32\`).
- **PowerShell Direct (`Invoke-Command -VMName` / `Enter-PSSession -VMName`):** Unsupported for Linux guests (requires Windows guest `vmicvmsession` / VMBus integration).
- **Host-to-Guest Network / SSH:** Absent by design (`DORY-Pilot-Private` is a `Private` Hyper-V switch with no host adapter; SSH is absent inside `dory-pilot-gateway`).
- **Conclusion:** Cursor cannot execute commands inside `DORY-Pilot-Gateway` autonomously. No new remote-execution framework is warranted or permitted under DORY isolation rules.

## 3. Operation Split: Cursor Local Host vs. Founder Execution Window

### What Cursor CAN Perform (Inside an Explicitly Authorized Window, or Read-Only Now)
- **Now (read-only, under `STOP`):** Run `Invoke-DoryC34HostPreflight.ps1`, inspect Hyper-V VM/switch/DVD/VHDX/disk state, verify R2 ISO SHA-256, and check DORY control `v2/STOP` / `v2/STATE.json`.
- **When Founder explicitly authorizes an execution window (`v2/STOP = CLEAR` or bounded Founder approval):**
  - Attach the approved R2 ISO to `DORY-Pilot-Gateway` (`Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path 'C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso'`).
  - Start `DORY-Pilot-Gateway` (`Start-VM -Name DORY-Pilot-Gateway`) and launch `vmconnect.exe localhost DORY-Pilot-Gateway` for the Founder.
  - After Founder completes the single guest command and shuts down `DORY-Pilot-Gateway`, verify post-window host state: VM `Off`, eject DVD (`Set-VMDvdDrive -Path $null`), re-run `Invoke-DoryC34HostPreflight.ps1` (PASS), and record the evidence into `dory-loop-control`.

### What Genuinely Requires Founder Intervention
1. Explicitly authorizing the R2 execution window (clearing/lifting the gate when ready).
2. Authenticating inside the `vmconnect` Hyper-V console for `DORY-Pilot-Gateway` and invoking the single guest command.
3. Copying/reporting the guest console output (`preflight: exit 0`, `validate: exit 0`, `/root/dory-c34-r2-evidence-*` path and hashes) back to the host/session so Cursor can record the result and re-verify host isolation.

## 4. Shortest Safe Single-Invocation Procedure (Gate C.3.4 R2)

1. **Pre-window host check (Cursor / Host):**
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\DonumDei-Atlas\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1
   ```
   Confirm exit code `0` (`PASS`, all 10 checks).

2. **Attach ISO & boot Gateway (only when Founder authorizes the window):**
   ```powershell
   Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path 'C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso'
   Start-VM -Name DORY-Pilot-Gateway
   vmconnect.exe localhost DORY-Pilot-Gateway
   ```

3. **Single-invocation guest command (Founder inside `DORY-Pilot-Gateway` console):**
   ```bash
   sudo sh -c 'mkdir -p /mnt/c34r2 && mount -o ro /dev/sr0 /mnt/c34r2 && python3 -IB /mnt/c34r2/stage.py; rc=$?; umount /mnt/c34r2; exit $rc'
   ```
   Expected outcome:
   - `Prior preflight` + `Prior validate` verified at `/root/dory-c34-evidence.xgET7gRq`
   - `preflight: exit 0`
   - `validate: exit 0`
   - `poweroff` after recording output: `sudo poweroff`

4. **Post-window host restoration & verification (Cursor / Host):**
   ```powershell
   Set-VMDvdDrive -VMName DORY-Pilot-Gateway -ControllerNumber 0 -ControllerLocation 1 -Path $null
   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\DonumDei-Atlas\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1
   ```
   Confirm exit code `0` (`PASS`).

## 5. Minimum Founder Intervention Metrics

- **Interactive Windows/Host clicks required:** 0 (if Cursor attaches ISO, boots VM, opens `vmconnect.exe`, and ejects ISO post-window under explicit window authorization).
- **Interactive guest console steps required:** 1 login + 1 single-line command (`sudo sh -c '...stage.py...'`) + `sudo poweroff`.
- **Expected command count inside guest:** 1 validation-only invocation (`stage.py` runs both `preflight` and `validate` automatically in sequence and stops before `apply`).
