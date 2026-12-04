---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# C.3.5 live application authorization package (SUPERSEDING)

**Supersedes:** overnight DRD-52 readiness package (same path; content replaced this prep window)  
**Task:** `DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1`  
**Status:** PREP COMPLETE / **AWAITING SEPARATE FOUNDER AUTH FOR INSTALL+LIVE APPLY**  
**When:** 2026-12-04 America/Los_Angeles  
**FOUNDER_MANUAL_COMMAND_COUNT=0** · **STOP** · **AUTO-READY NO**  
**This package does NOT authorize install or live apply by itself.**

## Atlas paste block

```text
ATLAS — C35 pinbump PREP complete; INSTALL+LIVE NOT AUTHORIZED
Pinbump v2.1-c35 candidate packaged + MOCKED_HOST qual PASS 12/12
C35-R4 UNCHANGED 98115cbc…/159744
Gateway NOT modified (still runner 2f07f2e2…); 4 Off; DVD empty; SCSI 0:3 clear
WIP ac676ce9… PRESERVED on atlas/planning
Preflight: 9/11 PASS; seagate_disconnected+extra_infrastructure FAIL (Seagate USB present)
SINGLE FOUNDER AUTH STRING TO PROCEED:
  FOUNDER AUTH: DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1 — INSTALL+LIVE APPLY
  Pins: core a326c3f9…; wrapper 1c372612…; allowlist bac20c9c…; runner.json 1e7d301b…;
  unit 7d1e86c9…; c35-job ceac7fde…; C35-ISO 98115cbc…; inert 391aa831… preserved
  Op: guest-linux-c35-containment-apply|r4-1 / c35_containment_r4_bounded
Docs: docs/dory-c35-runner-builtin-pinbump-then-live-apply-v1-prep-report-2026-12-04.md
```

*(Preferences: also use the chat copy-control for the paste block above.)*

## Exact fingerprints (install boundary)

| Artifact | SHA-256 | Bytes |
| --- | --- | --- |
| `bin/dory_job_runner_core.py` | `a326c3f99edd4f5c60f95f9fc5c487bfd5976095b27de700bac8fd9a37acab6a` | 11543 |
| `bin/dory-job-runner` | `1c3726121e91fc3da3ab514a015e520d25f3201ebd8bb3108d98cab2afa25eb9` | 2011 |
| `etc/ops-allowlist.json` | `bac20c9c9325f41fecf0fc9b188b76c1832a9b2ed9e6756d493ad19711b7d2d4` | 1946 |
| `etc/runner.json` | `1e7d301bc0e6edfa52eb1531bdd02a211351c6974041fee4e6bd439715761f8c` | 1392 |
| `systemd/dory-job-runner.service` | `7d1e86c9fe83dc51af622ae10ad6fc7675891b71c5d4b3efec644dc69a08658b` | 1017 |
| c35 integrity `job.sh` | `ceac7fde14dbd8376fc879e784f3f7699b203733b478023788c274e845f7f19c` | 285 |
| inert `job.sh` (preserved) | `391aa8313ad25218694d0237da69b17d481910dcf37bab8088106dc81322a938` | 222 |
| C35-R4 ISO (unmodified) | `98115cbcddbf45c96e65b1ec0c647507dad1926a231c79fa9de4ec7b6467c9a5` | 159744 |
| **Currently installed runner (Gateway)** | `2f07f2e24f7832fb79ff842c2c169eac9c84b065752b0e2f203ea6df4936c942` | — |
| **Currently installed allowlist** | `337aac152ed41569686b43b8fbc6a0e918174ec28d202ab4c921a870b5e33cfa` | — |

Machine manifest: `internal/c35-runner-readiness/PINBUMP-PACKAGE-MANIFEST.json`

## Approved operation IDs (candidate allowlist)

| operationId | actionClass | Notes |
| --- | --- | --- |
| `guest-linux-runner-live-inert\|1` | `inert_identity_echo` | DRD-49 preserved |
| `guest-linux-runner-live-inert\|2` | `inert_identity_echo` | DRD-49 preserved |
| `guest-linux-c35-containment-apply\|r4-1` | `c35_containment_r4_bounded` | NEW — mock-qualified only |

Builtin `c35_containment_r4_bounded`: verifies exact C35-R4 payload pins under job mount, then invokes **only** `/bin/bash <job>/linux-job/RUN.SH` with `DORY_C35_LIVE_APPLY=1` + `DORY_C35_OFF_OPTICAL=1`. Does **not** exec `job.sh` as a shell.

## Required authentication (live window)

1. Founder authenticates Gateway console once if needed (password only; MANUAL=0).  
2. Cursor mints HMAC authz voucher (`dory-linux-job-authz-v1`) bound to op + c35-job sha + vmId; short TTL.  
3. Host window secret never logged.

## Cursor-owned execution + rollback (after separate INSTALL+LIVE auth)

**Install (offline Ext2Fsd / Install-V3C pattern):** deliver pinbump package to `/opt/dory/linux-job-runner-v1` replacing runner+core+allowlist+runner.json+unit; verify pins; shred install media secret; detach install VHDX.

**Live apply:** Off-attach containment job VHDX (label `DORYLINUXJOB`, payload+job pins above) → Start-VM → runner path/once-equivalent single invoke → capture `linux-job-evidence.json` + containment logs → Stop-VM (no Force unless already Off policy) → detach job VHDX → DVD empty → preflight 11/11.

**Rollback:** restore allowlist to `337aac15…` and/or prior runner `2f07f2e2…` if Founder orders abort; never mutate C35-R4 ISO; 4 Off; DVD empty; STOP; AUTO-READY NO.

## Expected final machine state (after successful live window)

- Containment applied per RUN.SH/coordinator evidence  
- Gateway Off; Staging/Worker/Recovery-Test Off  
- DVD empty; SCSI 0:3 clear  
- Preflight 11/11 (requires Seagate disconnected)  
- C35-R4 ISO tip unchanged  
- STOP asserted; AUTO-READY NO  

## Remaining risks / blockers before INSTALL+LIVE

1. **Separate Founder auth message** required (string below).  
2. **Seagate USB connected** — preflight cannot be 11/11 until Founder disconnects Seagate Backup+ Hub.  
3. Unit tradeoffs vs DRD-49 inert hardening: `PrivateNetwork=false`, `MemoryDenyWriteExecute=false`, limited `CAP_NET_*` — Founder accepts by authorizing INSTALL+LIVE.  
4. Concurrent flock path mock-SKIP on Windows; live Ubuntu relies on bash wrapper flock.  
5. Live Ubuntu execution of RUN.SH not yet run (hard stop this turn).

## SINGLE Founder authorization string to proceed

```text
FOUNDER AUTH: DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1 — INSTALL+LIVE APPLY
```

Authorizing that string means Founder accepts the exact fingerprints in this package, the unit tradeoffs, Cursor-owned MANUAL=0 install+apply+rollback, and zero Founder shell commands (password/login only if prompted).
