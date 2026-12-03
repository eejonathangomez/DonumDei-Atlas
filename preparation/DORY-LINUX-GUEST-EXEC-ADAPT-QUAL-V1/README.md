# DORY Linux Guest-Exec Transfer-VHDX Adapt QUAL V1

LOCAL CANDIDATE documentation for host-side adapt qualification.

## Authoritative QUAL report (Project store)

The executed QUAL report for this window lives in the DORY recovery-drill Project store:

`docs/dory-guest-exec-transfer-vhdx-linux-adapt-qual-v1.md`

## Host-side harness (AppData; not committed)

```text
C:\Users\eejon\AppData\Local\DORY_LinuxGuestExec_AdaptQual_V1\harness\
  DoryLinuxGuestExecAdapt.ps1
  Qualify-DoryLinuxGuestExecAdapt.ps1
```

Run (host-side synthetic only; no Start-VM):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\eejon\AppData\Local\DORY_LinuxGuestExec_AdaptQual_V1\harness\Qualify-DoryLinuxGuestExecAdapt.ps1
```

## Architecture

See `docs/architecture/DORY-LINUX-GUEST-EXEC-TRANSFER-VHDX-V1.md`.

## Continuity handshake delta

If applying onto the richer continuity handshake (`DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1`), merge the candidate section from this folder’s `CANDIDATE-HANDSHAKE-DELTA.md` into `docs/EFFICIENCY-LOOP-HANDSHAKE.md` §1b / host-operability without granting READY.
