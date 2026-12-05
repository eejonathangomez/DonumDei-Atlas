# Current operating roadmap

## Local pilot progress — December 5, 2026 Pacific

Gate **C.3.5 CLOSED** (R6.1.4 integrity pin sync LIVE PASS). Recovery checkpoint in progress using Dec 4 qualified Seagate Restic mechanisms. Gate C.4 execution package is **prepared only** — not authorized. See [C.3.5 recovery bundle](./recovery-checkpoint-2026-12-05-c35-qualified/README.md). This progress pointer grants no roadmap or execution approval.

## Local pilot progress — November 30, 2026 Pacific

The [C.3.4 parser remediation handoff](../reports/session-handoffs/2026-11-30/ATLAS-DORY-C34-PARSER-REMEDIATION-CLOSEOUT.md) remains historical context for the path into C.3.5.

This file is the retrieval record for the operating plan. It is not execution authority, not a second handshake, and not an approved master roadmap.

| Field | Value |
| --- | --- |
| Project | Donum Dei, with Atlas knowledge, DORY control, and Family Kanban |
| Mission | Recover the approved plan, the current milestone, decisions, and evidence from files |
| Record revision | `OPERATING-ROADMAP-RECORD-2026-11-15` |
| Approved roadmap version | `NONE` |
| Founder approval | NOT APPROVED. This revision does not approve a master roadmap |
| Provenance | Founder task `ATLAS PERSISTENT PLANNING AND HANDSHAKE IMPLEMENTATION — PHASE 1`, 2026-11-15. Parent Atlas commit `0a4a825f259a0c245a71aac6a96ab98df739a315` |
| Authorization status | NOT AUTHORIZED. A roadmap row cannot grant READY |

Chat memory cannot fill a missing field. Report `UNKNOWN` and name the missing file.

## Retained constraints

These constraints are retained by the Phase 1 task. They do not approve the milestones below.

| Constraint | Owner |
| --- | --- |
| Order remains Founder → Atlas → DORY → Cursor → DORY → Atlas/Founder | `docs/EFFICIENCY-LOOP-HANDSHAKE.md` |
| DORY execution still requires the existing publication path and safety authorization | `Publish-DoryAtomicReadyMailbox` only |
| Disaster recovery keeps three workstreams and the seven-step sequence | The recovery procedure. This file does not replace it |
| Family Kanban recovery includes source code and development history, and excludes live board data, session history, and the ticket ledger | Founder decision `FD-2026-11-15-04` |
| DORY production hardening stays separate from disaster recovery | No shared sequence |
| A proposal does not interrupt active work without approval | `planning/` on branch `atlas/planning` |
| Efficiency Standard V2 overnight / MANUAL=0 / STOP / AUTO-READY NO | `docs/recovery-checkpoint-2026-12-04/dory-overnight-execution-standard-v1.md` |

## Ordered milestones

An ordered list is not an approved sequence while the approved version is `NONE`.

| Order | Milestone | Status | Authoritative plan |
| --- | --- | --- | --- |
| 1 | Atlas knowledge foundation, curation, and discovery | REQUIRES RECONCILIATION | `ROADMAP.md`. Knowledge phases only. Last stated update 2026-07-08 |
| 2 | Founder-Away operating checkpoint | REQUIRES RECONCILIATION | `DORY_LOOP_CONTROL/atlas/README.md`, reconciled 2026-11-06. It contains stale runtime facts and is not current truth |
| 3 | Disaster recovery | RETAINED, not re-approved as a new plan | Three workstreams: recoverable data and credentials; one clean-environment drill; one maintained procedure. Procedure home: `C:\Users\eejon\AppData\Local\DORY_DR_Preparation\docs\RECOVERY.md`. Latest Seagate tip `613fc63b…`; B2 tip `d0e370b4…` (2026-11-12) |
| 4 | DORY production hardening | SEPARATE. NOT APPROVED for `main` | Local pilot: C.3.5 CLOSED; C.4 package prepared only; Worker / Gate D not opened |
| 5 | Persistent planning records | DOCUMENTATION ONLY | This file, the decision register, and `planning/` on `atlas/planning` |

No local file was found for a six-phase DORY operating roadmap. If that plan exists only in chat, its source is missing and its status is `UNKNOWN`.

## Current milestone

`UNKNOWN` as approved roadmap version. Local engineering state: **C.3.5 CLOSED**; next proposed (not authorized) is Gate C.4 adversarial acceptance after recovery checkpoint completes.

## Acceptance criteria

An approved version exists only after a Founder decision names all of the following:

- The approved roadmap version, replacing `NONE`
- The current milestone
- The acceptance checklist for that milestone
- The next authorized action

Until then, readers use the retained constraints and report the current milestone as `UNKNOWN`.

## Dependencies and blockers

| Item | State |
| --- | --- |
| Seagate incremental after `613fc63b…` | Pending Founder reconnect + password dialog |
| B2 offsite refresh including C.3.5 | Not in current auth |
| Gate C.4 live | Requires separate Founder auth |

## Next proposed action

Complete qualified Seagate recovery checkpoint; then Founder reviews C.4 package. Authorization status: `NOT AUTHORIZED` for C.4. Until then: `AWAIT FOUNDER` for Phase 4 hardware/password only.
