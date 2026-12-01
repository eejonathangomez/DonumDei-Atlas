# Current checkpoint

## December 1, 2026 Pacific — acceleration campaign

Campaign `DORY-DECEMBER-ACCELERATION-CAMPAIGN-01-V1` reconciled local November 30 continuity with the published November 26 planning tip. The durable record is [DORY-DECEMBER-ACCELERATION-CAMPAIGN-01](../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md). This file is evidence. It cannot authorize READY, AUTO-READY, publication, or product execution. It also cannot authorize STOP release or a guest session.

**Next task, not authorized by this file:** Founder-operated Gate C.3.4 R2 guest validation of the already reviewed artifacts. Do not modify R2. Stop before containment application.

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Manual provider | VERIFIED as a Founder decision in this campaign | Cursor preferred. Codex secondary. Production DORY worker remains Cursor |
| Approved roadmap version | VERIFIED | `NONE` |
| Planning targets | VERIFIED as targets only | December 5–7 automated loop if qualification permits; December 14 secondary; Donum development before December 31 |
| DORY control | VERIFIED 2026-12-01 | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73` matches GitHub. Sequence 636, turn DORY, status COMPLETE, qualification YELLOW. STOP file contains `STOP`. READY, SYNC_STOP, and AUTO-READY absent. `publish_enabled` false |
| Manual results | VERIFIED 2026-12-01 | `atlas/manual-results` `f97616781ac3cdd95cc63d1dac7c31d2288b4e52`. `LATEST.md` is still the November 25 recovery BLOCKED record. It is not current pilot evidence |
| R2 artifacts | VERIFIED local hashes and size | ISO `cc0260ee04856ae73210559e4b971fa6a11f12d437914f7072b7951032da2b0d`, 71680 bytes. Launcher, archive, and manifest pins match the campaign. Not installed-parser qualification |
| Immediate gate | REPORTED by the November 30 Founder observations, not re-run | Gate C.3.4 R2 guest validation remains the next guest task. Original nftables parser failure stands until that session |
| VMs and Seagate | REPORTED at November 30 closeout | All four VMs last confirmed Off. Gateway DVD restored to empty. Seagate disconnected. Current power state was not re-read on December 1 |
| Runner liveness | UNKNOWN | Not enumerated |
| Protected product WIP | UNKNOWN this session | DORY control has extensive untracked local files. Do not commit them. Donum and Family worktrees were not re-inventoried |
| Active Focus | VERIFIED | NO ACTIVE APPROVED FOCUS. The December campaign is manual and bounded. AUTO-READY remains NO |

## Historical November 26 banner

The November 26 closeout said Gates A and B.1–B.5 had passed and Gate C was next. Later Founder observations advanced Gate C through C.3.3 and the executable delivery, then recorded the nftables parser failure and the R2 host remediation. Use the December 1 report for the current gate. The November 26 statement is not current truth.

## Historical table from 2026-11-15

The rows below were the checkpoint table before the pilot. They are `HISTORICAL`. Do not treat sequence 630 or `STOP CLEAR` as current.

| Field | State | Value |
| --- | --- | --- |
| Active priority | HISTORICAL | Founder direction on 2026-11-15: finish emergency recovery, complete backup and recovery tests, return to Donum, then improve Atlas planning without interrupting product work. The approved roadmap version remains `NONE` |
| Current milestone | HISTORICAL | No approved product milestone. `docs/CURRENT-OPERATING-ROADMAP.md` keeps the approved version at `NONE` |
| Last completed continuity work | HISTORICAL | Local `atlas/planning` tip before that checkpoint was `5a42a1719bc34fcec078400dc7e44ef8ab8c4812`. The reconciliation report is commit `6bedcd5923279cebbc6b3298ccb303a5e54fbb0a` |
| Desktop Atlas `main` | HISTORICAL | `0a4a825f259a0c245a71aac6a96ab98df739a315`, clean at that read |
| DORY sequence | HISTORICAL | `v2/STATE.json` sequence 630, turn DORY, status COMPLETE, task `DORY-R8C-SEQ630-ATLAS-INGRESS-COMMISSIONING-V1` |
| Safety | HISTORICAL | That read showed `v2/STOP` as `CLEAR`. The December 1 read shows STOP asserted. The December 1 row wins |
| Backup compares | HISTORICAL | Seagate `0b6d5f6d` and B2 self-compare in the archived reconciliation. Not re-run for this checkpoint |
| Protected WIP | HISTORICAL | Control `main` `a67cea92` with a dirty worktree. Donum UX `4dcf67d` with dirty reports. Preservation branch `05744c4b` is not `main` |
| Live GitHub control and product tips | HISTORICAL | Not read for the 2026-11-15 checkpoint |
| Independent credential access and independent-machine restore | HISTORICAL | Not re-checked. The archived report left both NOT VERIFIED |
| Runner liveness | HISTORICAL | Not enumerated for that checkpoint |
| `8c63b6ee` | HISTORICAL | Named in the reconciliation as NOT VERIFIED. Do not promote it |

## Evidence references

- `reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md`
- `reports/session-handoffs/2026-11-30/ATLAS-DORY-C34-PARSER-REMEDIATION-CLOSEOUT.md`
- `reports/session-handoffs/2026-11-25/ATLAS-DORY-RECOVERY-CHECKPOINT-CLOSEOUT-V1.md`
- `reports/engineering-continuity/LATEST.md`
- `docs/decisions/FOUNDER-DECISION-REGISTER.md`

## Next action

Proposed, not authorized by this file: one Gateway-only R2 validation window. Verify the preserved first-run evidence directory before creating new logs. Run the reviewed launcher with sudo and no arguments. Preserve logs, shut down, and restore the empty DVD. Stop before containment application.
