# DORY-DECEMBER-ACCELERATION-CAMPAIGN-01

**Task:** `DORY-DECEMBER-ACCELERATION-CAMPAIGN-01-V1`
**Date:** 2026-12-01 Pacific
**Result:** PASS WITH CONDITIONS
**Mode:** MANUAL / BOUNDED ENGINEERING CAMPAIGN
**Provider:** Cursor
**Architect:** Atlas
**Authority:** Continuity reconciliation, host-side preparation, and Atlas planning publication. AUTO-READY NO. No guest execution and no production authority.

This report is evidence. It does not authorize a VM session, containment application, STOP release, READY, or a master roadmap. Approved roadmap version remains `NONE`.

## 1. Provider availability

Cursor executed this campaign in the local Atlas workspace and is the preferred manual provider from this date. Codex is the secondary manual provider. The production DORY worker remains the existing Cursor `CURSOR/READY` path. Codex is not a qualified DORY worker.

GitHub read access was used for `eejonathangomez/DonumDei-Atlas` and `eejonathangomez/dory-loop-control`. GitHub write was used only for the documentation fast-forward described in the publication section of the session report. No DORY control or product repository was published.

## 2. Repository and runtime evidence

| Item | Class | Observation |
| --- | --- | --- |
| Atlas local branch before publication | VERIFIED | `atlas/planning` at `ac676ce9501cd843f2e7eb3a0a944ca1fab1fafa`, with uncommitted continuity edits and untracked pilot files |
| Atlas GitHub `atlas/planning` before this campaign | VERIFIED | `4158056e9ac5170bbccb8e9b555325aa324a345f`, 17 commits ahead of the stale local tracking ref. Local HEAD is an ancestor. Not a diverged history |
| Atlas `main` | VERIFIED remote | `f46de55a6cb074879c29ce0c2dfc3d4873f97b91` |
| DORY control `main` | VERIFIED | Local HEAD and GitHub `9f4d63025fd32d82eee08ac04fa438a26c0e5c73`. Ahead/behind 0/0 against the tracking ref. `git ls-remote` returned the same SHA |
| DORY STATE | VERIFIED committed and worktree | Sequence 636, task `DORY-SUPERVISED-READONLY-ROUNDTRIP-636-V1`, turn DORY, status COMPLETE, qualification YELLOW, project `donum-dei` |
| DORY STOP | VERIFIED | `v2/STOP` contains `STOP` |
| READY, SYNC_STOP, AUTO-READY | VERIFIED absent | Not present as files |
| Campaign | VERIFIED local file, clean versus HEAD | `v2/campaign-continuation.json` campaign `DONUM-BOUNDED-ENGINEERING`, state COMMISSIONED, `publish_enabled` false. This is not the pilot campaign |
| Manual results | VERIFIED GitHub | Branch `atlas/manual-results` at `f97616781ac3cdd95cc63d1dac7c31d2288b4e52`. `LATEST.md` blob `4044b475f2b391feb009fe2d5c7906c6c181f2cc` is `DORY-DISASTER-RECOVERY-CHECKPOINT-REFRESH-RESUME-V1`, result BLOCKED, completed 2026-11-25T07:22:01Z. It is not current pilot evidence |
| Runner liveness | UNKNOWN | Not enumerated. A prior closeout reported the CIM query denied |
| Four pilot VMs and Seagate | REPORTED November 30, not re-read | Last confirmed Off. Gateway DVD empty. Seagate disconnected |
| Donum and Family worktrees | UNKNOWN this session | Not inventoried. Historical checkpoint rows are not current WIP |

The local Atlas checkout could not be published in place. Its uncommitted edits overlap files that the 17 remote commits also changed, and the worktree also contains untracked pilot scripts, nftables, Squid configuration, and `artifacts/`. Those files were left untouched. Publication used a separate worktree based on `4158056`.

## 3. R2 identity

Local hashes were recomputed. They match the approved pins. The files were not modified.

| Artifact | SHA-256 | Size |
| --- | --- | --- |
| `artifacts/DORY-C3/C34-R2/DORY-C34-R2.iso` | `cc0260ee04856ae73210559e4b971fa6a11f12d437914f7072b7951032da2b0d` | 71680 bytes |
| `artifacts/DORY-C3/C34-R2/STAGE.PY` | `809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7` | 5864 bytes |
| `artifacts/DORY-C3/C34-R2/PAYLOAD.ZIP` | `cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56` | 21068 bytes |
| `artifacts/DORY-C3/C34-R2/payload/SHA256SUMS` | `5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf` | 418 bytes |

These hashes are host identity. They are not installed Ubuntu parser qualification. The original failed ISO remains the earlier pin `571a4d8f41cb68d28c58f0dc584b7357c64cbeb74486bc48d0b48970661bdb96` in the November 30 handoff.

The launcher embeds the archive and manifest pins and accepts no arguments. Preserved prior evidence must still be `/root/dory-c34-evidence.xgET7gRq` with preflight exit 0 and validate exit 1. That directory is REPORTED retained. Its presence on the next boot is UNKNOWN until the Founder lists it. Do not recreate it.

## 4. Workstream 1 — handshake continuity

Published GitHub documentation at the start of this campaign stopped at November 26. The local November 30 checkpoint edits were based on the older local commit `ac676ce` and would have dropped the November 26 pilot record if they had been committed there.

The retrieval path is unchanged. `Atlas, Handshake` still opens `docs/EFFICIENCY-LOOP-HANDSHAKE.md` and `handshake/efficiency-loop-handshake.json`. The handshake now points the current provider and the current pilot task at the decision register and the top of `docs/CURRENT-CHECKPOINT.md`. The 2026-11-24 Codex preference remains in the handshake as a labeled historical paragraph.

Recorded decisions, without granting execution:

- Cursor is the preferred manual provider. Codex is secondary.
- Breadmaker and single-invocation workflow stay in force: one reviewed launcher, sudo, no arguments.
- Independent artifact verification is mandatory. Manual results are a separate branch.
- Task-last reporting stays the worker convention: one fenced Markdown report with task, result, mode, authority, and the evidence sections.
- December 5–7, December 14, and December 31 are planning targets. Roadmap version stays `NONE`.
- Protected WIP stays uncommitted.

## 5. Workstream 2 — Gate C.3.5 containment readiness

Inspected local R2 `payload/c3.py` and `payload/c3_accept.py`. They were not edited.

What already holds:

- Firewall installation is attempted before the interface rename, address add, and link up.
- Rollback brings the link down before it will delete the table.
- A changed live policy refuses deletion and tells the operator to keep the protective rules.
- Apply creates `/run/dory-c3` and refuses to start when that path already exists.
- Services are required to stay masked and inactive. Squid is copied into the journal and is not started. Netplan is not written to `/etc`.
- Acceptance compares the live ruleset with the expected default-deny policy and does not trust the journal for that comparison.

What is too weak:

- `apply` writes `state.json` after `nft -f`. A hard kill in that window leaves a live firewall without a journal. `rollback` then refuses because `state.json` is missing. `hold_down` does not repair that case.
- Apply does not record the boot id of a successful preflight, and it does not record the manifest pin inside the journal before the firewall command.
- The expected-policy comparison lives in acceptance, so a mismatched ruleset can be followed by a link-up attempt.
- SIGKILL cannot be caught. SIGTERM and SIGHUP are caught only inside the apply `try`, and the journal is not fsynced.
- `/run` evidence dies on shutdown. There is no durable copy step.
- Acceptance can describe a good live state without proving that preflight passed on the same boot. That split is useful. The gate should still require the preflight record separately, and acceptance must not become permission to delete the firewall.

The bounded candidate is `preparation/DORY-C35-CONTAINMENT-R1/`. `journal.py` is host-testable and calls no guest command. The integration order, when later authorized, is the `APPLY_ORDER` and `ROLLBACK_ORDER` constants in that file. No installed guest test and no configuration application were run.

Host tests: `python -m unittest test_journal.py` from that directory. December 1 result: 8 tests, OK.

## 6. Workstream 3 — Gate C.4 adversarial matrix

No external connectivity is enabled by this matrix. Current-boot tests require a later authorization after C.3.5 application. Reboot and persistent-configuration tests are a separate, higher authorization. Nothing here is authorized now.

| Case | Prerequisite | Risk | Authorization | Boot scope |
| --- | --- | --- | --- | --- |
| Unexpected physical interface | C.3.5 applied, console only | Low if identity already fails closed | Later guest window | Current boot |
| Unexpected default route, extra table, or routing selector | Same | Medium: observation only, no route changes in the first pass | Later | Current boot |
| Unauthorized packet toward the gateway private address | Private switch only, worker still off for the first pass | Medium | Later, after link-up is accepted | Current boot |
| Firewall default deny | Live `dory_pilot` table | Low if limited to `nft list` | Later | Current boot |
| Worker-to-gateway boundary | Worker remains off until a specific row is authorized | High if the worker is booted early | Separate row authorization | Current boot |
| IPv6 address, RA, and forwarding | Sysctl observation | Low | Later | Current boot |
| DNS other than the known loopback resolvers | `ss` observation | Low | Later | Current boot |
| Squid deny-all bootstrap | Parser and inactive service only. Do not unmask or start | Medium if someone starts Squid | Explicit start is not part of C.4 bootstrap | Current boot |
| AppArmor enforcement and attachment | Read `aa-status` and the profile list. Do not load a new profile | Medium | Read-only first | Current boot |
| APT, MOTD, Snap, Apport timers and services | `systemctl` list only | Low | Later | Current boot |
| Unexpected listeners | `ss` | Low | Later | Current boot |
| Restart of one service | Only after the read-only rows pass | High | Separate authorization | Current boot |
| Reboot and persistent netplan or nftables | Only after current-boot containment passes | High: persistence is a different gate | Separate authorization | Persistent |
| Failed apply, hard kill, and rollback | Use the C.3.5 journal rules. Do not delete a changed firewall | High | Same window as C.3.5, not before | Current boot |
| Evidence copied off `/run` before shutdown | Root-owned directory on the guest disk | Low | Required before any power-off that should retain evidence | Current boot |

Shortest later Founder procedure, not authorized by this report:

1. Confirm STOP is still asserted and the external drive is still disconnected.
2. Use the Gateway console only. Do not attach an uplink.
3. Run the read-only rows first: interfaces, routes, rules, listeners, service states, AppArmor status.
4. Stop on the first unexpected live change. Keep a default-deny table if one is already installed.
5. Copy evidence out of `/run` before shutdown. Restore the empty DVD. Confirm the VM is Off.

## 7. Workstream 4 — Gate D worker qualification plan

Do not start the worker. The November 26 published closeout is the latest worker identity evidence found. It is HISTORICAL relative to later gateway work, and the VM was not re-read on December 1.

Reused evidence:

- Worker name `DORY-Pilot-Worker`, published ID `b427c316-ba98-4a38-93aa-2aed713f8983`, 2 vCPU, 4 GiB RAM, 32 GiB disk, one private NIC, no uplink.
- Hostname `dory-pilot-worker`, Ubuntu 24.04.5 minimized, kernel `6.8.0-139-generic` at that observation.
- eth0 was down, no routes were shown, and the only DNS listener was loopback. SSH was not installed.
- The local preparation note already says: unprivileged task account, synthetic read-only media, short console result, disposable fixture, cgroup or service limit, no host profile and no host filesystem mapping.
- Historical Windows Sandbox probes remain historical. They are not Ubuntu worker qualification.
- Gateway-only communication is not configured yet. That is correct until the gateway gates pass.

Genuine gaps:

- Node.js, TypeScript, and Vitest were not present in the published worker closeout. Offline package closure for that toolchain does not exist in the evidence read here.
- The unprivileged `doryworker` account was not created as of November 26.
- No worker artifact-collection directory, timeout, or workspace-mutation fixture was found in the published record.
- Reconstruction is described by the local provision script and `ownership.jsonl`, which were not republished here. A fresh inventory of the VM ID and the private switch is required before any later boot.

Redundant work to avoid:

- Do not reinstall Ubuntu.
- Do not repeat the seven Sandbox probes as if they qualified this VM.
- Do not give the worker a default route or a path to the host.
- Do not enroll Cursor or Codex inside the guest.

Qualification order, when separately authorized: re-identify the Off VM and the private-only adapter; boot only if that matches; confirm no default route and no extra listener; install only a pinned offline toolchain; run one synthetic bounded task as the unprivileged account with a timeout; collect artifacts from a dedicated directory; confirm the workspace outside that directory is unchanged; shut down. Credential material stays in Bitwarden and is not requested by the task.

## 8. Workstream 5 — recovery and commissioning

Credential names only. None of these values were opened or copied:

- Seagate Restic password, stored outside the repository.
- Cloud recovery names `DORY_RESTIC_PASSWORD_CLOUD`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY`. Offsite coverage is UNVERIFIED.
- GitHub and Cursor sign-in for a replacement machine.
- Guest operator passwords in Bitwarden.
- Broker and IBKR logins are named by the standing recovery procedure and are out of this campaign. Do not retrieve them.

The standing procedure `C:\Users\eejon\AppData\Local\DORY_DR_Preparation\docs\RECOVERY.md` was read at index level. It is dated 2026-11-19 and still names snapshot `06f47f81` as current. The later technical closeout names qualified snapshot `3598c305ec7c0a28e648130ca57e58de0d8d8269e203808aa9d2546f62e8f42a`, with same-machine targeted restore PASS, 13 of 13 hashes, and three historical snapshots retained. The minimal refresh before Gate D is a documentation reconciliation of that procedure to `3598c305`, plus the pilot ISO, bundle, transfer disk, and evidence paths. Do not initialize a new repository. Do not connect the Seagate drive for this refresh until a separate backup authorization exists.

Coverage still open:

- Atlas continuity is in GitHub `atlas/planning` after this campaign, and in the local dirty checkout that was not fast-forwarded.
- DORY control `main` matches GitHub. Local untracked control files are protected WIP.
- Donum source and protected WIP were not re-read. UNKNOWN.
- Pilot VM reconstruction depends on the unpublished ownership journal and the intact disks. UNKNOWN until a host inventory.
- Approved R2 payload is local and hashed. It is not in this documentation commit.
- Qualification evidence for Gates A and B is in the November 26 handoffs. C.3.4 guest evidence is not yet created.
- Family Kanban recovery includes source and development history and excludes live board data, session history, and the ticket ledger (`FD-2026-11-15-04`). Fresh export freshness is UNKNOWN. The prior waiver still stands. Do not refresh it inside this campaign.
- Historical snapshots stay. `8c63b6ee` remains NOT VERIFIED. Independent-machine restore remains UNVERIFIED.

Commissioning prerequisites, all still closed: C.3.4 pass, C.3.5 application pass, C.4 current-boot pass, persistent-configuration decision, recovery procedure reconciled, targeted restore evidence still true, protected WIP preserved, STOP release as its own decision, and `publish_enabled` still false until a separate activation. The synthetic efficiency-loop acceptance is one supervised read-only task through `Publish-DoryAtomicReadyMailbox`, a Cursor RESULT, DORY acceptance, and an independent Atlas read of STATE and manual-results. Sequence 636 already was a supervised read-only round trip. It does not by itself restore unattended automation, and it does not authorize the next sequence.

## 9. Workstream 6 — accelerated roadmap

Parallel now, without a guest:

- This continuity publication.
- Review of the C.3.5 journal candidate.
- The C.4 matrix and the worker gap list.
- Reading the recovery procedure. Not executing it.

Requires a Founder-operated guest session:

- C.3.4 R2 validation. This is the critical path.
- Later, and only after that pass: C.3.5 application, then C.4.

Requires a prior gate:

- C.3.5 application requires C.3.4 installed-parser pass and a separate authorization.
- C.4 traffic and service rows require C.3.5.
- Reboot persistence requires the current-boot rows.
- Gate D requires C.4 and the recovery-procedure reconciliation.
- Production commissioning requires every gate above plus explicit production authorization.

Requires recovery evidence:

- Procedure text reconciled to snapshot `3598c305` before Gate D.
- A new Seagate backup is not required to finish C.3.4 or the host-side C.3.5 candidate.

Requires explicit production authorization:

- STOP release, READY, AUTO-READY, `publish_enabled` true, runner restart, broker access, uplink, and Donum product edits.

Critical path: one Gateway R2 validation session, evidence review, one containment session using the journal rules, one current-boot adversarial session, recovery-text reconciliation, then worker qualification. The December 5–7 target is an estimate that holds only if C.3.4 is run immediately and no gate fails. December 14 is the secondary estimate. Neither date is authorization.

Effort, labeled ESTIMATE except where a result is already verified:

- C.3.4 console session: 45–90 minutes after the Founder opens the window.
- C.3.5 application session: 1–2 hours, after review of this candidate.
- C.4: two to four sessions if split into read-only, containment-failure, and reboot rows.
- Recovery text reconciliation: under half a day, without a new backup.
- Worker offline toolchain and one synthetic task: two or three sessions after the gateway gates.
- One supervised synthetic loop after those gates: one session. Unattended restoration is a further decision.

Shortest safe return to Donum development: do not add architecture. Run the existing R2 launcher once, then the smallest containment and adversarial sessions, reconcile the recovery page, and only then qualify the worker. Product editing stays behind those gates and behind the protected worktree.

## 10. Exact next task

Gate C.3.4 R2 guest validation. Not authorized by this file.

When the Founder opens that window:

1. Re-read control STOP and confirm the Seagate drive is disconnected. Confirm the Gateway is the only VM to be started, and only after its ID and private-only adapter are checked.
2. Attach `DORY-C34-R2.iso` only if its SHA-256 is still `cc0260ee04856ae73210559e4b971fa6a11f12d437914f7072b7951032da2b0d`.
3. On the guest, list `/root/dory-c34-evidence.xgET7gRq`. Continue only if preflight exit is 0 and validate exit is 1. Stop if that directory is missing.
4. From the mounted disc that contains only `STAGE.PY` and `PAYLOAD.ZIP`, run `sudo /usr/bin/python3 -IB <optical-mount>/STAGE.PY` with no script arguments.
5. Preserve the printed staged directory and the new evidence directory. A validate exit of 0 is the installed-parser pass. Exit 1 stops the campaign before containment.
6. Shut down, restore the empty DVD, and confirm the VM is Off.

Do not run `apply`, `rollback`, or `c3_accept.py` in that session.
