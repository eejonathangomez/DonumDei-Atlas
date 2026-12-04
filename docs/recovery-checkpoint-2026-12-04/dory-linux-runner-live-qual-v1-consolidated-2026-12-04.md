---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# DRD-49 Install-V3C live qual — consolidated result

**Host:** PGOMEZGONZALEZ  
**Window:** FOUNDER_MANUAL_COMMAND_COUNT=0 / AUTHENTICATION_AND_AUTHORIZATION_ONLY  
**Completed:** 2026-12-04 00:24 America/Los_Angeles  
**Verdict:** PASS (commission + Phase2 + Phase3)

## Operating constraints (held)

- STOP=STOP, AUTO-READY=NO
- No Force Stop, no C35-R4 mutate, no Gate C.4, no Worker start, no merge
- No credential capture; Founder password/login only
- Cursor owned delivery/execution after auth

## Phase1 — commission (prior + this window)

- Delivery: offline Ext2Fsd inject + systemd oneshot (Install-V3C NTFS `DORYLININST` SCSI 0:3)
- Pins verified; host COMMISSIONING-DONE / INSTALL_PASS; install secret shredded
- Install media detached before Phase2

## Phase2 — job matrix

| Case | Evidence dir | result | reason |
| --- | --- | --- | --- |
| Authorized job1 | `live/evidence/job1-evidence` | PASS | EXEC_OK (`guest-linux-runner-live-inert\|1`) |
| Unauthorized | `live/evidence/job-unauth-evidence` | FAIL | OPERATION_NOT_IN_ALLOWLIST |
| Replay job1 | `live/evidence/job1-replay-evidence` | FAIL | DUPLICATE_OPERATION |
| Authorized job2 | `live/evidence/job2-evidence` | PASS | EXEC_OK (`guest-linux-runner-live-inert\|2`) |

Pinned artifacts observed in PASS evidence:

- channel `LINUX_PINNED_RUNNER_V2`
- jobSha256 `391aa8313ad25218694d0237da69b17d481910dcf37bab8088106dc81322a938`
- guestHostname `dory-pilot-gateway`
- vmId `9a6e591c-73ed-4e47-be52-763723eafae4`
- integrityOk/authorizationOk true; networkUsed false; wroteOutsideJobMount false

Harness note (evidence only): path/udev temporarily condition-disabled; `dory-once.service` single-invoked runner then poweroff; harness removed and path/udev restored before Phase3.

## Phase3 — restore

- All four VMs Off (Gateway, Staging, Worker, Recovery-Test)
- Gateway DVD empty; SCSI 0:3 clear (no Install/job VHDX)
- C34 host preflight **PASS 11/11**  
  JSON: `internal/linux-runner-live-qual/preflight-result-phase3-final-2026-12-03.json`  
  evaluated_at_pst: 2026-12-04T00:24:32-08:00

## Docs / prefs

- Install card AUTH-ONLY: `docs/dory-linux-runner-founder-install-card.md`
- Runbook: `docs/FOUNDER_MANUAL_COMMAND_COUNT-0.md`
- `preferences.md` already records MANUAL=0 / AUTH-ONLY

## Live tree

`C:\Users\eejon\AppData\Local\DORY_LinuxGuestExec_LiveQual_V1`
