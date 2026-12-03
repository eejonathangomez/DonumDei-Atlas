# Current checkpoint

## December 2, 2026 Pacific — C35-R2 fail-closed correction → C35-R3 (`cursor/dory-c34-companion-integration-correction-ffe1`)

Campaign tip: [DORY-C35-R2-FINAL-FAIL-CLOSED-CORRECTION](../reports/engineering-continuity/2026-12-01/DORY-C35-R2-FINAL-FAIL-CLOSED-CORRECTION.md). Ancestral: C35-R2 qualification `00d2452`, C35-R1 `8a2e9ca`, C4 live PASS. This file is evidence. It cannot authorize READY, AUTO-READY, STOP release, live C.3.5, or product execution.

**Infrastructure:** all four VMs Off; DVD empty; host preflight **PASS 11/11** at `2026-12-02T17:50:05-08:00`; local+published STOP.

**C35-R3 delivery (new versioned candidate):** `preparation/DORY-C35-CONTAINMENT-DELIVERY-R3/DORY-C35-R3-CONTAINMENT-DELIVERY.iso` label `DORYC35R3` sha256 `f81078d5b21552935e4b4a778e852225899eeaa9b4897d66528d7325d899564a` (159744). MOCKED fail-closed 11/11 + delivery 10/10 + adversarial 14/14. C35-R1 / C35-R2 / C4 / R2 preserved. Live apply **not** executed.

**C35-R2 delivery (preserved):** `202315576dff0d5b2192d56b4aa29ab3a984b4a267f71842869187277c9f37ca` / 147456 / `DORYC35R2`.

**Live C4 (preserved):** PASS. Gate C.3.4 companion validate-only closed on tip `9f09b3a`.

**Next task, not authorized by this file:** `DORY-C35-CONTAINMENT-R2-LIVE-APPLICATION-WINDOW-V1` with newly reviewed **C35-R3** ISO + separate Founder auth.

## Historical — C35-R2 delivery final qualification

MOCKED-qualified at tip `00d2452`; superseded as live candidate by C35-R3 fail-closed correction; ISO bytes preserved.

## Historical — C4 umount-busy correction / C3 live FAIL

C3 live FAIL WITH CONDITIONS (cleanup busy) preserved. C4 correction prepared off-optical staging before this live PASS.

## Historical — December 1 Gate C.3.4 Execution Final Guard

Campaigns 01–04 + final execution readiness remain ancestral ([DORY-C34-EXECUTION-FINAL-GUARD](../reports/engineering-continuity/2026-12-01/DORY-C34-EXECUTION-FINAL-GUARD.md)).

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Approved roadmap version | VERIFIED | `NONE` |
| DORY control | VERIFIED `2026-12-02 17:50 PST` | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73`. `v2/STOP` is `STOP` locally and on `origin/main`. READY/SYNC_STOP/AUTO-READY absent |
| Live automated host preflight | VERIFIED `2026-12-02T17:50:05-08:00 (PST)` | `PASS` 11/11, `authority_grant: none` |
| Gate C.3.4 companion live | VERIFIED PASS | C4 live validate-only; cleanup PASS |
| Gate C.3.5 containment | PREPARED / NOT EXECUTED | R3 MOCKED fail-closed correction; live UNVERIFIED |
| Protected product WIP | VERIFIED | `ac676ce9` and `DORY_LOOP_CONTROL` WIP preserved |
| Active Focus | VERIFIED | NO ACTIVE APPROVED FOCUS. AUTO-READY remains NO |
