# DORY-C34 Companion ISO C2 (`DORYC34C2`)

Status: `PREPARED / NOT ATTACHED` — corrected companion candidate for Atlas/Founder review.
Authority: `NONE`. Does **not** modify approved `DORY-C34-R2.iso` / `STAGE.PY` / `PAYLOAD.ZIP`.
Supersedes delivery candidate C1 (`DORYC34C1`) for the three Atlas integration defects below.

## Corrections vs C1

1. **Single mount owner** — Founder one-liner mounts `/dev/sr0` once to `/mnt/c34c2`. `RUN.SH` never remounts; it verifies the mount and owns umount in cleanup.
2. **Sorted optical inventory** — expected inventory is LC_ALL=C sorted: `payload.zip run.sh stage.py wrapper.sha256`.
3. **Two-file launcher contract** — approved `stage.py` requires exactly `{stage.py, payload.zip}` in its parent directory. C2 copies those two files byte-for-byte into a dedicated root-owned launch dir before invoking the launcher.

## Contents (volume label `DORYC34C2`)

| File | Role | Pin |
| --- | --- | --- |
| `stage.py` | Exact copy of approved R2 launcher | `809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7` |
| `payload.zip` | Exact copy of approved R2 archive | `cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56` |
| `RUN.SH` | Companion C2 wrapper | `c826e1d9aefc48834fe89e10c0aa28d38a12028ee95b6cb0385ebd9568693b5e` |
| `WRAPPER.SHA256` | Wrapper fingerprint pin (verified before launcher exec) | content = RUN.SH hash |

ISO: `DORY-C34-C2-COMPANION.iso` — see `SHA256SUMS.txt`.

## Founder one-liner (only after authorized attach of **this** ISO)

After guest login + `sudo -i`:

```bash
mkdir -p /mnt/c34c2 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34c2 && bash /mnt/c34c2/RUN.SH
```

## Qualification

`test_companion_c2_behavior.py` — 11 behavioral tests including real approved `stage.py` inventory contract (2-file accept / 3-file reject) plus stubbed full-wrapper path (mount ownership, sorted inventory, wrapper pin, MAC/routes/addresses, umount fail-closed, validation RC preservation).

## Non-goals

- Do not attach, swap media, inject keyboard, or execute under the current live window unless Founder authorizes separately.
- Do not confuse with approved `DORY-C34-R2.iso` (`DORYC34R2`, `CC0260EE…`, 71680 bytes) or C1 (`DORYC34C1`).
- Validate-only; STOP remains STOP.
