# Current checkpoint

## Gate C.3.5 qualified milestone — December 5, 2026 Pacific

**C.3.5 CLOSED** on R6.1.4 LIVE PASS (`v2.1-c35-r6.1.4-integrity-pin-sync`). Recovery checkpoint auth `DORY-C35-QUALIFIED-MILESTONE-RECOVERY-CHECKPOINT-V1` preserves the baseline before Gate C.4.

| Field | Value |
| --- | --- |
| ISO SHA-256 | `a611626c5aa46837c0aaa60bef8ad46c4545d4a487b5ca9ca05e68449bf8bb6d` |
| MANIFEST_PIN | `f2978fc1cbcec00b77d66ff3db3295f6ab993b9b724e740963ea3cd0c34c1270` |
| Prior Seagate snapshot (preserve) | `613fc63b713063e7494a9981f577e25cb82e831f3b0a1c9ce53d5a1d4b0ab34c` |
| Git base | `7f0d95b49a94f8ac5063423533878bc59a3854af` |
| Protected WIP | `ac676ce9501cd843f2e7eb3a0a944ca1fab1fafa` |
| Host preflight (Phase 1) | PASS 11/11 |
| C.4 / Worker / merge | Not started · AUTO-READY NO · STOP held |

Bundle: [recovery-checkpoint-2026-12-05-c35-qualified](./recovery-checkpoint-2026-12-05-c35-qualified/README.md). Handoff: [2026-12-05 session](../reports/session-handoffs/2026-12-05/ATLAS-DORY-C35-QUALIFIED-MILESTONE-RECOVERY-CHECKPOINT.md). This pointer grants no production authority.

## Local Gate C.3.4 continuation — November 30, 2026 Pacific

[Parser remediation handoff](../reports/session-handoffs/2026-11-30/ATLAS-DORY-C34-PARSER-REMEDIATION-CLOSEOUT.md) records successful executable delivery, the installed nft parser failure, and the host-verified LF-only R2 candidate. Historical relative to C.3.5 close.

## Latest recovery disposition (historical)

**Technical checkpoint PASS (November 25, 2026 Pacific).** Snapshot 3598c305 passed authenticated targeted same-machine recovery. See the [recovery closeout](../reports/session-handoffs/2026-11-25/ATLAS-DORY-RECOVERY-CHECKPOINT-CLOSEOUT-V1.md). Superseded for Seagate tip by Dec 4 snapshot `613fc63b…`, then by the Dec 5 incremental when complete.


> **CURRENT HANDOFF (2026-11-22):** The checkpoint rows below are historical and **not** current execution state. Read [the consolidated Founder-aligned engineering continuity plan](../planning/ATLAS-DORY-EVIDENCE-FIRST-ENGINEERING-CONTINUITY-2026-11-22.md) and then independently reconcile live control/runtime/manual-results evidence. Latest report: DORY sequence 634 BLOCKED, last completed 632, STOP asserted; terminal acknowledgement progression is blocked; sequence 635 not published. This pointer is documentation only, not execution authority.


This file is a living evidence record. It cannot authorize READY, AUTO-READY, publication, or product execution.

Labels: `VERIFIED` was read while writing this file. `REPORTED` comes from a named record and was not repeated here. `UNKNOWN` was not read. `HISTORICAL` is an older record and is not current truth.

| Field | State | Value |
| --- | --- | --- |
| Active priority | REPORTED | Founder direction on 2026-11-15: finish emergency recovery, complete backup and recovery tests, return to Donum, then improve Atlas planning without interrupting product work. The approved roadmap version remains `NONE` |
| Current milestone | REPORTED | No approved product milestone. `docs/CURRENT-OPERATING-ROADMAP.md` keeps the approved version at `NONE`. Local pilot: C.3.5 CLOSED; C.4 package prepared only |
| Last completed continuity work | VERIFIED | Dec 4 recovery candidate `7f0d95b49a94f8ac5063423533878bc59a3854af`; C.3.5 R6.1.4 LIVE PASS 2026-12-05 |
| Desktop Atlas `main` | UNKNOWN | Not re-read for this checkpoint write |
| DORY sequence | UNKNOWN | Not re-read for this checkpoint write; STOP held / AUTO-READY NO per campaign auth |
| Safety | VERIFIED | Campaign holds STOP; AUTO-READY NO; no C.4 live |
| Backup compares | REPORTED | Seagate `613fc63b…` PASS Dec 4. B2 `d0e370b4…` last verified 2026-11-12. Dec 5 Seagate incremental pending reconnect |
| Protected WIP | VERIFIED | `ac676ce9501cd843f2e7eb3a0a944ca1fab1fafa` preserved on `atlas/planning` |
| Live GitHub control and product tips | UNKNOWN | Not read for this checkpoint |
| Independent credential access and independent-machine restore | UNKNOWN | Historical B2 restore verified 2026-11-12; not re-drilled |
| Runner liveness | UNKNOWN | Not enumerated for this checkpoint |
| `8c63b6ee` | HISTORICAL | Named in older reconciliation as NOT VERIFIED. Do not promote it |

## Evidence references

- `docs/recovery-checkpoint-2026-12-05-c35-qualified/`
- `reports/engineering-continuity/LATEST.md`
- `reports/session-handoffs/LATEST.md`
- `docs/CURRENT-OPERATING-ROADMAP.md`
- `docs/decisions/FOUNDER-DECISION-REGISTER.md`

## Blockers

Seagate reconnect + restic password dialog required to complete Phase 4 incremental after `613fc63b…`. B2 offsite not refreshed since 2026-11-12 (separate auth).

## Next action

Proposed, not authorized by this file: complete Seagate incremental restore-verify disconnect cycle; then Founder decides on Gate C.4 package auth. This checkpoint does not grant C.4.
