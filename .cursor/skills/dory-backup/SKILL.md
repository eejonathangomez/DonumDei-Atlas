---
name: dory-backup
description: >-
  Execute Donum Dei disaster-recovery checkpoints using the qualified
  DORY_DR_Preparation Restic workflow (Seagate local + Backblaze B2 offsite).
  Use when the Founder says dory-backup, recovery checkpoint, Seagate backup,
  B2 offsite backup, or restic checkpoint — never to invent new backup frameworks.
---

# DORY Backup

## Invariants

- Reuse `C:\Users\eejon\AppData\Local\DORY_DR_Preparation` scripts. Do **not** rewrite backup infrastructure.
- `FOUNDER_MANUAL_COMMAND_COUNT=0` unless a newer auth says otherwise.
- Never paste, log, commit, or chat secret values. Secure dialog / process env only; clear after use.
- No `prune` / `forget` unless Founder explicitly authorizes destruction.
- No canonical merge, production control writes, STOP release, or AUTO-READY from a backup task.
- Preserve historical snapshots (Seagate and B2).

## Qualified mechanisms

| Path | Script / artifact |
| --- | --- |
| Common helpers / credential clear | `scripts\DoryRecovery.Common.ps1` |
| Seagate backup | `Backup-Seagate.ps1` / `Invoke-DoryCheckpoint.ps1` |
| B2 offsite | `Backup-Cloud.ps1` / `Invoke-DoryCheckpoint.ps1` with cloud repo |
| Manifest | `manifest\backup-manifest.json` + authorized deltas only |
| Procedure | `docs\RECOVERY.md` |
| Secure Seagate orchestrator (Dec 4/5 pattern) | `Temp\Invoke-DoryRecoveryCheckpointSecure*.ps1` |
| Secure B2 orchestrator (Dec 5 extension) | `Temp\Invoke-DoryB2OffsiteCheckpointSecure-2026-12-05.ps1` |

## Repository identities

- Seagate: disk serial `NA8T1PYC`, repo `E:\DORY_Disaster_Recovery\restic-repo-seagate` (letter may vary; resolve by serial).
- B2: `s3:s3.us-east-005.backblazeb2.com/dory-recovery-b2-2026-a7k9` with `-o s3.region=us-east-005`.
- B2 repository id (historical verified): `2809c2d29a734edfab80550d0c4c3a17648e658f8a797fc01164d493a609fe36`.

## Credential model (names only in docs)

Process env + optional in-memory `SecureString` vault for the authorized campaign session:

- `DORY_RESTIC_PASSWORD_SEAGATE`
- `DORY_RESTIC_PASSWORD_CLOUD` (must differ from Seagate)
- `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / `AWS_DEFAULT_REGION=us-east-005`

Record **Bitwarden entry names** when verified in a checkpoint dialog; never record values. Env bindings above are the injection targets.

### Founder Credential Efficiency Standard (2026-12-07)

- Request each distinct credential **once** per authorized campaign.
- When BOTH Seagate and B2 are in scope, collect Seagate + cloud + B2 secrets in **one combined dialog** at the start of the remaining work (or campaign start).
- Hold secrets in session env / SecureString vault across backup → integrity → restore/dump verify → additive passes. Do **not** clear between Seagate verify and B2.
- Clear only when the campaign completes, aborts, or auth expires.
- Re-prompt only for genuine expiry/auth failure — write a reason artifact (no values).
- Dump/restore verify: use `ConvertTo-DoryResticTreePath` (`/C/...`), short dump filenames under `%TEMP%` (avoid MAX_PATH), and tolerate Windows timestamp ACL noise without relaunching dialogs.
- Detail: Project store `docs/dory-credential-efficiency-standard-addendum-2026-12-07.md`.

### Canonical Bitwarden Credential Register V1 (2026-12-07)

Exact titles + qualified mappings (never invent/abbreviate/swap lookalikes):

| Env | Bitwarden item | Field |
| --- | --- | --- |
| `DORY_RESTIC_PASSWORD_SEAGATE` | `DORY Recovery - Restic Seagate Encryption` | Password |
| `DORY_RESTIC_PASSWORD_CLOUD` | `DORY Recovery - Restic Cloud Encryption` | Password |
| `AWS_ACCESS_KEY_ID` | `DORY - B2 Restic Application Key` | Username / key ID |
| `AWS_SECRET_ACCESS_KEY` | `DORY - B2 Restic Application Key` | Password / key secret |
| `CURSOR_API_KEY` | `DORY - Cursor Agent API Key` | Password |

Dialogs must show the **exact full title** beside each field and state Username vs Password. Full register: Project `docs/dory-canonical-bitwarden-credential-register-v1-2026-12-07.md`.

## Standard checkpoint sequence

1. Confirm Founder auth bound (Seagate and/or B2).
2. Host quiescence: pilot VMs Off; no duplicate restic workers for the same destination.
3. Build/reuse combined manifest (base + authorized deltas; skip missing paths).
4. **One combined credential dialog** when session vault empty and destinations authorized (Seagate and/or B2 as scoped).
5. Seagate (if authorized): enable PnP if needed → online disk → `Invoke-DoryCheckpoint` → targeted SHA-256 dump/restore verify (**keep session creds**).
6. B2 (if authorized): `Invoke-DoryCheckpoint` cloud → targeted verify using **same session vault** (no second Seagate/B2 prompt).
7. Additive / gap passes reuse the same vault; clear creds only at campaign boundary; safe dismount / Founder unplug when preflight requires.
8. Consolidate GitHub commit identity + Seagate snapshot + B2 snapshot into one report.
9. Final host preflight when Seagate disconnect is in scope.

## Campaign Execution Visibility Standard V1 (2026-12-07)

Long-running Seagate/B2 checkpoints must give the Founder a **local, close-safe progress view**:

- Prefer a **separate observer process** (safe to attach mid-run) reading orchestrator/restic PIDs + redirected logs + phase artifacts.
- Progress bar only if measurable from real restic/process output; otherwise **indeterminate** + verified heartbeat.
- Show campaign name, task, phase indicators, current op, elapsed, ETA only if reliable, process health, STOP/AUTO-READY, Founder intervention YES/NO, final PASS/FAIL/BLOCKED.
- Closing the window must **not** kill the campaign; no extra UAC/creds; **no secrets**; **never fabricate %**.
- Do **not** interrupt, restart, or duplicate an in-flight restic/orchestrator merely to attach UI.
- Detail: Project `docs/dory-campaign-execution-visibility-standard-v1-2026-12-07.md`. Substantial dashboard deferred post-milestone.

## Anti-patterns

- Do not start a second Seagate or B2 worker while one is already backing up that destination.
- Do not run full DR drills when the task is a routine checkpoint.
- Do not initialize a new cloud/Seagate repository unless auth explicitly requires init.
- Do not request redundant authorization when a campaign extension already covers the destination.
- Do not clear session credentials between dependent phases of the same campaign.
- Do not relaunch credential dialogs to recover from parser/ACL/path/MAX_PATH verify bugs — fix verify, rebind from vault.
- Do not kill or restart LIVE backup to show progress.
