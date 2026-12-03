# DORY C.3.5 Containment Delivery R2 (`DORYC35R2`)

Status: `PREPARED / NOT ATTACHED` — final qualification candidate after Atlas R1 review.  
Authority: `NONE` for live application until Founder-authorized live window.  
AUTO-READY: NO. STOP remains asserted. Does **not** overwrite C35-R1 / C34-C4 / approved R2.

## Corrections vs C35-R1

- Trap cleanup on every staging failure/interrupt
- Case-insensitive `optical_file` resolution (no hardcoded ISO casing)
- Verify every staged executable/policy against `DELIVERY.SHA256SUMS` + approved `SHA256SUMS`
- Root ownership + restrictive perms + exact inventory
- Owned-optical umount only (refuse unrelated media); delete only `/root/dory-c35-r2-*` temps
- Normal optical umount **before** application readiness
- Bounded `guest_coordinator.py` lifecycle with explicit `DORY_C35_LIVE_APPLY=1` before mutation
- One Founder procedure (not eight typed commands)

## Founder one-liner (only after authorized live attach of **this** ISO)

```bash
mkdir -p /mnt/c35r2 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c35r2 && DORY_C35_LIVE_APPLY=1 bash /mnt/c35r2/RUN.SH
```

Lifecycle (automatic after stage+umount): preflight → validate → apply → accept → export → rollback → baseline verify → final export.

## Qualification

- `test_delivery_r2_behavior.py` — **10/10 OK** (`MOCKED_HOST_GIT_BASH`)
- `DORY-C35-CONTAINMENT-R2/test_containment_r2.py` — **14/14 OK** (`MOCKED`)
- Live Ubuntu: **NOT RUN** this task
