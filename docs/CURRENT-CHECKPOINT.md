# Current checkpoint

## December 1, 2026 Pacific — Campaign 04 Qualification Readiness Consolidation (`cursor/dory-campaign-04-review-ffe1`)

Campaigns 01–04 consolidated continuity across provider restoration ([DORY-DECEMBER-ACCELERATION-CAMPAIGN-01](../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md)), Breadmaker gap closure ([DORY-CAMPAIGN-02-GAP-CLOSURE-REPORT](../reports/engineering-continuity/2026-12-01/DORY-CAMPAIGN-02-GAP-CLOSURE-REPORT.md)), Campaign 03 governance/privilege audit (`79b91b84`), and Campaign 04 qualification readiness ([DORY-DECEMBER-ACCELERATION-CAMPAIGN-04](../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-04.md)) on review branch `cursor/dory-campaign-04-review-ffe1`. This file is evidence. It cannot authorize READY, AUTO-READY, publication, or product execution. It also cannot authorize STOP release or a guest session.

**Next task, not authorized by this file:** Founder-operated Gate C.3.4 R2 guest validation following the 15-safeguard single-invocation procedure in `preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md` (with `v2/STOP = STOP`, worktree preflight script `C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1`, read-only `nosuid,nodev,noexec` optical mount of `DORYC34R2`, and `STAGE.PY` SHA-256 `809C9098AFCAF6A29A0A3F9B725D507F3444A4E251C95155DA5833FA5EE4EAC7` verified prior to `python3 -IB`). Do not modify R2. Stop before containment application.

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Manual / execution provider | VERIFIED 2026-12-01 | `CURSOR / AUTO` (Cursor preferred manual provider; Codex secondary; production DORY worker remains Cursor) |
| Approved roadmap version | VERIFIED | `NONE` |
| Planning targets | VERIFIED as targets only | December 5–7 automated loop if qualification permits; December 14 secondary; Donum development before December 31 |
| DORY control | VERIFIED `2026-12-01 09:31 PST` | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73` verified live via `git ls-remote` + `git fetch`. Sequence 636, turn DORY, status COMPLETE, qualification YELLOW. `v2/STOP` is `STOP` locally and on `origin/main`. READY, SYNC_STOP, and AUTO-READY absent. `publish_enabled` false |
| Manual results | VERIFIED `2026-12-01 09:31 PST` | `atlas/manual-results` `f97616781ac3cdd95cc63d1dac7c31d2288b4e52`. `LATEST.md` is still the November 24 PST / November 25 UTC recovery BLOCKED record. It is not current pilot evidence |
| Live automated host preflight | VERIFIED `2026-12-01T09:31:12-08:00 (PST)` | `C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1` returned `PASS` (exit `0`, 11/11 checks, `authority_grant: none`): 4 Gen-2 VMs `Off` with expected GUIDs, Gateway `SecureBoot=On (MicrosoftUEFICertificateAuthority)` & `Ubuntu` (`\EFI\ubuntu\shimx64.efi`) booting ahead of DVD `Scsi(0,1)`, `DORY-Pilot-Private` Private, no External/extra switches/NICs/VHDXs/VMs, empty Gateway DVD at `SCSI 0:1`, R2 ISO `71,680` bytes / `CC0260EE...` (`DORYC34R2`), live remote+local `v2/STOP=STOP`, Disk 0 NVMe only |
| Least-privilege & privilege limitation | VERIFIED `2026-12-01` | Parent `Cursor.exe` (`PID 22448`) currently runs at `High` IL (`S-1-16-12288`, `BUILTIN\Administrators`). **Hard rule:** do **NOT** grant `Hyper-V Administrators` membership merely for read-only checks. Target transition: Medium-IL non-elevated Cursor + constrained read-only JEA PowerShell endpoint (`Get-VM*`, `Get-Disk`, `Get-Volume`, `Get-NetAdapter`, `Get-FileHash`) + separately authorized mutation controller |
| Containment R2 qualification | MOCKED vs VERIFIED split | `preparation/DORY-C35-CONTAINMENT-R2/containment_r2.py` hardened across all 7 readiness areas (full-lifecycle locking, POSIX `0o700`/`0o600` & `uid==0` checks, `applying_firewall` post-kill reconciliation, enforced link-down verification, `15s` command timeouts, expected-policy ownership checks, fsynced evidence verification) with `14/14` adversarial tests passing against `VERIFIED` R2 payload files using `MOCKED` `FakeGatewayRunner`. Live Ubuntu execution inside `DORY-Pilot-Gateway` remains `UNVERIFIED` |
| Minimum Founder intervention (R2) | VERIFIED runbook (`PREPARED`) | `preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md`: 15/15 mandatory safeguards; 0 Windows clicks (if Cursor pre-stages ISO/VM/`vmconnect` under explicit window authorization) + 1 `vmconnect` login + 1 single compound guest validation command + `sudo poweroff`. PowerShell Direct does not support Linux guests; `Guest Service Interface`/`KVP`/SSH are absent |
| Publication governance & technical boundary | VERIFIED `2026-12-01` | Precedence: stricter/later `DENY_PUBLICATION` overrides earlier `ALLOW_CANDIDATE_PR` and system PR defaults unless explicitly re-authorized (`tests/test_publication_governance_precedence.py`). `core.hookspath` has NO `pre-push`/branch-guard hook and `credential.helper=manager` + Cursor OAuth remain active: `CURSOR / AUTO` is classified `INCOMPATIBLE` with strict local-only campaigns requiring hard technical no-publication enforcement |
| R2 artifacts | VERIFIED local hashes and size | ISO `cc0260ee04856ae73210559e4b971fa6a11f12d437914f7072b7951032da2b0d` (`71,680` bytes, label `DORYC34R2`); `PAYLOAD.ZIP` `21,068` bytes (`cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56`); `STAGE.PY` `5,864` bytes (`809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7`). Not installed-parser qualification |
| PR #1 & Campaign 03–04 reconciliation | VERIFIED `2026-12-01` | `cursor/dory-campaign-04-review-ffe1` is a clean linear fast-forward descendant of `79b91b84` (Campaign 03) -> `20eae71` -> `0af851f` ([PR #1](https://github.com/eejonathangomez/DonumDei-Atlas/pull/1)) -> `6332660` (`origin/atlas/planning`). Recommended merge: fast-forward/merge `cursor/dory-campaign-04-review-ffe1` cleanly into `atlas/planning` after Founder review (superseding/closing PR #1 without losing evidence) |
| Immediate gate | REPORTED by November 30 Founder observations; preflight `VERIFIED` | Gate C.3.4 R2 guest validation remains the next guest task. Original nftables parser failure stands until that session |
| Protected product WIP | VERIFIED `2026-12-01` | `C:\Users\eejon\DonumDei-Atlas` (`atlas/planning` at `ac676ce9`, dirty protected WIP) and `DORY_LOOP_CONTROL` untracked WIP preserved untouched |
| Runner liveness | UNKNOWN | Not enumerated |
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

- `reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-04.md`
- `reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md`
- `reports/engineering-continuity/2026-12-01/DORY-CAMPAIGN-02-GAP-CLOSURE-REPORT.md`
- `reports/session-handoffs/2026-11-30/ATLAS-DORY-C34-PARSER-REMEDIATION-CLOSEOUT.md`
- `reports/session-handoffs/2026-11-25/ATLAS-DORY-RECOVERY-CHECKPOINT-CLOSEOUT-V1.md`
- `reports/engineering-continuity/LATEST.md`
- `docs/decisions/FOUNDER-DECISION-REGISTER.md`

## Next action

Proposed, not authorized by this file: one Gateway-only R2 validation window following `preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md` (15 safeguards). Verify the preserved first-run evidence directory before creating new logs, verify `DORYC34R2` label and `STAGE.PY` SHA-256 on the `ro,nosuid,nodev,noexec` mount, run `python3 -IB` with zero arguments, sync and verify persistent evidence logs, confirm isolation before/after, unmount, shut down, restore empty DVD (`$null`), and run final host preflight. Stop before containment application.
