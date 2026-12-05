# Mechanism reuse and recovery points (2026-12-05)

Routine checkpoint execution. Disaster recovery infrastructure was **recovered and reused**, not rewritten.

## Existing mechanisms recovered and reused

| Mechanism | Location | Reuse mode |
| --- | --- | --- |
| Seagate incremental Restic checkpoint | `C:\Users\eejon\AppData\Local\DORY_DR_Preparation\scripts\Invoke-DoryCheckpoint.ps1` + `Backup-Seagate.ps1` | Unchanged; invoked by Dec 5 secure orchestrator |
| Secure credential dialog → process-only inject → clear | `C:\Users\eejon\AppData\Local\Temp\Invoke-DoryRecoveryCheckpointSecure.ps1` (Dec 4 qualified) | Path/manifest targets updated only; password never logged/committed |
| Credential helpers | `DoryRecovery.Common.ps1` (`Set-DoryResticPasswordFrom`, `Clear-DoryResticSecrets`) | Unchanged |
| Base backup inventory | `manifest\backup-manifest.json` | Unchanged parent |
| Dec 4 delta inventory | `manifest\backup-manifest-delta-2026-12-04-c35-checkpoint.json` | Retained; combined into Dec 5 run |
| Dec 5 delta (additive only) | `manifest\backup-manifest-delta-2026-12-05-c35-qualified.json` | Extends coverage for R6.1.4 candidate + C.3.5 evidence only |
| Repository integrity | `Invoke-DoryCheckpoint.ps1` → restic check | Same production confirm flags |
| Targeted restore + SHA-256 | Dec 4 orchestrator restore loop + `compare_restic_restore.py` available | Same non-destructive pattern; R6.1.4 baseline added to verify set |
| Blackblaze B2 offsite procedure | `Backup-Cloud.ps1`, `Initialize-CloudRepository.ps1`, `Restore-Isolated.ps1`, `RECOVERY.md` | **Reconciled only** — no new cloud ops in this auth |
| Independent recovery qualification evidence | DR prep `reports\b2-*`, Nov 25 Seagate closeout, Dec 4 checkpoint store | Historical; preserved |

## Latest local recovery points

| Point | ID / path | Status |
| --- | --- | --- |
| Seagate restic (latest verified before this run) | `613fc63b713063e7494a9981f577e25cb82e831f3b0a1c9ce53d5a1d4b0ab34c` | PASS 2026-12-04; must be preserved (no prune/forget) |
| Prior historical Seagate (Nov recovery lineage) | `0b6d5f6d…` / Nov 25 `3598c305…` (handoff record) | Historical PASS records retained |
| Dec 4 git candidate | `7f0d95b49a94f8ac5063423533878bc59a3854af` on `cursor/dory-recovery-checkpoint-before-c35-b86d` | Published; base of this branch |
| Protected WIP | `ac676ce9501cd843f2e7eb3a0a944ca1fab1fafa` on `atlas/planning` | Preserved; not rewritten |

## Latest offsite (B2) recovery point — reconciled, not re-run

| Field | Value |
| --- | --- |
| Repository | `s3:s3.us-east-005.backblazeb2.com/dory-recovery-b2-2026-a7k9` |
| Repository ID | `2809c2d29a734edfab80550d0c4c3a17648e658f8a797fc01164d493a609fe36` |
| Latest verified snapshot | `d0e370b4979d1414126ab7f9a7cc3079a8857a0a60a1a71b72fb43f47937503b` |
| Backup status | `backup-verified` (2026-11-12) |
| Restore / compare | `restore-verified`; snapshot-compare PASS 108308/108308 |
| This campaign | **No new B2 backup, verify, or restore** (outside current authorization) |

## Genuine coverage gaps (not closed by this checkpoint)

1. **B2 offsite has not been refreshed since 2026-11-12** — C.3.5 / R6.1.4 / Dec 4–5 Atlas candidate content is Seagate-path only until a separate Founder-authorized cloud checkpoint.
2. **Independent-machine restore** remains historically qualified; not re-drilled here.
3. **Seagate must be reconnected** for the incremental that captures post-`613fc63b` deltas (R6.1.4 ISO/candidate + C.3.5 evidence). Drive is disconnected while host preflight 11/11 holds.

## Delta since `613fc63b…` (approved change classes)

- Gate C.3.5 R6–R6.1.4 campaign evidence under Project agent store `internal/c35-r6*` / `c35-r61*` / `c35-r614*`
- R6.1.4 qualified candidate under `Temp\dory-r614\phase2-candidate\` (ISO + fingerprints + guest pins)
- Atlas docs on this candidate branch (this bundle)
- Host-side C35 runner / Linux guest-exec trees already in Dec 4 delta (incremental if changed)
