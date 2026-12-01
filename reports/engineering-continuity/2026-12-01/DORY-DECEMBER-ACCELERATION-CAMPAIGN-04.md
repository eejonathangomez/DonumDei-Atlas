# DORY December Acceleration Campaign 04 — Consolidated Continuity & Qualification Readiness

- **Campaign:** `DORY-DECEMBER-CAMPAIGN-04-QUALIFICATION-READINESS-V1`
- **Evaluated Date:** `2026-12-01` (`09:31:12 PST`, UTC-8)
- **Worktree & Candidate Branch:** `C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01` on `cursor/dory-campaign-04-review-ffe1` (branched cleanly from `79b91b84c9c92623ebd30fc6436e179b9195ed96` / `cursor/dory-campaign-03-review-ffe1`)
- **Authority Grant:** `NONE` (read-only host verification, local software hardening, and review branch preparation only; `v2/STOP = STOP`; `AUTO-READY = NO`)

---

## 1. Consolidated Continuity Across Campaigns 01–04

| Campaign | Focus | Key Artifacts & Disposition |
| --- | --- | --- |
| **Campaign 01** (`a9539fc`, `DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md`) | Provider continuity & handshake reconciliation | Restored `Cursor` as preferred primary manual engineering provider (`Codex` secondary; production DORY worker remains `Cursor`); aligned December 5–7 / 14 / pre-Dec-31 targets (`NONE` approved master roadmap). |
| **Campaign 02** (`0af851f` [PR #1](https://github.com/eejonathangomez/DonumDei-Atlas/pull/1) + `20eae71`) | Breadmaker WS7–9 + host/containment/DR gap closure | Enforced `DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1`, created `Invoke-DoryC34HostPreflight.ps1`, `containment_r2.py`, `RECOVERY.candidate.md`, `test_publication_governance_precedence.py`. |
| **Campaign 03** (`79b91b84`) | Host preflight & adversarial containment review | Hardened 10/10 preflight, 12/12 containment R2, `DORY-C34-EXECUTION-WINDOW-R1/README.md`, and verified host privilege (`Cursor.exe` PID 22448 High IL) & non-enforced `pre-push` governance boundary. |
| **Campaign 04** (`cursor/dory-campaign-04-review-ffe1`) | Qualification readiness defect closure & consolidation | Closed R2 window/preflight defects (11/11 live preflight including `Get-VMFirmware` & `git ls-remote`+`fetch` STOP, 15/15 window safeguards, exact `DORYC34R2`/`STAGE.PY` pins, worktree path correctness), closed all 7 Containment R2 readiness areas (14/14 adversarial tests), codified least-privilege JEA boundary (WS3), and reconciled PR #1 + Campaigns 01–04. |

---

## 2. Permanent Breadmaker, Minimum Founder Intervention & Remote Operability (WS3)

Under `DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1`:
- **Minimum Founder intervention:** Gate C.3.4 R2 requires **0 Windows host commands/clicks** from the Founder if Cursor pre-stages ISO/VM/`vmconnect` under an explicit window authorization, and **1 `vmconnect` login + 1 single compound validation command + `sudo poweroff`** inside `DORY-Pilot-Gateway`.
- **Remote operability:** Routine read-only host preflight is fully automated without physical presence; PowerShell Direct does not support Linux guests and `Guest Service Interface`/`KVP`/SSH remain absent in `DORY-Pilot-Gateway`.
- **Least-privilege boundary (`WS3`):**
  - Observed live execution context on `PGOMEZGONZALEZ`: `Cursor.exe` (`PID 22448`) runs at `High` Mandatory Integrity Level (`S-1-16-12288`, `BUILTIN\Administrators`), inherited through `cursor-agent` -> `powershell.exe`.
  - **Hard rule:** Do **NOT** grant `BUILTIN\Hyper-V Administrators` membership merely for read-only preflight checks (that group conveys full Hyper-V VM mutation authority).
  - **Target transition:** Run Cursor IDE/worker at non-elevated `Medium` IL, expose a constrained read-only JEA PowerShell endpoint (`Get-VM*`, `Get-Disk`, `Get-Volume`, `Get-NetAdapter`, `Get-FileHash`) for preflight, and keep host VM mutations behind a separately authorized mutation controller. No permissions, UAC, groups, or network rules were modified in Campaign 04.

---

## 3. Fresh Live Read-Only Host Preflight & Control State (`VERIFIED 2026-12-01 09:31:12 PST`)

- **Preflight Script:** `C:\Users\eejon\DonumDei-Atlas-continuity-2026-12-01\preparation\DORY-C34-HOST-PREFLIGHT-R1\Invoke-DoryC34HostPreflight.ps1`
- **Verdict:** `PASS` (Exit `0`, **`11/11` checks `PASS`**, `authority_grant: none`):
  1. `vm_power_states`: Exact 4 Gen-2 VMs (`DORY-Pilot-Gateway`, `DORY-Pilot-Staging`, `DORY-Pilot-Worker`, `DORY-Recovery-Test`) with expected GUIDs and `Off` state.
  2. `gateway_guid`: `DORY-Pilot-Gateway` GUID `9a6e591c-73ed-4e47-be52-763723eafae4`.
  3. `gateway_firmware`: `SecureBoot=On` (`MicrosoftUEFICertificateAuthority`), `BootOrder[0]` = `Ubuntu` (`\EFI\ubuntu\shimx64.efi`) ahead of `BootOrder[1]` = `Scsi(0,1)` DVD.
  4. `virtual_switches`: `DORY-Pilot-Private` (`Private`), `Default Switch` (`Internal`); no `External` or extra switches.
  5. `network_adapters`: Exact MACs (`00155D013402`, `00155D013401`, `00155D013403`), zero NICs on `DORY-Recovery-Test`, no host bridge on `DORY-Pilot-Private`.
  6. `gateway_dvd`: Gateway DVD at `SCSI 0:1`; all VM DVDs empty.
  7. `vhdx_attachments`: Exact 5 expected VHDX/AVHDX attachments.
  8. `r2_iso_integrity`: `C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\DORY-C34-R2.iso` (`71,680` bytes, SHA-256 `CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D`, ISO9660 volume label `DORYC34R2`; contents `PAYLOAD.ZIP` `21,068` bytes `CC50D3991FC106E7AC7C65FA330FA8B40FAB954AB1CC832F9DA2046E7D735C56` and `STAGE.PY` `5,864` bytes `809C9098AFCAF6A29A0A3F9B725D507F3444A4E251C95155DA5833FA5EE4EAC7`).
  9. `dory_stop_state`: Local `v2/STOP=STOP` and live remote `origin/main` (`9f4d63025fd32d82eee08ac04fa438a26c0e5c73`, verified via `git ls-remote` + `git fetch`) `v2/STOP=STOP`; `READY`/`SYNC_STOP`/`AUTO-READY` absent.
  10. `seagate_disconnected`: Disk 0 NVMe only; no USB, Seagate, or unknown disk/volume.
  11. `extra_infrastructure`: Exact baseline counts (`4` VMs, `2` switches, `3` VM NICs, `5` VHDXs, `1` physical disk).
- **Control & Manual Results (`VERIFIED`):**
  - `dory-loop-control` `origin/main`: `9f4d63025fd32d82eee08ac04fa438a26c0e5c73` (DORY-v2, sequence `636`, turn `DORY`, status `COMPLETE`, global qualification `YELLOW`, `v2/STOP=STOP`).
  - `dory-loop-control` `origin/atlas/manual-results`: `f97616781ac3cdd95cc63d1dac7c31d2288b4e52` (`LATEST.md` remains `2026-11-25T07:22:01Z` / `2026-11-24 23:22:01 PST` recovery `BLOCKED` record; not current pilot evidence).

---

## 4. Qualification State, Publication Governance & Remaining Recovery Requirements

- **Gate C.3.4 R2 (`OPEN` — next guest execution):** Approved R2 artifacts and 15-safeguard execution-window procedure (`preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md`) are ready under `v2/STOP=STOP`. Original nftables parser failure stands until that window completes.
- **Gate C.3.5 Containment R2 (`MOCKED` host tests PASS; `UNVERIFIED` on live Ubuntu):**
  - **IMPLEMENTED safeguards (`14/14` tests passing with `FakeGatewayRunner`):** exclusive locking across all lifecycle/transfer/reconcile/evidence methods; POSIX `0o700` dir & `uid==0` ownership checks (tested via injectable stat provider on Windows); pre-firewall `applying_firewall` phase + `reconcile_after_crash()` post-kill retention; verified `ip link set dev <nic> down` + post-down check in `hold_down()`/`rollback()`; `SubprocessRunner(timeout=15.0)` command timeouts (`rc=124` -> `Refuse`); sole `table inet dory_pilot` + expected policy contract verification; `os.fsync` + `0o600` atomic writes for snapshots/squid + `verify_persisted_evidence()` integrity check.
  - **PROPOSED / UNVERIFIED:** Live Ubuntu 24.04 execution (`netplan`, `nft`, `squid`, `apparmor_parser`, kernel `ip`/`sysctl`) inside `DORY-Pilot-Gateway` remains `UNVERIFIED` until a separately authorized Gate C.3.5 window.
- **Publication Governance Boundary:** `CURSOR / AUTO` remains classified `INCOMPATIBLE` with strict local-only campaigns requiring hard technical no-publication enforcement because `core.hookspath` has no `pre-push`/branch-guard hook and `credential.helper=manager` + Cursor OAuth remain active.
- **Remaining DR / Recovery Requirements:** `preparation/DORY-DR-RECOVERY-RECONCILIATION-R1/RECOVERY.candidate.md` reconciles `C:\Users\eejon\AppData\Local\DORY_DR_Preparation\docs\RECOVERY.md` (not directly modified); independent-machine restore, fresh Family Kanban export, offsite coverage, and snapshot `8c63b6ee` remain `UNVERIFIED`/`NOT VERIFIED`.

---

## 5. PR #1 & Campaign 03–04 Reconciliation & Merge Recommendation

- **Ancestry:** `origin/atlas/planning` (`6332660`) -> [PR #1](https://github.com/eejonathangomez/DonumDei-Atlas/pull/1) (`0af851f`, 10 files `+382 -21`) -> `local/campaign-02-gap-closure` (`20eae71`) -> `cursor/dory-campaign-03-review-ffe1` (`79b91b84`, 19 files `+3002 -13` over `0af851f`) -> `cursor/dory-campaign-04-review-ffe1` (strictly linear fast-forward descendant of `6332660` and `0af851f`; zero conflicts, zero lost evidence).
- **Merge Recommendation (NOT executed):**
  1. Keep [PR #1](https://github.com/eejonathangomez/DonumDei-Atlas/pull/1) (`0af851f`) untouched during review; do **not** merge PR #1 alone and leave Campaign 03–04 stranded, or rebase protected `C:\Users\eejon\DonumDei-Atlas` (`ac676ce9`).
  2. After Founder review of `cursor/dory-campaign-04-review-ffe1`, fast-forward/merge `cursor/dory-campaign-04-review-ffe1` into `atlas/planning` (which cleanly absorbs PR #1 `0af851f`, Campaign 02 `20eae71`, Campaign 03 `79b91b84`, and Campaign 04 together, allowing PR #1 to be closed cleanly as superseded/merged).
  3. Preserve protected WIP in `C:\Users\eejon\DonumDei-Atlas` (`ac676ce9`) until reconciled separately.
