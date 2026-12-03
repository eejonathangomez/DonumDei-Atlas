# Current checkpoint

## December 2, 2026 Pacific — C4 live validation PASS (`cursor/dory-c34-companion-integration-correction-ffe1`)

Campaign tip: [DORY-C34-C4-LIVE-VALIDATION](../reports/engineering-continuity/2026-12-01/DORY-C34-C4-LIVE-VALIDATION.md). Ancestral: C4 umount-busy correction, C3 live FAIL WITH CONDITIONS (historical), December final readiness. This file is evidence. It cannot authorize READY, AUTO-READY, STOP release, C.3.5, or product execution.

**Infrastructure:** Gateway orderly Off (`Stop-VM` no Force `2026-12-02T17:16:05-08:00`); DVD empty SCSI 0:1; host preflight **PASS 11/11** at `2026-12-02T17:16:23-08:00`; local+published STOP.

**Live C4:** **PASS** — off-optical staging `/root/dory-c34-c4-run.xG5JjL`; preflight 0; validate 0; cleanup PASS `validation_rc=0`. Screenshot in project store `media/dory-c34-c4-live-console.png`.

**Companion C4:** `preparation/DORY-C34-COMPANION-ISO-R4/DORY-C34-C4-COMPANION.iso` label `DORYC34C4` sha256 `b85f987fe95405f7414fa96f5dcbcabcaf4215ff691be11a7309a2f400543ff7` (102400). C1/C2/C3/R2 preserved.

**Recommend:** Gate C.3.4 companion validate-only closed on tip `9f09b3a`.  
**Next task, not authorized by this file:** `DORY-C35-CONTAINMENT-R2-LIVE-APPLICATION-WINDOW-V1`. Do **not** execute C.3.5 from this checkpoint.

## Historical — C4 umount-busy correction / C3 live FAIL

C3 live FAIL WITH CONDITIONS (cleanup busy) preserved. C4 correction prepared off-optical staging before this live PASS.

## Historical — December 1 Gate C.3.4 Execution Final Guard

Campaigns 01–04 + final execution readiness remain ancestral ([DORY-C34-EXECUTION-FINAL-GUARD](../reports/engineering-continuity/2026-12-01/DORY-C34-EXECUTION-FINAL-GUARD.md)).

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Approved roadmap version | VERIFIED | `NONE` |
| DORY control | VERIFIED `2026-12-02 17:16 PST` | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73`. `v2/STOP` is `STOP` locally and on `origin/main`. READY/SYNC_STOP/AUTO-READY absent |
| Live automated host preflight | VERIFIED `2026-12-02T17:16:23-08:00 (PST)` | `PASS` 11/11, `authority_grant: none` |
| Gate C.3.4 companion live | VERIFIED PASS | C4 live validate-only; cleanup PASS |
| Gate C.3.5 containment | PREPARED / NOT EXECUTED | R2 MOCKED only; live UNVERIFIED |
| Protected product WIP | VERIFIED | `ac676ce9` and `DORY_LOOP_CONTROL` WIP preserved |
| Active Focus | VERIFIED | NO ACTIVE APPROVED FOCUS. AUTO-READY remains NO |
