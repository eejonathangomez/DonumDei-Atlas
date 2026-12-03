# DORY disaster recovery procedure

This is the recovery manual. The Seagate repository already exists. Do not initialize it again. Another backup, restore, or cloud operation still needs a separate Founder authorization.

Preparation root: `C:\Users\eejon\AppData\Local\DORY_DR_Preparation`

Scripts live in `scripts\`. Restic is invoked by the user-scoped command `restic`, which launches the winget-managed executable without replacing it. The installed version must remain `restic 0.19.1`.

Documentation reconciled: 2026-12-01 (candidate documentation reconciliation only; NOT a fresh recovery checkpoint or backup execution; latest qualified Seagate checkpoint remains `3598c305` from 2026-11-25 PST).

## Current recovery checkpoint

| Item | Value |
|---|---|
| Repository | `<letter>:\DORY_Disaster_Recovery\restic-repo-seagate` |
| Last observed letter | `E:` |
| Repository ID | `5a9a2a1a8c5356e42218f1376c1d430e79a60fd63fafd78cc1110add92e0186e` (prefix `5a9a2a1a`) |
| Current qualified snapshot | `3598c305` (`3598c305ec7c0a28e648130ca57e58de0d8d8269e203808aa9d2546f62e8f42a`) |
| Snapshot completion time | 2026-11-25 PST (2026-11-26T06:54:14.2386345Z; start 2026-11-26T04:12:10.6706984Z) |
| Retained historical snapshots | `06f47f81` (2026-11-19 23:13:49 PST), `0b6d5f6d` (2026-11-15 comparison baseline), `8c63b6ee` (2026-11-15) |
| Files processed | 109,581 |
| Source data | 23.367 GiB |
| Exclusions verified | 17/17 |
| Targeted same-machine restore verification | PASS — 13/13 isolated restored file SHA-256 hashes matched (bundle `369B61F7...`, publisher `E38D4FDC...`, candidate `e1c553e8...`) |

Covered by the manifest and snapshot `3598c305`: DORY control, historical DORY tools, Donum Dei foundation and active worktree, Family Kanban source, Atlas, Donum Dei Academy, Cursor settings and skills, these recovery scripts and docs, and `founder-exports\family-kanban-backup.json` (archived export; live refresh waived for checkpoint).

Verified results:

- Seagate checkpoint structural `restic check` PASS for repository `5a9a2a1a` (all retained historical snapshots preserved; no new backup mutation during restore-only reconciliation).
- Targeted same-machine isolated restore against snapshot `3598c305` PASS: manifest roots matched, required entries found, 17/17 exclusions verified, and 13/13 rehashed restored files matched the saved execution record (evidence SHA-256 `FF5F883684D75F4C6056A17CDEE755F539D188303C2399734EF320D435B02D63`).
- Historical baseline before `3598c305`: B1 data check passed (`287/287` packs) prior to `06f47f81`; snapshot `0b6d5f6d` matched `production-restore-0b6d5f6d-r3` (`108,103` files, `108,036` byte-identical, `67` authorized Git/remote edits, `23` historical registrations).
- A full `--read-data` reread after `3598c305` has NOT been run.
- Independent replacement-machine recovery against `3598c305` has NOT been verified (`UNVERIFIED`).
- Latest offsite Backblaze B2 checkpoint coverage has NOT been verified (`UNVERIFIED`).
- Documentation reconciliation (`2026-12-01`) updates the procedure record only and does NOT qualify a new backup or Gate D pilot coverage checkpoint.

### Pending pre-Gate-D pilot coverage expansion (required before Gate D)

Before Gate D supervised automated roundtrip, the backup manifest and a separately authorized incremental Seagate checkpoint + targeted restore must be expanded and verified to cover:

1. Isolated pilot VM assets and ownership metadata: `C:\DORY-Pilot-Isolation-V1\DORY-Pilot-Gateway.vhdx`, `C:\DORY-Pilot-Isolation-V1\DORY-Pilot-Worker.vhdx`, `C:\DORY-Pilot-Isolation-V1\ownership.jsonl`, and `C:\DORY-Pilot-Package-Staging-V1\DORY-Pilot-Transfer-V1.vhdx` (temporary staging VM disk `staging*.avhdx` may be excluded only after reproducibility and package bundle retention are proven).
2. Verified installation media and offline package closure: `C:\Users\eejon\AppData\Local\DORY-Pilot-Staging-49a96b1b0954452ca2904119a28f2f43\ubuntu-24.04.5-live-server-amd64.iso` (`97F3D7FF...`) and the offline package closure bundle.
3. Approved Gate C.3.4 R2 payload and ISO (`C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso`, SHA-256 `CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D`) plus reconciled protected WIP.
4. Seagate capacity, credential hygiene, and recovery VM `DORY-Recovery-Test` (`fc9d6546-2baf-4d00-9f11-d4520a86c41d`, `C:\ProgramData\Microsoft\Windows\Virtual Hard Disks\DORY-Recovery-System.vhdx`) preservation checks prior to execution.

Next engineering phase: Gate C.3.4 R2 / Gate C.3.5 pilot isolation completion (under separate Founder authorization), followed by manifest expansion and a separately authorized pre-Gate-D Seagate checkpoint. Do not start DORY or connect the Seagate drive from this document.

## Replacement computer

### Prerequisites

Use a Windows computer. Attach the Seagate drive with serial `NA8T1PYC`. Install Git, Node.js 24, Python 3, Cursor, and Restic 0.19.1. This computer used Git 2.54.0, Node 24.16.0, and Python 3.14.5. Matching major versions is enough. Then run each project's own installer. `node_modules` and `.next` are not in the backup.

Sign in to GitHub and Cursor yourself. Have the Seagate password, and the IBKR and broker logins, in a password store outside this file. This package does not contain them. Cloud recovery also needs `DORY_RESTIC_PASSWORD_CLOUD`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY`. The checks above were on the Seagate copy, not the cloud copy.

GitHub and this snapshot are different copies. Use the snapshot for local DORY history, Donum work in progress, Academy, Cursor settings, and the family JSON. Use GitHub for the published Family Kanban source. Atlas exists in both. `DonumDei-Academy` has no GitHub repository of that name. `AI-Mastery-Academy` is a different GitHub repository and was not verified as this Academy.

### Procedure

Run these from `scripts\` in a normal PowerShell window. The password is typed once and is not saved.

1. Confirm the drive label `Seagate Backup Plus Drive` and serial `NA8T1PYC`. Use the letter Windows assigns. Do not assume `E:`.
2. Install Restic 0.19.1 if `restic version` is not that version.
3. Enter the password through a masked prompt:

```powershell
Import-Module Storage
. .\DoryRecovery.Common.ps1
$secure = Read-Host 'Seagate restic password' -AsSecureString
$pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$env:DORY_RESTIC_PASSWORD_SEAGATE = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
Set-DoryResticPasswordFrom -Name 'DORY_RESTIC_PASSWORD_SEAGATE'
```

4. Confirm the repository and list snapshots. Stop if the ID prefix is not `5a9a2a1a`.

```powershell
restic -r '<letter>:\DORY_Disaster_Recovery\restic-repo-seagate' cat config
restic -r '<letter>:\DORY_Disaster_Recovery\restic-repo-seagate' snapshots
```

5. Create an empty folder that is not inside a project directory. Restore only the current qualified snapshot `3598c305` there:

```powershell
.\Restore-Isolated.ps1 -Repository '<letter>:\DORY_Disaster_Recovery\restic-repo-seagate' -Snapshot '3598c305' -Target '<empty directory>' -ConfirmRestore -ConfirmProduction
```

6. Read `<empty directory>.completion.json`. `verified` is true only when every expected root is present, no unexpected root is present, and the long-path count reports no errors. Restic exit 0 by itself is not that record.
7. DORY control is the restored `DORY_LOOP_CONTROL` folder. Leave `v2\STOP` in place. Do not start the runner and do not create `AUTO-READY`.
8. Donum Dei needs both restored folders: `DonumDei-TradingPlatform` and `DonumDei-TradingPlatform-ux-workflow-001`. The second is a worktree pointer into the first.
9. Repair those pointers only inside the restored copy:

```powershell
.\Repair-RestoredGitLinks.ps1 -RestoredRoot '<restored copy>' -OldRoot 'C:\Users\eejon\OneDrive\Desktop\AI_Projects' -ConfirmRepair
.\Repair-RestoredGitdirBackpointers.ps1 -RestoredRoot '<restored copy>' -ConfirmRepair
```

`Repair-RestoredFilesystemRemotes.ps1` also requires `-EvidencePath`. Use it only when that evidence file is already in hand. Do not point it at the original project.

10. For the current Family Kanban application, clone `eejonathangomez/kanban` branch `main`. The snapshot also contains the Kanban tree from the backup moment. If the two differ, GitHub is the published source.
11. Family records are the restored file `DORY_DR_Preparation\founder-exports\family-kanban-backup.json`. Open the cloned app or `https://family.donumdeitech.com` in the browser that should own the board. Choose **Check backup**, then **Restore backup**. On an empty browser choose **Replace everything**, then confirm. **Cancel** changes nothing. Do not use **Import** for this file. The old **Export** button still saves only the board.
12. Atlas is the restored `DonumDei-Atlas` folder. Academy is the restored `DonumDei-Academy` folder. Atlas can also be cloned from GitHub when only the published docs are needed.
13. In each project that has a `package-lock.json`, run `npm ci`. Reinstall IBKR if trading setup is required, then copy the restored `C:\Jts` settings. Do not launch a broker session from this procedure.
14. Basic checks, and nothing more: the completion file says `verified`, `git status` works in the restored Donum copy, and the family board opens after restore. Do not start DORY, do not deploy, and do not place an order.

Clear the password before closing the window:

```powershell
Clear-DoryResticSecrets
Remove-Item Env:\DORY_RESTIC_PASSWORD_SEAGATE -ErrorAction SilentlyContinue
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
```

### Safety

Recovery does not, by itself, start DORY, create `AUTO-READY`, clear `STOP` or `SYNC_STOP`, deploy a site, connect to a broker, overwrite the computer's existing project folders, or delete an older snapshot. `Restore-Isolated.ps1` refuses a target whose path contains a protected project name, and it refuses a target that is not empty. Do not print passwords, broker secrets, or family records into a report.

### Known limitations

- No one has restored snapshot `3598c305` (or earlier `06f47f81`) on an independent replacement computer (`UNVERIFIED`).
- No one has run the full Donum, DORY, or Family Kanban applications from a restored copy and called that test complete.
- The full `--read-data` pack reread has not been repeated since before `06f47f81`; `3598c305` passed structural `restic check` and targeted same-machine SHA-256 restore (13/13 files).
- Latest offsite Backblaze B2 checkpoint coverage is `UNVERIFIED` against `3598c305`.
- Dedicated pilot Hyper-V VM disks, package bundle, and Gate C.3.4 R2 ISO are not yet covered by `3598c305` and require manifest expansion + a separately authorized checkpoint prior to Gate D.
- Installed programs, `node_modules`, `.next`, Python virtual environments, and IBKR program files must be installed again.
- Browser profiles are excluded. Family records come from `family-kanban-backup.json` inside `3598c305` (archived export; live export freshness `UNKNOWN`, refresh waived at checkpoint), and only if the app accepts that file.
- GitHub and snapshot `3598c305` can hold different revisions. The snapshot reflects local state at completion on 2026-11-25 PST.

## Passwords and cloud credentials

Use two different passwords. Store them where the Founder can retrieve them. This package does not contain either password.

- Cloud repository password: process environment variable `DORY_RESTIC_PASSWORD_CLOUD`
- Seagate repository password: process environment variable `DORY_RESTIC_PASSWORD_SEAGATE`
- Backblaze application key id: `AWS_ACCESS_KEY_ID`
- Backblaze application key: `AWS_SECRET_ACCESS_KEY`

Set the variables in the current PowerShell process only. Do not put them in a script, a committed file, or a command-line argument. The scripts clear `RESTIC_PASSWORD` when they finish. They reject the operation when the two restic passwords are both present and identical.

The cloud repository URL is `s3:s3.us-east-005.backblazeb2.com/dory-recovery-b2-2026-a7k9`. This is the restic 0.19.1 S3 form `s3:endpoint/bucket`. Cloud commands also pass `-o s3.region=us-east-005`. They do not put secrets on the command line. Before restic starts, the scripts remove `RESTIC_PASSWORD_FILE` and `RESTIC_PASSWORD_COMMAND` from the script process, because restic uses a password file in preference to `RESTIC_PASSWORD`.

## Seagate identity

The scripts select the disk with serial `NA8T1PYC`, USB bus, volume label `Seagate Backup Plus Drive`, and NTFS. They then use that disk's current drive letter. A missing parent directory, a label mismatch, or free space below 50 GB fails the operation before restic writes. The last observed letter was `E:`.

The repository directory, created only by an authorized init, is `<letter>:\DORY_Disaster_Recovery\restic-repo-seagate`.

## Authorized production sequence

The Seagate repository and snapshots (`3598c305`, `06f47f81`, `0b6d5f6d`, `8c63b6ee`) already exist. Do not run either initialize script again unless the Founder is creating a new repository on purpose.

Run a later backup only after a new authorization, from a normal shell where `DORY_DR_QUALIFICATION` is unset. The DORY runner must not be running.

```powershell
$env:DORY_RESTIC_PASSWORD_CLOUD = '<cloud password>'
$env:AWS_ACCESS_KEY_ID = '<application key id>'
$env:AWS_SECRET_ACCESS_KEY = '<application key>'
.\Initialize-CloudRepository.ps1 -ConfirmInit

$env:DORY_RESTIC_PASSWORD_SEAGATE = '<different seagate password>'
.\Initialize-SeagateRepository.ps1 -ConfirmInit

.\Backup-Cloud.ps1 -ConfirmBackup
.\Backup-Seagate.ps1 -ConfirmBackup

.\Verify-Snapshot.ps1 -Repository 's3:s3.us-east-005.backblazeb2.com/dory-recovery-b2-2026-a7k9' -ConfirmVerify -ConfirmProduction
.\Verify-Snapshot.ps1 -Repository '<letter>:\DORY_Disaster_Recovery\restic-repo-seagate' -ConfirmVerify -ConfirmProduction
```

Remove the environment variables at the end of the session with `Remove-Item Env:\DORY_RESTIC_PASSWORD_CLOUD, Env:\DORY_RESTIC_PASSWORD_SEAGATE, Env:\AWS_ACCESS_KEY_ID, Env:\AWS_SECRET_ACCESS_KEY, Env:\RESTIC_PASSWORD`.

## Isolated restore

Create an empty directory outside every protected project workspace. Restore into that directory:

```powershell
.\Restore-Isolated.ps1 -Repository '<repository>' -Snapshot '<snapshot id>' -Target '<empty directory>' -ConfirmRestore -ConfirmProduction
```

The script refuses a target path that contains a protected project name, and it refuses a target that is not empty. A directory root is restored into its own folder under the target. A file root, such as `C:\Jts\jts.ini`, is restored as a file of that name. Restic's `snapshot:subfolder` form accepts only directories, so a file is restored from its parent directory with an include anchored at that parent (`/file-name`). A bare file name would also select another file of the same name in a subdirectory. This avoids recreating the `C:\Users` directory and the Windows access list that ordinary users cannot modify. A whole-snapshot restore is not used. After every root returns exit 0, the script counts the restored tree through `\\?\` extended paths, because PowerShell 5.1 `Get-ChildItem` and `Test-Path` report paths of 260 characters or more as missing when long paths are disabled. It writes `<target>.completion.json` beside the restore directory. `verified` is true only when every expected root is present, no unexpected root is present, and the extended enumeration reports no errors. Restic exit 0 by itself is not that record.

After restore, linked Git worktrees still contain absolute `gitdir:` paths from the original computer. Rewrite those pointers only inside the restored copy:

```powershell
.\Repair-RestoredGitLinks.ps1 -RestoredRoot '<restored copy>' -OldRoot 'C:\Users\eejon\OneDrive\Desktop\AI_Projects' -ConfirmRepair
```

The Donum object database is `DonumDei-TradingPlatform\.git`. The active worktree `DonumDei-TradingPlatform-ux-workflow-001\.git` is a pointer into that database. Restore both directories. After the forward pointers are rewritten, repair only the administrative `gitdir` files whose restored `.git` file points back at them:

```powershell
.\Repair-RestoredGitdirBackpointers.ps1 -RestoredRoot '<restored copy>' -ConfirmRepair
```

Registrations whose worktree was excluded from the backup stay byte-for-byte unchanged and are classified `unavailable-historical`. Recovery checks read that stored text and do not open the original or temporary path. `git worktree list` is not a recovery command, because it opens those paths. Filesystem remotes inside the restored copy are not required when the repository has a local HEAD and object database. Redirect those restored remotes with `Repair-RestoredFilesystemRemotes.ps1`; do not change the original repository.

A replacement computer also needs Git, Node.js 24, Python 3, and the restic 0.19.1 package. Reinstall dependencies with the project installers. `node_modules` and `.next` are excluded from the backup.

Family Kanban source in this snapshot is the tree at backup time. The published source is GitHub `eejonathangomez/kanban` branch `main`. Family records are not in Git. They are in `founder-exports\family-kanban-backup.json` inside snapshot `3598c305` (with prior copy retained in `06f47f81`). Restore that file through **Check backup** and **Restore backup**, as described in `BROWSER-KANBAN-RECOVERY.md`. The browser profile itself is not in the backup.

IBKR binaries are not in the backup. Reinstall Trader Workstation or IB Gateway, then restore `C:\Jts\jts.ini`, `xmlopt.dat`, `tws.vmoptions`, and `C:\Jts\ibgateway` only if those files were included by the authorized backup.

## Reconciliation

`Invoke-Reconcile.ps1` records Git HEAD values and SHA256 hashes for named files. Compare a post-restore run with `reports\git-baseline.json`. The baseline records repository identity. It does not hash credential files.

## Recovery principles

This is the procedure Atlas, DORY, and Cursor reuse. Do not copy it into a second recovery system. Atlas knowledge-domain pages and the DORY incident runbook may point here. They do not replace it.

Snapshot `0b6d5f6d` was compared with `production-restore-0b6d5f6d-r3`: 108,103 files were present, 108,036 were byte-identical, 67 differences were authorized Git-link and sandbox-remote edits, and 23 historical registrations matched the snapshot.

1. A completed backup is not proof of recovery. Recovery is a separate isolated restore.
2. Verify that restore independently. Restic exit 0 is not the record. `<target>.completion.json` must show every expected root, no unexpected root, and no extended-path enumeration errors. Compare source files by SHA-256 before calling the restore qualified.
3. When `LongPathsEnabled` is 0, PowerShell `Test-Path` and `Get-ChildItem` report paths of 260 characters or more as missing. Count and read the restore through `\\?\` extended paths.
4. Git worktree recovery is bidirectional. A restored `.git` file must point at its administrative directory inside the restore, and that directory's `gitdir` file must point back at the restored `.git` file.
5. An unmatched `gitdir` registration is an unavailable historical registration. Preserve it. Do not treat it as a missing active worktree, and do not open its original or temporary path.
6. Original repositories stay protected. Restore and repair refuse a root whose path contains a protected project name or `DORY_Disaster_Recovery`.
7. Authorized recovery edits are not corruption. The qualified set is 33 restored `.git` files, 33 administrative `gitdir` files, and the restored sandbox remote. Any other content difference is a defect.
8. A confirmed defect needs a prevention check and a regression test in this preparation package. File-root restore, long-path inventory, Git-link repair, historical preservation, remote isolation, and snapshot comparison each have one.
9. A routine checkpoint backs up, checks the repository, and records the snapshot id and manifest hash. It does not restore files. A full recovery drill is the isolated restore, link repair, and snapshot comparison.
10. Future Atlas or DORY recovery planning starts from this file. The DORY incident runbook remains the runner-recovery procedure. The Atlas Efficiency Loop uses "checkpoint" for a different engineering claim and is not this backup procedure.

## Routine checkpoint

A checkpoint backs up the paths in the manifest supplied to the command, runs structural `restic check`, records the new snapshot id and that manifest's SHA-256, and reports PASS or FAIL. It does not restore files, forget snapshots, or prune packs. Production mode refuses to start while `dory_v2_runner.ps1` is running. A Seagate checkpoint also refuses before any backup when the Seagate volume has less than 50 GiB free, the same minimum `Backup-Seagate.ps1` uses. `restic check --read-data` remains a separate heavier read. A full recovery drill remains the isolated restore, link repair, and snapshot comparison.

The production command creates a new snapshot. This qualification does not run it:

```powershell
.\Invoke-DoryCheckpoint.ps1 -Repository '<letter>:\DORY_Disaster_Recovery\restic-repo-seagate' -ManifestPath '<preparation>\manifest\backup-manifest.json' -ReportPath '<preparation>\reports\checkpoint.json' -ConfirmCheckpoint -ConfirmProduction
```

Run it only after a separate Founder authorization, from a normal shell where `DORY_DR_QUALIFICATION` is unset, with `DORY_RESTIC_PASSWORD_SEAGATE` set in that process. Do not initialize Backblaze as part of a Seagate checkpoint. The current qualified recovery checkpoint is snapshot `3598c305` (2026-11-25 PST). Earlier snapshots `06f47f81`, `0b6d5f6d`, and `8c63b6ee` remain retained in the repository. Do not delete any retained snapshot.

## Snapshot comparison

Compare a snapshot with an isolated restore by SHA-256. The command reads the repository with `--no-lock` and `--no-cache`. It does not restore again and it does not contact a network remote. Authorized Git link repairs and the isolated sandbox remote are supplied as allowed content differences. Historical registrations must still match the snapshot bytes.

```powershell
.\Invoke-DorySnapshotCompare.ps1 -Repository '<letter>:\DORY_Disaster_Recovery\restic-repo-seagate' -Snapshot '<snapshot id>' -RestoreRoot '<isolated restore>' -ManifestPath '<preparation>\manifest\backup-manifest.json' -AuthorizedPath '<authorized.json>' -HistoricalPath '<historical.json>' -ReportPath '<report.json>' -ConfirmCompare -ConfirmProduction -Prompt
```

`-Prompt` asks for the Seagate password in a local window. The password is not written to the report.
