# DORY C.3.5 Containment Delivery R4 (`DORYC35R4`)

Status: `PREPARED / NOT ATTACHED` — Phase 0 Atlas findings closed; awaiting Founder live auth of **this** ISO.  
Authority: `NONE` until Founder authorizes this exact ISO in chat.  
AUTO-READY: NO. STOP asserted. Does **not** overwrite C35-R1/R2/R3 / C34-C4 / approved R2.

## Phase 0 corrections vs C35-R3

- Independent `REVIEWED_DELIVERY_PIN` (full SHA-256 of `DELIVERY.SHA256SUMS`) before staged exec
- Independent `REVIEWED_WRAPPER_BODY_PIN` (stable body hash) + `WRAPPER.SHA256` full-file pin before optical invoke
- Recovery fail claims `link_down_firewall_retained` **only** when live observe confirms link-down **and** firewall present; failed/unverified hold-down stays failed

## Founder one-liner (only after Founder auth of **this** ISO)

```bash
mkdir -p /mnt/c35r4 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c35r4 && DORY_C35_LIVE_APPLY=1 bash /mnt/c35r4/RUN.SH
```

## Qualification (MOCKED)

- `test_phase0_r4_behavior.py` — **8/8 OK** (`MOCKED_HOST`)
- `DORY-C35-CONTAINMENT-R2/test_containment_r2.py` — **14/14 OK** (`MOCKED`)
- Live Ubuntu: **NOT RUN** until Founder auth
