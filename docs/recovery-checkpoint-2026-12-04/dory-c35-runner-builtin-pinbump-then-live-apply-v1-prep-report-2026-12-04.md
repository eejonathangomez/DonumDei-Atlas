---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1 — Preparation report

**Verdict:** PREP COMPLETE at fingerprint authorization boundary  
**When:** 2026-12-04 America/Los_Angeles  
**Mode:** MANUAL / BOUNDED QUALIFICATION · **AUTO-READY:** NO · **STOP:** asserted · **MANUAL=0**  
**Hard stop held:** no Gateway runner install · no live C35 apply · C35-R4 unmodified

## Atlas paste block

```text
ATLAS — DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1 PREP COMPLETE
MANUAL=0; STOP; AUTO-READY NO; NO install; NO live apply
WS1: DRD-49 evidence reconciled; WIP ac676ce9…=HEAD atlas/planning; STOP PASS
WS2: pinbump v2.1-c35 candidate built host-side (c35_containment_r4_bounded)
WS3: MOCKED_HOST qual PASS 12/12 (inert regressions + adversarial); live Ubuntu NOT RUN
WS4: Founder decision package superseding auth doc published
Fingerprints:
  core a326c3f99edd4f5c60f95f9fc5c487bfd5976095b27de700bac8fd9a37acab6a
  wrapper 1c3726121e91fc3da3ab514a015e520d25f3201ebd8bb3108d98cab2afa25eb9
  allowlist bac20c9c9325f41fecf0fc9b188b76c1832a9b2ed9e6756d493ad19711b7d2d4
  runner.json 1e7d301bc0e6edfa52eb1531bdd02a211351c6974041fee4e6bd439715761f8c
  unit 7d1e86c9fe83dc51af622ae10ad6fc7675891b71c5d4b3efec644dc69a08658b
  c35-job ceac7fde14dbd8376fc879e784f3f7699b203733b478023788c274e845f7f19c
  inert 391aa8313ad25218694d0237da69b17d481910dcf37bab8088106dc81322a938
  C35-ISO 98115cbcddbf45c96e65b1ec0c647507dad1926a231c79fa9de4ec7b6467c9a5 / 159744
Baseline: 4 Off; DVD empty; SCSI 0:3 clear; Gateway still on runner 2f07f2e2…
BLOCKERS: (1) need Founder INSTALL+LIVE auth string; (2) Seagate USB connected → preflight 9/11 not 11/11
SINGLE AUTH TO PROCEED:
  FOUNDER AUTH: DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1 — INSTALL+LIVE APPLY
```

## WS1 — Evidence reconciliation

- Local live evidence matrix matches overnight continuity/consolidated docs (job1/job2 PASS; unauth+replay FAIL reasons).  
- Live Gateway pins unchanged: runner `2f07f2e2…`, allowlist `337aac15…`.  
- Protected WIP `ac676ce9501cd843f2e7eb3a0a944ca1fab1fafa` is HEAD of `atlas/planning`.  
- STOP asserted (preflight `dory_stop_state=PASS`).  
- Notes: `internal/c35-runner-readiness/ws1-evidence-reconcile-pinbump-prep-2026-12-04.md`

## WS2 — Bounded builtin (build/prepare only)

Host package root:

`C:\Users\eejon\AppData\Local\DORY_C35_RunnerReady_HostSide_V1\pinbump\guest-install-package-v2.1-c35\`

- Preserves inert ops + rejection behavior.  
- Adds builtin `c35_containment_r4_bounded` (payload pin checks → fixed RUN.SH invoke only).  
- C35-R4 ISO tip verified unchanged.  
- **Not installed** on Gateway.

## WS3 — Qualification (MOCKED_HOST)

| Result | Detail |
| --- | --- |
| Verdict | **PASS 12/12** |
| Label | `MOCKED_HOST` — **not** live Ubuntu |
| Cases | valid c35 mock; unauth; modified payload; bad MAC; replay; bad identity; concurrent SKIP(flock); expired+evidence; evidence OK; rollback procedure; inert\|1; inert\|2 |
| JSON | `internal/c35-runner-readiness/MOCK-QUALIFICATION-RESULT.json` |

Live Ubuntu / VM Start: **not run** (unauthorized).

## WS4 — Founder decision package

Superseding auth package:

`docs/dory-c35-linux-runner-live-application-authorization-package-2026-12-04.md`

Includes fingerprints, op IDs, auth requirements, Cursor execution/rollback, expected end state, risks.

## Baseline acceptance (this turn)

| Item | Status |
| --- | --- |
| 4 VMs Off | PASS |
| Gateway DVD empty | PASS |
| SCSI 0:3 clear | PASS |
| C35-R4 unchanged | PASS |
| STOP / AUTO-READY NO / MANUAL=0 | PASS |
| Fresh preflight 11/11 | **NOT MET** — Seagate Backup+ Hub USB Disk 1 present (`seagate_disconnected` + `extra_infrastructure` FAIL). Other 9 checks PASS. |
| Gateway install | NOT DONE |
| Live apply | NOT DONE |

Preflight JSON: `internal/c35-runner-readiness/preflight-result-pinbump-prep-2026-12-04.json`

## Remaining blockers

1. Founder must send the **INSTALL+LIVE APPLY** auth string (below) before any install/apply.  
2. Founder must disconnect Seagate USB to restore preflight 11/11.  
3. Live Ubuntu validation of containment builtin remains pending that auth.

## SINGLE Founder authorization string required to proceed

```text
FOUNDER AUTH: DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1 — INSTALL+LIVE APPLY
```
