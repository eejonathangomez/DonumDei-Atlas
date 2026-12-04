---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# DRD-49 / DORY guest Linux runner — live qual v1 (final)

**Verdict:** PASS  
**Completed:** 2026-12-04 00:24 America/Los_Angeles  
**Host:** PGOMEZGONZALEZ  
**Window:** FOUNDER_MANUAL_COMMAND_COUNT=0 / AUTHENTICATION_AND_AUTHORIZATION_ONLY

Dated detail twin: `docs/dory-linux-runner-live-qual-v1-consolidated-2026-12-04.md`

## Constraints held

STOP=STOP · AUTO-READY=NO · no Force Stop · no C35-R4 mutate · no Gate C.4 · no Worker start · no merge · no credential capture

## Results

| Phase | Outcome |
| --- | --- |
| Commission (Install-V3C) | INSTALL_PASS / COMMISSIONING-DONE; secret shredded; media detached |
| job1 authorized | PASS EXEC_OK (`guest-linux-runner-live-inert\|1`) |
| unauth | FAIL OPERATION_NOT_IN_ALLOWLIST |
| job1 replay | FAIL DUPLICATE_OPERATION |
| job2 authorized | PASS EXEC_OK (`guest-linux-runner-live-inert\|2`) |
| Phase3 restore | 4 VMs Off; DVD empty; SCSI 0:3 clear; C34 preflight **PASS 11/11** |

Preflight JSON: `internal/linux-runner-live-qual/preflight-result-phase3-final-2026-12-03.json` (evaluated 2026-12-04T00:24:32-08:00)

## Pins (from PASS evidence)

- channel: `LINUX_PINNED_RUNNER_V2`
- jobSha256: `391aa8313ad25218694d0237da69b17d481910dcf37bab8088106dc81322a938`
- guestHostname: `dory-pilot-gateway`
- vmId: `9a6e591c-73ed-4e47-be52-763723eafae4`

## Auth-only artifacts

- `docs/dory-linux-runner-founder-install-card.md` (COMPLETE)
- `docs/FOUNDER_MANUAL_COMMAND_COUNT-0.md`
- `preferences.md` (MANUAL=0)

Live evidence tree: `C:\Users\eejon\AppData\Local\DORY_LinuxGuestExec_LiveQual_V1\live\evidence`
