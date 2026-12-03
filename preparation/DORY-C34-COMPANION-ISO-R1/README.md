# DORY-C34 Companion ISO R1 (`DORYC34C1`)

Status: `PREPARED / NOT ATTACHED` — candidate for independent Atlas review before any Founder-authorized deployment.
Authority: `NONE`. Does **not** modify approved `DORY-C34-R2.iso` / `STAGE.PY` / `PAYLOAD.ZIP`.

## Purpose

Offline Breadmaker delivery of the fail-closed R2 validate-only procedure so the Founder only authenticates and runs **one short command** after the companion ISO is attached (separate authorization). Keyboard SendKeys/PostMessage automation into Hyper-V basic session is **not** the delivery path.

## Contents (volume label `DORYC34C1`)

| File | Role | Pin |
| --- | --- | --- |
| `stage.py` | Exact copy of approved R2 launcher | `809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7` |
| `payload.zip` | Exact copy of approved R2 archive | `cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56` |
| `RUN.SH` | Companion wrapper (label `DORYC34C1`, 3-file inventory, explicit RC cleanup; 8.3-safe name) | see `SHA256SUMS.txt` |

ISO: `DORY-C34-C1-COMPANION.iso` — see `SHA256SUMS.txt` for full image hash.

## Founder one-liner (only after authorized attach of **this** ISO)

After guest login + `sudo -i`:

```bash
mkdir -p /mnt/c34r2 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34r2 && bash /mnt/c34r2/RUN.SH
```

Then record evidence / cleanup result and `poweroff`.

## Non-goals

- Do not attach or deploy until Founder authorizes.
- Do not confuse with approved `DORY-C34-R2.iso` (`DORYC34R2`, `CC0260EE…`, 71680 bytes).
- Validate-only; no containment apply; STOP remains STOP.
