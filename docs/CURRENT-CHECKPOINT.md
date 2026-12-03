# Current checkpoint

## December 2, 2026 Pacific — C4 umount-busy correction (`cursor/dory-c34-companion-integration-correction-ffe1` + C4)

Campaign tip: [DORY-C34-C4-UMOUNT-BUSY-CORRECTION](../reports/engineering-continuity/2026-12-01/DORY-C34-C4-UMOUNT-BUSY-CORRECTION.md). Ancestral: C3 live FAIL WITH CONDITIONS (validate 0 / cleanup final=2), December final readiness `87c7e2b`, companion C2 `ebe02fb6`. This file is evidence. It cannot authorize READY, AUTO-READY, live companion deploy, STOP release, or product execution.

**Infrastructure:** Gateway orderly Off; DVD empty SCSI 0:1; host preflight **PASS 11/11** at `2026-12-02T17:00:06-08:00`; local+published STOP.

**Live C3 (preserved):** FAIL WITH CONDITIONS — store `docs/dory-c34-c3-live-validation-report.md` + `media/dory-c34-c3-live-console.png`. Do not treat as PASS.

**Companion C4:** `preparation/DORY-C34-COMPANION-ISO-R4/DORY-C34-C4-COMPANION.iso` label `DORYC34C4` sha256 `b85f987fe95405f7414fa96f5dcbcabcaf4215ff691be11a7309a2f400543ff7` (102400). Off-optical wrapper staging before umount. MOCKED behavioral tests **17/17**; C3/C2 regressions **23/23** / **11/11**. C1/C2/C3/R2 preserved. Runbook docs-only in project store.

**Next task, not authorized by this file:** `DORY-C34-C4-LIVE-VALIDATION-WINDOW-V1` per C4 next-window runbook.

## Historical — December 2 December Final Qualification Readiness (+ C3)

Campaign tip: [DORY-DECEMBER-FINAL-QUALIFICATION-READINESS](../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-FINAL-QUALIFICATION-READINESS.md). C3 ISO `13759b77…` / 100352. Live window later executed → FAIL WITH CONDITIONS (cleanup busy).

## Historical — December 1 Gate C.3.4 Execution Final Guard

Campaigns 01–04 + final execution readiness remain ancestral. Final-guard tip closed cleanup/`assert_isolated` RC-propagation ([DORY-C34-EXECUTION-FINAL-GUARD](../reports/engineering-continuity/2026-12-01/DORY-C34-EXECUTION-FINAL-GUARD.md)).

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Manual / execution provider | VERIFIED 2026-12-01 | `CURSOR / AUTO` (Cursor preferred manual provider; Codex secondary; production DORY worker remains Cursor) |
| Approved roadmap version | VERIFIED | `NONE` |
| Planning targets | VERIFIED as targets only | December 5–7 automated loop if qualification permits; December 14 secondary; Donum development before December 31 |
| DORY control | VERIFIED `2026-12-02 17:00 PST` | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73`. `v2/STOP` is `STOP` locally and on `origin/main`. READY, SYNC_STOP, and AUTO-READY absent |
| Live automated host preflight | VERIFIED `2026-12-02T17:00:06-08:00 (PST)` | Isolated worktree `Invoke-DoryC34HostPreflight.ps1` returned `PASS` (exit `0`, 11/11 checks, `authority_grant: none`) |
| Companion C4 | PREPARED / NOT ATTACHED | Off-optical staging; MOCKED 17/17; live Ubuntu unverified |
| Live C3 guest validation | FAIL WITH CONDITIONS | preflight 0 / validate 0 / cleanup final=2 (umount busy) |
| Protected product WIP | VERIFIED | `C:\Users\eejon\DonumDei-Atlas` (`ac676ce9`) and `DORY_LOOP_CONTROL` untracked WIP preserved untouched |
| Active Focus | VERIFIED | NO ACTIVE APPROVED FOCUS. AUTO-READY remains NO |
