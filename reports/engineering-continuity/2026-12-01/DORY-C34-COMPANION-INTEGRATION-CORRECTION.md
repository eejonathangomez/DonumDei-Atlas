# DORY-C34 Companion Integration Correction (C2)

When: `2026-12-01` America/Los_Angeles  
Baseline: `e3956d112557a05c3b9d8c959b6459368ba71216`  
Authority: Atlas review-branch publication only. No media swap, inject, companion exec, forced power-off, canonical merge, or DORY control publication.

## Defects (C1) → Corrections (C2)

| # | Defect | Correction |
| --- | --- | --- |
| 1 | Founder mount then RUN.SH remount (ambiguous mount owner) | Founder one-liner is sole mount; RUN.SH verifies + owns umount |
| 2 | Inventory compared against unsorted filename list | LC_ALL=C sorted: `payload.zip run.sh stage.py wrapper.sha256` |
| 3 | Approved stage.py needs exactly 2 files; optical had 3 | Stage only `stage.py`+`payload.zip` into dedicated launch dir |

## Additional preserved controls

- Wrapper fingerprint (`WRAPPER.SHA256`) verified before launcher execution
- Admin NIC-down, expected MAC `00:15:5d:01:34:02`, no addresses, no unexpected routes
- Evidence hash/sync failures propagate; cleanup/isolation fail-closed
- Behavioral tests: 11/11 including real launcher inventory contract

## Artifact

- Path: `preparation/DORY-C34-COMPANION-ISO-R2/DORY-C34-C2-COMPANION.iso`
- Label: `DORYC34C2` · Size: `94208` · SHA-256: `3798a7ba09240178c31c8da4432fbb641331e7aa1f08971eef46ce5c57a61c2c`
- One-liner: `mkdir -p /mnt/c34c2 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34c2 && bash /mnt/c34c2/RUN.SH`

## Live window note

Gateway remained Running with original R2 attached during this correction. No swap/inject/exec performed. Prior guest validation: **UNKNOWN** (no host-readable guest evidence). Keyboard SendKeys path remains failed/unverified for guest delivery.

## Orderly shutdown + original DVD restoration (document only)

See `preparation/DORY-C34-COMPANION-ISO-R2/ORDERLY-SHUTDOWN-AND-DVD-RESTORE.md`. Execute only after Founder authorization.
