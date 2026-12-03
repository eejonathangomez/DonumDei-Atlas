# DORY-C34 C3 → C4 Umount-Busy Correction

When: `2026-12-02` America/Los_Angeles  
Task: `DORY-C34-C3-UMOUNT-BUSY-CORRECTION-V1`  
Baseline tip: `87c7e2b` (`cursor/dory-c34-companion-integration-correction-ffe1`)  
Mode: MANUAL / BOUNDED DEFECT CORRECTION. AUTO-READY: NO. STOP: ASSERTED.

## Verdict

**PASS WITH CONDITIONS — C4 PREPARED; LIVE WINDOW NOT AUTHORIZED BY THIS FILE**

Live C3 remains **FAIL WITH CONDITIONS** (validate 0 / cleanup final=2). Separately versioned C4 companion corrects the optical Bash FD / umount-busy defect. MOCKED host qualification **17/17**. Prior C3/C2 suites still **23/23** and **11/11**. Host restored Off / empty DVD / preflight **11/11** / STOP. Exact next task: Founder-authorized `DORY-C34-C4-LIVE-VALIDATION-WINDOW-V1`.

## WS1 — Root cause

| Class | Finding |
| --- | --- |
| CONFIRMED (live C3) | `bash /mnt/c34c3/RUN.SH` → validation_rc=0; `umount: /mnt/c34c3: target is busy` → umount_rc=2 → final=2. Evidence: store live report + `media/dory-c34-c3-live-console.png`. |
| INFERENCE (strong) | Bash keeps the invoked script file open; that FD on ISO9660 holds the mount busy. |
| NOT REPRODUCED HERE | Full Linux kernel umount-busy with real Ubuntu mount — host has no Ubuntu WSL guest for real semantics; MOCKED stubs used. |

## WS2 — C4 correction

Tree: `preparation/DORY-C34-COMPANION-ISO-R4/` (never overwrites R2/C1/C2/C3).  
`stage.py` / `payload.zip` byte-identical to approved pins. No forced/lazy umount; no arbitrary kill; cleanup FAIL stays nonzero; marker only after cleanup PASS.

## WS3 — Tests

| Suite | Mode | Result |
| --- | --- | --- |
| `test_companion_c4_behavior.py` | MOCKED_HOST_GIT_BASH | **17/17 OK** |
| C3 regression | MOCKED | **23/23 OK** |
| C2 regression | MOCKED | **11/11 OK** |

## WS4 — Fingerprints + host

| Item | Value |
| --- | --- |
| C4 ISO | `b85f987fe95405f7414fa96f5dcbcabcaf4215ff691be11a7309a2f400543ff7` / 102400 / label `DORYC34C4` |
| RUN.SH | `a58c3eed23e6e4224316df4764d480c6de2180449210d8d7dd762ef4d77e93e2` |
| stage.py / payload.zip | `809c9098…` / `cc50d399…` (unchanged) |
| C1/C2/C3/R2 | MATCH prior pins |
| Preflight | **PASS 11/11** `2026-12-02T17:00:06.5523923-08:00` |
| STOP | local+published STOP on `9f4d6302`; READY/AUTO-READY absent |
| VMs / DVD | All four Off; Gateway DVD SCSI 0:1 empty |

Runbook (docs only): project store `docs/dory-c34-c4-next-window-runbook.md`.

## Exact next proposed task

`DORY-C34-C4-LIVE-VALIDATION-WINDOW-V1` — Founder-authorized attach of **C4 only**; stop at live validation authorization boundary until authorized.
