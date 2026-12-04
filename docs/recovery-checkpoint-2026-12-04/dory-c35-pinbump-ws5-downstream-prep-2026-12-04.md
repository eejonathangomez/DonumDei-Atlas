---
cursor:
  subagentId: "bc-8f563109-1f1e-592b-90c0-de2ab4d7b850"
---

# DRD-57 / WS5 — Pinbump-campaign parallel downstream prep (docs only)

- **Mission:** `DORY-C35-RUNNER-BUILTIN-PINBUMP-THEN-LIVE-APPLY-V1`
- **Task:** DRD-57 (parent DRD-55) · **WS5 ONLY**
- **When:** 2026-12-04 America/Los_Angeles
- **Mode:** OFFLINE PREP · AUTO-READY: NO · STOP: ASSERTED · `FOUNDER_MANUAL_COMMAND_COUNT=0`
- **Hard stops held:** no gate execution · no networking · no VM Start · no broker · no merge · no DORY control writes · no STOP release · no credential capture · no host fingerprint rewrite

**Verdict:** PASS (docs-only advance of overnight WS3). Recover-first; no live C.4 / Gate D / Efficiency / DR / merge.

**Host WS1–WS4 cross-link:** published (fingerprints owned by host — not rewritten here).

| Host deliverable | Cross-link |
| --- | --- |
| Pinbump prep report (WS1–WS4 consolidated) | `docs/dory-c35-runner-builtin-pinbump-then-live-apply-v1-prep-report-2026-12-04.md` |
| C35 live-application authorization package | `docs/dory-c35-linux-runner-live-application-authorization-package-2026-12-04.md` |

**Host status note (brief):** MOCKED_HOST qual **PASS 12/12**; **INSTALL+LIVE** still awaits Founder auth; Seagate USB connected blocks preflight **11/11** (host reports 9/11). No gate execution from WS5.

---

## Recover-first (do not reinvent)

| Stream | Authoritative prior | This WS5 advance |
| --- | --- | --- |
| Gate C.4 | Overnight WS3 Stream A + Campaign 01 §6 15-case matrix | Runner-job packaging map + split auth bounds + evidence contract (docs) |
| Gate D | WS3 Stream B + Campaign 01 §7 | Offline toolchain pin **draft** + synthetic fixture contract (docs; no download) |
| Efficiency Loop | WS3 Stream C + overnight standard + seq 636 | Supervised RO acceptance checklist (docs; no mailbox write) |
| DR | WS3 Stream D + `RECOVERY.candidate.md` | Founder disposition choices + pre-Gate-D expansion checklist (docs; no Seagate) |
| Canonical docs | WS3 Stream E + morning report | Updated disposition table including pinbump mission + overnight standard |

**Parent recover inventory:** `docs/dory-december-overnight-ws3-downstream-prep-2026-12-04.md`  
**Morning context:** `docs/dory-december-overnight-campaign-01-morning-report-2026-12-04.md`  
**Overnight rules:** `docs/dory-overnight-execution-standard-v1.md`

---

## Stream A — Gate C.4 Gateway acceptance (offline advance)

### Still blocked on (live — not this WS)

1. Host pinbump + Founder auth → live C.3.5 apply via runner (mission critical path).
2. Separate Founder authorization naming **current-boot** vs **persistence** C.4 subsets.

### Reuse (unchanged)

Campaign 01 §6 **15-case** matrix and **5-step** Founder procedure — see overnight WS3 Stream A. Do not invent a new matrix.

### Advance — MANUAL=0 delivery mapping (candidate design only)

After C.3.5 PASS and a **separately authorized** C.4 window, prefer `LINUX_PINNED_RUNNER_V2` (post–pinbump architecture) over console command typing.

| C.4 row class | Candidate delivery shape | Notes |
| --- | --- | --- |
| Read-only observe (rows 1–2, 4, 6–11) | One or more **observe-only** runner builtins / pinned jobs that emit structured evidence JSON; `mayTouchNetwork=false`, `mayModifyProduction=false` | Exact builtin names + fingerprints = host prep report (do not mint/rewrite here) |
| Traffic / worker-boundary (rows 3, 5) | Separate Founder row-auth; Worker remains **Off** for first pass | Do not boot Worker in current-boot package |
| Service restart (row 12) | Separate auth after RO PASS | Not in first package |
| Persistence / reboot (row 13) | **Higher gate** — own Founder auth; not bundled with current-boot | |
| Fail/kill/rollback (row 14) | Reuse C.3.5 journal semantics; never delete changed firewall | Align evidence with containment logs |
| `/run` evidence copy (row 15) | Required before Off that must retain evidence | Job-mount collect + host retrieve pattern from DRD-49 |

**Split Founder auth packages (later — not tonight):**

| Package | Includes | Excludes |
| --- | --- | --- |
| `C4-CURRENT-BOOT-RO-V1` | Rows 1–2, 4, 6–11, 15 | Worker boot, service restart, reboot persistence, uplink |
| `C4-CURRENT-BOOT-ADVERSARIAL-V1` | Rows 3, 14 (+ optional 12 with extra ack) | Persistence |
| `C4-PERSISTENCE-V1` | Row 13 only after current-boot PASS | Everything else |

### Evidence contract (docs template — no live capture)

Each C.4 job evidence dir should eventually include (when authorized):

- `linux-job-evidence.json` (channel, operationId, jobSha256, integrityOk, authorizationOk, networkUsed, wroteOutsideJobMount)
- Row-id → pass/fail/unknown with raw observe snippets (no secrets)
- Pre/post host preflight pointers (11/11 restore after window)
- Explicit `Worker=Off` attestation for first-pass packages

### Exact next steps (still offline / later)

1. Host pinbump prep linked above — do not invent/rewrite runner hashes here.
2. After C.3.5 live PASS: Founder authorizes `C4-CURRENT-BOOT-RO-V1` only.
3. Do not execute C.4 in this mission.

---

## Stream B — Gate D Worker qualification (offline advance)

### Still blocked on

Gate C.4 current-boot PASS + `RECOVERY.md` reconcile to `3598c305` (+ pilot paths). **No Worker Start** this WS.

### Reuse identity (HISTORICAL — re-verify before any boot)

`DORY-Pilot-Worker` / `b427c316-ba98-4a38-93aa-2aed713f8983` — see overnight WS3 Stream B.

### Advance — offline toolchain pin **draft** (versions only; no download/install)

Target guest posture remains Ubuntu 24.04.5 minimized, private NIC, **no default route**, SSH not installed. Pins below are **draft candidates** for a future offline bundle — not installed, not verified on Worker:

| Component | Draft pin basis | Status |
| --- | --- | --- |
| Node.js | Major **24** (host recovery doc historically cites 24.16.0 as host tool — **not** a guest install proof) | GAP — offline tarball/deb closure missing |
| TypeScript | Pin at Gate D auth time from lockfile of chosen synthetic fixture | GAP |
| Vitest | Same | GAP |
| Bundle transport | Offline media only (no apt uplink); prefer disposable job/transfer VHDX pattern already qualified on Gateway runner path | Design reuse only |
| Account | `doryworker` unprivileged | Not created (Nov 26 evidence) |
| Artifact dir | e.g. `/var/lib/doryworker/artifacts/<run-id>/` (candidate path) | Missing |
| Timeout | Candidate **120s** wall for synthetic task (adjust at auth) | Missing fixture |
| Mutation check | Hash/list workspace outside artifact dir before/after; fail if drift | Missing fixture |

### Advance — synthetic bounded-task fixture contract (docs)

```text
GATE-D-SYNTHETIC-V1 (NOT AUTHORIZED)
objective: prove unprivileged doryworker can complete one offline unit task
inputs: pinned offline Node/TS/Vitest closure + fixture repo slice (read-only media)
actions: run vitest (or equivalent) under timeout; write only under artifact dir
observe: exit code, artifact listing, mutation-check outside artifact dir = empty diff
forbid: default route, host path map, Cursor/Codex in guest, credential prompts, network fetch
shutdown: orderly Off; no Force Stop unless separately authorized
```

### Exact next steps

1. Keep gaps honest — do not paper over missing offline closure.
2. When Founder authorizes Gate D prep window: fresh VM/switch inventory **before** boot.
3. No Ubuntu reinstall; no Sandbox-probe reuse as qualification.

---

## Stream C — Efficiency Loop recommissioning (offline advance)

### Still true

- Seq **636** supervised RO round-trip = HISTORICAL proof pattern, not unattended restore.
- STOP stays asserted; no `publish_enabled`; no control writes this WS.
- Overnight standard candidate governs multi-WS parallelism: `docs/dory-overnight-execution-standard-v1.md`.

### Advance — supervised RO acceptance checklist (docs only; do not publish mailbox)

Use after gates + **separate** Founder auth for a supervised RO task (pattern from Campaign 01 §8 / seq 636):

| # | Check | Pass criterion |
| --- | --- | --- |
| 1 | Authority | Explicit Founder auth for this sequence; STOP rules for the window obeyed |
| 2 | Publish path | Only `Publish-DoryAtomicReadyMailbox` (or Founder-approved equivalent path); no split TASK/STATE |
| 3 | Cursor RESULT | RESULT present with evidence classes; profile READ_ONLY honored |
| 4 | DORY accept | STATE shows COMPLETE for that sequence (or documented BLOCKED with reason) |
| 5 | Atlas independent read | Atlas reads control STATE + `atlas/manual-results` separately; does not trust chat memory |
| 6 | Non-claims | Does **not** claim unattended automation, AUTO-READY, or STOP release |

**Live ChatGPT `Atlas, Handshake` fresh-session test** remains UNKNOWN until Founder runs it — offline fixture is not that proof.

### Exact next steps

1. Do not clear STOP / enable AUTO-READY in pinbump mission.
2. After C.3.5 + C.4 current-boot + DR reconcile: propose one supervised RO task under separate auth.
3. Prefer existing mailbox + pinned-runner evidence paths over new transports.

---

## Stream D — Outstanding disaster-recovery requirements (offline advance)

### Standing vs candidate (unchanged facts)

| Item | Value |
| --- | --- |
| Live `RECOVERY.md` | Still tip `06f47f81` (2026-11-19) at `C:\Users\eejon\AppData\Local\DORY_DR_Preparation\docs\RECOVERY.md` |
| Candidate | Continuity `preparation/DORY-DR-RECOVERY-RECONCILIATION-R1/RECOVERY.candidate.md` → tip `3598c305…` |
| Diff | `RECOVERY.reconciliation.diff` (docs-only candidate; **not** a new checkpoint) |
| Seagate | Disconnected `NA8T1PYC` — do not reconnect this WS |

### Advance — Founder disposition choices (docs apply only; no restic)

| Choice | Meaning | This WS |
| --- | --- | --- |
| **A — Apply docs reconcile** | Copy/apply candidate text into standing `RECOVERY.md` (tip `3598c305`); no backup | Needs Founder auth; not executed here |
| **B — Hold** | Leave `06f47f81` text; keep candidate aside | Default while unauthorized |
| **C — Expand checkpoint** | Connect Seagate; incremental backup covering pilot VHDXs/ISO/R2/ownership | Separate higher auth; **forbidden** this WS |

### Advance — pre-Gate-D expansion checklist (from candidate; not executed)

When **C** is later authorized, coverage must include:

1. `DORY-Pilot-Gateway.vhdx`, `DORY-Pilot-Worker.vhdx`, `ownership.jsonl`, `DORY-Pilot-Transfer-V1.vhdx`
2. Ubuntu ISO `97F3D7FF…` + offline package closure bundle
3. `DORY-C34-R2.iso` `CC0260EE…` + reconciled protected WIP as listed in candidate
4. Recovery VM preservation checks (`DORY-Recovery-Test` / historical GUID in candidate)

Open forever until proven: independent-machine restore, Backblaze/`8c63b6ee`, Family Kanban live export freshness (waiver retained).

Credential **names only** (never values): Seagate Restic password · `DORY_RESTIC_PASSWORD_CLOUD` · `AWS_ACCESS_KEY_ID` · `AWS_SECRET_ACCESS_KEY` · GitHub/Cursor sign-in · Bitwarden guest ops · IBKR/broker out of scope.

### Exact next steps

1. Recommend Founder **A** in parallel with pinbump (docs-only; no Seagate) when ready — does not unblock C.4 by itself but unblocks Gate D prereq.
2. Do not run restic / reconnect drive / init new repo.

---

## Stream E — Canonical documentation reconciliation (offline advance)

### Disposition table (Founder/Atlas decides — no merge this WS)

| Artifact | Tip / state | Proposed disposition |
| --- | --- | --- |
| Primary Atlas checkout | `ac676ce9…` dirty + behind origin | **HOLD** protected WIP — no pull/reset/stash/merge |
| Continuity worktree | Campaign 01–04 + C34/C35 prep | **READ** source of truth for prep; do not overwrite primary |
| PR #1 continuity | `0af851fc…` → `atlas/planning` | **REVIEW** — merge only on Founder auth |
| Overnight standard v1 | Project store candidate | **HOLD** until Founder authorizes handshake adoption |
| Overnight WS3 prep | Project store | **RETAIN** as recover baseline for WS5 |
| Campaign-01 morning report | Project store | **RETAIN** |
| C35 runner auth package | `docs/dory-c35-linux-runner-live-application-authorization-package-2026-12-04.md` | **RETAIN** (read-only; fingerprints owned by host) |
| Pinbump host WS1–WS4 prep | `docs/dory-c35-runner-builtin-pinbump-then-live-apply-v1-prep-report-2026-12-04.md` | **LINKED** — MOCKED_HOST 12/12; INSTALL+LIVE + Seagate/preflight are Founder/host |
| Control `main` | `9f4d6302…` STOP | **NO WRITES** |
| `atlas/manual-results` LATEST | 2026-11-24 DR BLOCKED | Historical — not current pilot |

### Exact next steps

1. Cross-links updated; do not rewrite host fingerprints from WS5.
2. Never silently duplicate canonical docs into another repository.

---

## Dependency order (context for pinbump mission — not authorization)

```text
Host WS1–WS4 pinbump/auth (linked prep report; INSTALL+LIVE awaits Founder; Seagate blocks 11/11)
        ↓ Founder auth
Live C.3.5 via runner (NOT this WS5)
        ↓ separate Founder auth
Gate C.4 current-boot (Worker Off first pass)
        ↓
RECOVERY.md docs reconcile (parallel OK earlier with Founder A)
        ↓
Gate D Worker qual
        ↓
Efficiency Loop supervised RO → later unattended (separate)
```

**WS5 parallel OK:** all five streams as docs/offline prep.  
**WS5 not OK:** gate execution, VM Start, networking, merge, control writes, host fingerprint authorship.

---

## Atlas paste block — WS5

```text
ATLAS — DRD-57 / WS5 pinbump downstream prep (2026-12-04 PT)
Verdict: PASS docs-only advance of overnight WS3 · no gate execution · MANUAL=0
Hard stops: no C.4/D/Efficiency/DR live · no net · no VM Start · no merge · no control writes · no STOP release
Host cross-links: docs/dory-c35-runner-builtin-pinbump-then-live-apply-v1-prep-report-2026-12-04.md
  + docs/dory-c35-linux-runner-live-application-authorization-package-2026-12-04.md
Host note: MOCKED_HOST PASS 12/12; INSTALL+LIVE awaits Founder auth; Seagate USB blocks preflight 11/11
C.4: reuse 15-case matrix; draft MANUAL=0 runner mapping + split auth packages C4-CURRENT-BOOT-RO / ADVERSARIAL / PERSISTENCE
Gate D: draft offline Node24/TS/Vitest pin list + GATE-D-SYNTHETIC-V1 fixture contract · no Worker Start
Efficiency Loop: supervised RO acceptance checklist (seq636 pattern) · no mailbox publish · unattended NOT restored
DR: Founder A=apply RECOVERY.candidate→3598c305 docs-only · B=hold · C=Seagate expand (forbidden now)
Canonical: protect ac676ce9 WIP · no merge · overnight standard remains candidate
Next live remains host/Founder: INSTALL+LIVE auth → C35 apply → then C.4 current-boot
Deliverable: docs/dory-c35-pinbump-ws5-downstream-prep-2026-12-04.md
```
