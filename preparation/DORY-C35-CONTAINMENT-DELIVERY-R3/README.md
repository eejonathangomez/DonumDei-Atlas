# DORY C.3.5 Containment Delivery R3 (`DORYC35R3`)

Status: `PREPARED / NOT ATTACHED` — fail-closed correction candidate after Atlas C35-R2 review.  
Authority: `NONE` for live application until Founder-authorized live window naming **this** ISO.  
AUTO-READY: NO. STOP remains asserted. Does **not** overwrite C35-R1 / C35-R2 / C34-C4 / approved R2.

## Fail-closed corrections vs C35-R2

- `export_evidence` requires `verified=True`; missing/malformed evidence fails closed; never `final_rc=0` on evidence verify fail
- Full `DELIVERY.SHA256SUMS` pin + exact membership before staged exec; wrapper pin before optical invoke
- SIGINT/SIGTERM across full coordinator lifecycle; deterministic interrupt recovery
- Exclusive lifecycle concurrency lock; no recovery mutation after preflight refusal
- Recovery fail → link-down + firewall retention
- Final export uses post-rollback artifact names (`squid.conf.before-rollback`)
- Acceptance requires admin NIC `pilot0` UP, exact `172.31.253.1/30`, sole `dory_pilot` + live==journal==expected policy
- Approved R2 nft/squid/c3/yaml/SHA256SUMS bytes unchanged

## Founder one-liner (only after authorized live attach of **this** ISO)

```bash
mkdir -p /mnt/c35r3 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c35r3 && DORY_C35_LIVE_APPLY=1 bash /mnt/c35r3/RUN.SH
```

## Qualification

- `test_fail_closed_r3_behavior.py` — **11/11 OK** (`MOCKED_HOST`)
- `test_delivery_r3_behavior.py` — **10/10 OK** (`MOCKED_HOST_GIT_BASH`)
- `DORY-C35-CONTAINMENT-R2/test_containment_r2.py` — **14/14 OK** (`MOCKED`)
- Live Ubuntu: **NOT RUN** this task
