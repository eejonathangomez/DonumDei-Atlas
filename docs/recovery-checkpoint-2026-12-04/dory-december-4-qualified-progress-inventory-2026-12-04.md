---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# Inventory — qualified engineering progress through 2026-12-04 PT

**Purpose:** Protect inventory for recovery checkpoint **before** any C35 INSTALL+LIVE.  
**Mode:** MANUAL=0 · STOP · AUTO-READY NO · pinbump pins frozen · no merge

## Tracker map (Project)

| ID | Title | Status class | Protect |
| --- | --- | --- | --- |
| DRD-49 | Linux runner live qualification | PASS / for-review | Evidence under `DORY_LinuxGuestExec_LiveQual_V1`; store live-qual docs |
| DRD-50 | December overnight acceleration 01 | Campaign closed / for-review | Morning report + overnight standard |
| DRD-51 | DRD-49 continuity closure | Continuity candidate / for-review | Continuity candidate doc |
| DRD-52 | C35 automated runner readiness | Superseded by pinbump package / for-review | Auth package path |
| DRD-55/56 | C35 pinbump prep / host qualify | PREP COMPLETE / for-review | v2.1-c35 package + MOCK 12/12 |
| DRD-57/58 | Downstream + recovery checkpoint | in progress | This inventory + Seagate backup window |
| C34-C4 | Companion / C.3.4 closure | Historical PASS docs | Store C34 reports; tip branches preserved |
| C35-R2/R4 | Containment candidates | R4 tip frozen `98115cbc…` | ISO + payload; **do not mutate** |

## Store docs (canonical copies)

Root: `/cursor/stores/bc-321056f1-340e-486f-b447-3466a803d018/docs/`

**Pinbump (do not alter fingerprints):**

- `dory-c35-runner-builtin-pinbump-then-live-apply-v1-prep-report-2026-12-04.md`
- `dory-c35-linux-runner-live-application-authorization-package-2026-12-04.md`
- `dory-c35-pinbump-ws5-downstream-prep-2026-12-04.md`

**Overnight / continuity:**

- `dory-december-overnight-campaign-01-morning-report-2026-12-04.md`
- `dory-december-overnight-campaign-01-morning-report-host-ws1-ws2-2026-12-04.md`
- `dory-overnight-execution-standard-v1.md`
- `dory-december-overnight-ws3-downstream-prep-2026-12-04.md`
- `dory-guest-exec-linux-runner-continuity-candidate-2026-12-04.md`
- `dory-guest-exec-linux-runner-live-qual-v1.md`
- `dory-linux-runner-live-qual-v1-consolidated-2026-12-04.md`
- `FOUNDER_MANUAL_COMMAND_COUNT-0.md`

**C34 / C35 historical:** `dory-c34-*`, `dory-c35-*` reports already under `docs/`.

## Host local trees (local-only; backup-critical)

| Path | Role |
| --- | --- |
| `C:\Users\eejon\AppData\Local\DORY_LinuxGuestExec_LiveQual_V1\` | DRD-49 live evidence, Install-V3C, job VHDXs |
| `C:\Users\eejon\AppData\Local\DORY_C35_RunnerReady_HostSide_V1\` | Pinbump v2.1-c35 package + MOCK results (**pins frozen**) |
| `C:\Users\eejon\AppData\Local\DORY_DR_Preparation\` | Qualified Restic scripts, RECOVERY.md, manifests |
| `C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\` | C34/C35 ISO delivery trees |
| `C:\DORY-Pilot-Isolation-V1\`, `C:\DORY-Pilot-Package-Staging-V1\` | Pilot VHDXs / transfer |
| Agent store files | Project store (this inventory) |

## Git protection

| Item | Value |
| --- | --- |
| Protected WIP | `ac676ce9501cd843f2e7eb3a0a944ca1fab1fafa` |
| Working tip at inventory | same (HEAD of `atlas/planning`) |
| Merge | **forbidden** this window |
| Candidate branch pattern | `cursor/dory-recovery-checkpoint-before-c35-b86d` |

## Restic / Seagate (qualified infra — reuse)

| Item | Value |
| --- | --- |
| Serial | `NA8T1PYC` |
| Label | `Seagate Backup Plus Drive` |
| Letter (observed) | `E:` |
| Repo | `E:\DORY_Disaster_Recovery\restic-repo-seagate` |
| Scripts | `DORY_DR_Preparation\scripts\Backup-Seagate.ps1`, `Invoke-DoryCheckpoint.ps1` |
| Prior snapshots (preserve all) | `0b6d5f6d…`, `06f47f81…`, `3598c305…` (per overnight DR notes) |
| Auth | `DORY_RESTIC_PASSWORD_SEAGATE` process env only — **not set at inventory time** |
| Prune/forget | **forbidden** |

## Pinbump fingerprints (frozen — do not rewrite package)

See auth package / `PINBUMP-PACKAGE-MANIFEST.json`: core `a326c3f9…`, wrapper `1c372612…`, allowlist `bac20c9c…`, runner.json `1e7d301b…`, unit `7d1e86c9…`, c35-job `ceac7fde…`, C35-ISO `98115cbc…` / 159744.

## Gaps until backup runs

Manifest `backup-manifest.json` (2026-11-11) does **not** yet list Dec 2026 AppData live-qual / pinbump / pilot VHDX / continuity preparation paths. Checkpoint window will add a **delta manifest** for those paths without removing prior includes.
