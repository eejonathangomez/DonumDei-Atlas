# DORY C.3.5 Containment R2 — Minimum Delivery Candidate (R1)

Status: `PREPARED / NOT LIVE-QUALIFIED` — **STOP FOR ATLAS REVIEW** before any guest attach or apply.  
Authority: `NONE` for live application until Atlas/Founder review clears this artifact.  
AUTO-READY: NO. STOP remains asserted.

## Why this exists

Independently verified guest delivery for `containment_r2.py` was **unavailable**:
- Approved `DORY-C34-R2.iso` / C4 companion deliver `stage.py`+`payload.zip` for **validate-only** (`preflight`/`validate` via unqualified `c3.py`).
- `preparation/DORY-C35-CONTAINMENT-R2/containment_r2.py` is a host library (**14/14 MOCKED** adversarial tests) with **no CLI** and **no optical delivery**.

This R1 package is the minimum candidate: off-optical wrapper + thin guest CLI + byte-identical approved R2 payload + `containment_r2.py`.

## Does NOT auto-apply

`RUN.SH` only stages off-optical, verifies inventory/pins, materializes `/root/dory-c35-r1-launch.*`, prints phase commands, umounts. Founder must run explicit short CLI phases after review authorization.

## Fingerprints

See `SHA256SUMS.txt`. Label `DORYC35R1`.

## Proposed Founder one-liner (ONLY after review clears attach)

```bash
mkdir -p /mnt/c35r1 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c35r1 && bash /mnt/c35r1/RUN.SH
```

Then short phase commands printed by RUN.SH (`guest_r2_cli.py` preflight → validate → apply → accept → export → rollback → export).

## Qualification

- Containment R2 adversarial suite: **14/14 OK** (`MOCKED` FakeGatewayRunner) — not live Ubuntu.
- This delivery ISO: host-built + mount-verified only. **Live guest UNVERIFIED**.
