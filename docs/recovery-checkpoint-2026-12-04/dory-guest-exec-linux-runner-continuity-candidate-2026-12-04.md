---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# DRD-49 / DRD-51 — Linux runner continuity candidate

**Verdict:** PASS (bounded continuity candidate)  
**When:** 2026-12-04 00:31 America/Los_Angeles  
**Host:** PGOMEZGONZALEZ  
**Window:** FOUNDER_MANUAL_COMMAND_COUNT=0 / AUTHENTICATION_AND_AUTHORIZATION_ONLY  
**AUTO-READY:** NO · **STOP:** asserted  

This is a **candidate** continuity record for Atlas review — not a canonical merge and not a STOP release.

## Atlas paste block

```text
ATLAS — DRD-49/51 Linux runner continuity candidate PASS
FOUNDER_MANUAL_COMMAND_COUNT=0; STOP; AUTO-READY NO
Phase2 matrix held: job1 PASS EXEC_OK; unauth FAIL OPERATION_NOT_IN_ALLOWLIST;
  replay FAIL DUPLICATE_OPERATION; job2 PASS EXEC_OK
Pins guest-verified: runner 2f07f2e2…; allowlist 337aac15…; inert job 391aa831…
Harness cleaned (no once-hook); path/udev restored; Install-V3C detached; media secret shredded
Host baseline: 4 Off; DVD empty; SCSI 0:3 clear; C34 preflight PASS 11/11 @ 2026-12-04T00:31:26-08:00
C35-R4 tip preserved 98115cbc…/159744 (not applied)
Canonical: docs/dory-guest-exec-linux-runner-live-qual-v1.md
Reconcile JSON: internal/linux-runner-live-qual/ws1-reconcile-2026-12-04.json
Next live: Founder-authorized C.3.5 containment apply ONLY after WS2 authz package approval (no apply overnight)
```

## Evidence matrix (reconciled — no re-run)

| Case | Dir | result | reason |
| --- | --- | --- | --- |
| job1 | `…/live/evidence/job1-evidence` | PASS | EXEC_OK · `guest-linux-runner-live-inert\|1` · 2026-12-04T00:22:57Z |
| unauth | `…/live/evidence/job-unauth-evidence` | FAIL | OPERATION_NOT_IN_ALLOWLIST |
| replay | `…/live/evidence/job1-replay-evidence` | FAIL | DUPLICATE_OPERATION |
| job2 | `…/live/evidence/job2-evidence` | PASS | EXEC_OK · `guest-linux-runner-live-inert\|2` · 2026-12-04T00:24:10Z |

Live root: `C:\Users\eejon\AppData\Local\DORY_LinuxGuestExec_LiveQual_V1`

## Runner identity (offline guest read-back)

| Artifact | SHA-256 |
| --- | --- |
| `/opt/dory/linux-job-runner-v1/bin/dory-job-runner` | `2f07f2e24f7832fb79ff842c2c169eac9c84b065752b0e2f203ea6df4936c942` |
| `etc/ops-allowlist.json` | `337aac152ed41569686b43b8fbc6a0e918174ec28d202ab4c921a870b5e33cfa` |
| Inert job (evidence) | `391aa8313ad25218694d0237da69b17d481910dcf37bab8088106dc81322a938` |
| Channel | `LINUX_PINNED_RUNNER_V2` |
| Gateway VM Id | `9a6e591c-73ed-4e47-be52-763723eafae4` |

Matches V3C commissioning manifest + host closeout (`COMMISSIONING-DONE=INSTALL_PASS`).

## Rollback / closeout / secrets / harness

| Check | Status | Notes |
| --- | --- | --- |
| Install-V3C detached | PASS | SCSI 0:3 clear |
| Media `window-secret` shredded | PASS | closeout `secret_shredded_on_media=yes` @ 2026-12-03T23:17:01-08:00 |
| Phase2 once-harness removed | PASS | no `dory-once.*`; path wants + udev rule restored |
| Boot double-start hook | PASS | absent |
| Host voucher secret file | PRESENT | `…\DORY_LinuxGuestExec_LiveQual_V1\secrets\window-secret` (64 B) — host MAC material for authz vouchers; **not** install-media secret; value not logged |
| C35-R4 ISO | PRESERVED | `…\DORY-C35-CONTAINMENT-DELIVERY-R4\DORY-C35-R4-CONTAINMENT-DELIVERY.iso` · `98115cbc…` · 159744 · **not applied** |

## Baseline refresh (WS1)

- 4 VMs Off (Gateway / Staging / Worker / Recovery-Test)
- Gateway DVD empty
- C34 preflight **PASS 11/11** @ `2026-12-04T00:31:26.7306305-08:00`  
  → `internal/linux-runner-live-qual/preflight-result-ws1-continuity-2026-12-04.json`

## Store cross-links

- Canonical live qual: `docs/dory-guest-exec-linux-runner-live-qual-v1.md`
- Consolidated: `docs/dory-linux-runner-live-qual-v1-consolidated-2026-12-04.md`
- AUTH-ONLY card: `docs/dory-linux-runner-founder-install-card.md`
- MANUAL=0 runbook: `docs/FOUNDER_MANUAL_COMMAND_COUNT-0.md`
- Reconcile machine evidence: `internal/linux-runner-live-qual/ws1-reconcile-2026-12-04.json`

## Continuity claim (bounded)

Qualified: pinned Linux guest job runner path for **inert allowlisted ops** with HMAC authz, duplicate refusal, allowlist refusal, job-VHDX evidence, and Off/DVD/preflight restore — under MANUAL=0 after Founder auth.

**Not claimed:** C.3.5 containment apply · Gate C.4 · Worker start · networking changes · broker · canonical merge · STOP release.
