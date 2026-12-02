# Current checkpoint

## December 2, 2026 Pacific — December Final Qualification Readiness (`cursor/dory-c34-companion-integration-correction-ffe1` + C3)

Campaign tip: [DORY-DECEMBER-FINAL-QUALIFICATION-READINESS](../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-FINAL-QUALIFICATION-READINESS.md). Ancestral: companion C2 `ebe02fb6`, final guard, Campaigns 01–04. This file is evidence. It cannot authorize READY, AUTO-READY, live companion deploy, STOP release, or product execution.

**Infrastructure:** Gateway orderly Off; DVD empty SCSI 0:1; host preflight **PASS 11/11** at `2026-12-02T00:50:05-08:00`; local+published STOP. Prior live-window guest validation remains **UNKNOWN**.

**Companion C3:** `preparation/DORY-C34-COMPANION-ISO-R3/DORY-C34-C3-COMPANION.iso` label `DORYC34C3` sha256 `13759b77017760cabaa2a215814f34c22f68464e9a18d655b782d2955005e5be` (100352). MOCKED behavioral tests **23/23**. C1/C2/R2 preserved. Runbook docs-only in project store.

**Next task, not authorized by this file:** `DORY-C34-C3-LIVE-VALIDATION-WINDOW-V1` per C3 next-window runbook. No further prep campaign at the qualification-ready boundary.

## Historical — December 1 Gate C.3.4 Execution Final Guard

Campaigns 01–04 + final execution readiness remain ancestral. Final-guard tip closed cleanup/`assert_isolated` RC-propagation ([DORY-C34-EXECUTION-FINAL-GUARD](../reports/engineering-continuity/2026-12-01/DORY-C34-EXECUTION-FINAL-GUARD.md)).

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Manual / execution provider | VERIFIED 2026-12-01 | `CURSOR / AUTO` (Cursor preferred manual provider; Codex secondary; production DORY worker remains Cursor) |
| Approved roadmap version | VERIFIED | `NONE` |
| Planning targets | VERIFIED as targets only | December 5–7 automated loop if qualification permits; December 14 secondary; Donum development before December 31 |
| DORY control | VERIFIED `2026-12-01 20:10 PST` | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73` verified live via `git ls-remote` + `git fetch`. Sequence 636, turn DORY, status COMPLETE, qualification YELLOW. `v2/STOP` is `STOP` locally and on `origin/main`. READY, SYNC_STOP, and AUTO-READY absent |
| Manual results | VERIFIED path refresh `2026-12-01 20:10 PST` | Control tree `atlas/manual-results` currently holds only `Publish-ManualResult.ps1` (no `LATEST.md` at this refresh). Prior recovery BLOCKED tip `f9761678` is not current pilot evidence |
| Live automated host preflight | VERIFIED `2026-12-01T20:10:42-08:00 (PST)` | Isolated worktree `Invoke-DoryC34HostPreflight.ps1` returned `PASS` (exit `0`, 11/11 checks, `authority_grant: none`) |
| Least-privilege & privilege limitation | VERIFIED `2026-12-01 20:10 PST` | Cursor still `High` IL (`BUILTIN\Administrators`). **Hard rule:** do **NOT** grant `Hyper-V Administrators` merely for read-only checks. Prefer constrained read-only JEA PowerShell endpoint + separately authorized mutation controller |
| R2 execution-window readiness | VERIFIED final-guard correction | Explicit RC propagation for isolation/cleanup; admin DOWN + no IPs; umount attempted even if isolation fails; cleanup FAIL → nonzero; validation RC preserved only on cleanup PASS; behavioral fixtures `9/9`. Approved R2 ISO unchanged |
| Containment R2 qualification | MOCKED vs VERIFIED split | Campaign 04 `14/14` adversarial containment tests remain the acceptance baseline (`MOCKED` runner). Live Ubuntu guest containment remains `UNVERIFIED` |
| Immediate gate | REPORTED; host preflight `VERIFIED` | Gate C.3.4 R2 guest validation remains the next guest task. Original nftables parser failure stands until that session |
| Protected product WIP | VERIFIED `2026-12-01` | `C:\Users\eejon\DonumDei-Atlas` (`ac676ce9`) and `DORY_LOOP_CONTROL` untracked WIP preserved untouched |
| Runner liveness | UNKNOWN | Not enumerated |
| Active Focus | VERIFIED | NO ACTIVE APPROVED FOCUS. AUTO-READY remains NO |

## Historical Final Execution Readiness banner

Final readiness (`d31d40b`, `cursor/dory-c34-final-readiness-ffe1`) closed display-only isolation / evidence-binding defects. That tip remains ancestral to this final-guard RC-propagation correction.

## Historical Campaign 04 consolidation banner

Campaign 04 (`a244f7db`, `cursor/dory-campaign-04-review-ffe1`) consolidated Campaigns 01–04 qualification readiness. Use this December 1 evening final-guard checkpoint for current Gate C.3.4 execution prep.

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

- `reports/engineering-continuity/2026-12-01/DORY-C34-EXECUTION-FINAL-GUARD.md`
- `reports/engineering-continuity/2026-12-01/DORY-C34-FINAL-EXECUTION-READINESS.md`
- `reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-04.md`
- `reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md`
- `reports/engineering-continuity/2026-12-01/DORY-CAMPAIGN-02-GAP-CLOSURE-REPORT.md`
- `reports/session-handoffs/2026-11-30/ATLAS-DORY-C34-PARSER-REMEDIATION-CLOSEOUT.md`
- `reports/engineering-continuity/LATEST.md`
- `docs/decisions/FOUNDER-DECISION-REGISTER.md`

## Next action

Proposed, not authorized by this file: one Gateway-only R2 validation window following the corrected `preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md` (explicit-RC cleanup). Cursor may execute host preflight, ISO attach, Gateway start, `vmconnect`, DVD restore, and final preflight only after explicit Founder authorization. Founder performs guest login + one fail-closed compound command + `sudo poweroff`. Stop before containment application. Do not write evidence into DORY control.
