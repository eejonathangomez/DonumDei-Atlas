---
cursor:
  subagentId: "bc-8f563109-1f1e-592b-90c0-de2ab4d7b850"
---

# DORY Overnight Execution Standard v1

- **ID:** `DORY-OVERNIGHT-EXECUTION-STANDARD-V1`
- **Campaign provenance:** `DORY-DECEMBER-OVERNIGHT-ACCELERATION-CAMPAIGN-01-V1` / DRD-54 / WS4
- **When drafted:** 2026-12-04 America/Los_Angeles
- **Authority:** CANDIDATE — Project-store + provider instructions. **Not** execution authority. Does **not** merge into canonical Atlas handshake until Founder authorization.
- **Security posture:** strengthen automation discipline; **never** weaken auth, isolation, artifact integrity, STOP, or credential handling.

---

## 1. Purpose

Define how Atlas, Cursor (and secondary providers), and DORY-shaped overnight campaigns run while the Founder sleeps or is away from the console — maximizing parallel progress without inventing authority or capturing secrets.

---

## 2. Permanent operating invariants (non-negotiable)

| Invariant | Rule |
| --- | --- |
| Founder authorization only | No live gate, VM Start, containment apply, networking change, merge, STOP release, READY/AUTO-READY, broker, or control write without **explicit Founder authorization** for that bound. |
| `FOUNDER_MANUAL_COMMAND_COUNT=0` | Founder must not be asked to type/paste guest or host commands, scripts, paths, or hashes. |
| `FOUNDER_INTERVENTION=AUTHENTICATION_AND_AUTHORIZATION_ONLY` | Founder authenticates (password / 2FA / vault unlock as required) and authorizes windows. Cursor owns delivery, execution, monitoring, evidence, cleanup after auth. |
| Role split (Breadmaker) | **Founder authenticates. Cursor executes. Atlas architects and reviews.** |
| No plaintext password retention/logging | Never capture, store, echo, commit, screenshot-OCR, or log password values. Bitwarden / OS secure prompt only. |
| Secure bounded sessions | Use approved credential providers and time-bounded auth sessions only; no passwordless sudo for convenience; no new remote-access pathway without separate Atlas architectural review + Founder auth. |
| Fail closed | Missing auth, UNKNOWN safety claim, or delivery failure → stop that mutating stream; preserve known-good. |
| Parallel on blocker | If one workstream blocks on Founder auth or hardware, **continue other authorized / docs / host-side streams**. |
| One morning report | Overnight ends with **one** consolidated engineering report (completed work, evidence, blockers, exact next live qualification task) + Atlas paste-block. |

---

## 3. Campaign-start authentication consolidation

At the **start** of an overnight or multi-WS campaign (not mid-job repeatedly):

1. Founder reviews campaign brief hard stops + authorized bounds.
2. Founder performs **one consolidated auth window** for all streams that will need the same credential class (e.g. one sudo/session unlock for planned host ops) — only for streams already authorized.
3. Cursor stages all post-auth work so subsequent steps do not re-prompt for command typing.
4. If a later stream needs a **new** privilege class or physical action (Seagate attach, STOP release, uplink), it waits for a **new** Founder authorization — do not stretch the first auth.
5. Record intervention count as **auth events**, never as command typing.

---

## 4. Approved credential / session model

**Allowed**

- Founder-typed password at OS/guest secure prompt when sudo/login requires it (value never logged).
- Bitwarden (or equivalent vault) held by Founder; agents request **auth action**, not secret values.
- Pinned job packages / allowlists / SHA-256 manifests as authorization artifacts (hashes, not passwords).
- Existing qualified delivery channels (e.g. `LINUX_PINNED_RUNNER_V2` after live qual PASS).

**Forbidden**

- Agents requesting passwords in chat, files, env dumps, or screenshots.
- Storing passwords in repo, Agent Store, evidence JSON, or install media beyond ephemeral shredded install secrets already governed by live-qual procedure.
- Passwordless sudo, shared root keys, or new SSH/listeners to “help overnight.”
- Equating Cloud Agent reachability with local host Administrator rights.
- Weakening isolation (GSI/COM/network) without separate Founder + Atlas review.

---

## 5. Overnight workstream operating rules

1. **Docs / recover-first / host-side mock tests** may proceed under campaign brief without VM Start.
2. **Mutating host/guest ops** require named Founder authorization in the brief or a follow-up ack.
3. On blocker (auth, hardware, UNKNOWN): mark stream `BLOCKED`, state exact Founder choice needed, **continue other WS**.
4. Prefer recover-existing plans (Campaign 01–04, prior store reports) over new designs.
5. Preserve: STOP, AUTO-READY NO (unless separately authorized), 4 Off / empty DVD / preflight 11/11 baseline unless a WS is explicitly authorized for bounded Start.
6. No canonical merge; candidate PRs only when the campaign explicitly allows publication governance for that branch.

---

## 6. Provider instructions (Cursor primary · Codex secondary)

### Cursor (primary overnight executor)

- Own delivery/execution after Founder auth; measure interventions; keep MANUAL=0.
- Write evidence under Project `docs/` / `internal/` with honest VERIFIED/REPORTED/HISTORICAL/UNKNOWN labels.
- Emit Atlas paste-blocks for any Founder/Atlas-bound result.
- Never invent READY, clear STOP, or apply C35/Gate C.4/Worker start without auth.
- On auth/hardware blocker: park that WS, continue others, fold into morning report.

### Codex (secondary manual provider)

- Use only when Founder selects it for a bounded manual investigation.
- Same MANUAL=0 / no plaintext password / no authority invention rules.
- Not a qualified production DORY worker; do not rewrite `CURSOR/READY` contracts to Codex.
- Default report: one fenced Markdown result with evidence classes.

### Atlas (architect / reviewer)

- Recover handshake + live evidence; distinguish proposed vs authorized.
- Do not treat overnight docs as STOP release or gate pass.
- Morning: reconcile one consolidated report; name next authorized live qualification task.

### DORY (control plane)

- Untouched overnight unless a separately authorized mailbox publication exists.
- `v2/atlas-publication-request.json` remains DATA/non-authority.

---

## 7. Candidate Atlas handshake adoption (non-authorizing text)

**Home when Founder authorizes:** extend Breadmaker section of `docs/EFFICIENCY-LOOP-HANDSHAKE.md` + `handshake/efficiency-loop-handshake.json` `host_operability_requirement` on an isolated `cursor/*` branch from current `origin/atlas/planning` — **not** via protected primary WIP `ac676ce9…`.

### Candidate stable bullets to add

```text
Overnight / multi-WS campaigns (DORY-OVERNIGHT-EXECUTION-STANDARD-V1):
- Founder authorization only for mutating bounds; docs/host-side prep may parallelize under campaign brief.
- FOUNDER_MANUAL_COMMAND_COUNT=0; FOUNDER_INTERVENTION=AUTHENTICATION_AND_AUTHORIZATION_ONLY.
- Consolidate authentication at campaign start for the authorized bound; do not re-ask command typing.
- Use secure bounded sessions and approved credential providers; never retain/log plaintext passwords.
- On blocker, continue other workstreams; deliver one morning consolidated report + Atlas paste-block.
- Does not grant READY, STOP release, merge, broker, networking, or VM Start.
```

### Candidate manifest fields (`host_operability_requirement`)

```json
{
  "overnight_execution_standard": {
    "id": "DORY-OVERNIGHT-EXECUTION-STANDARD-V1",
    "founder_manual_command_count": 0,
    "founder_intervention": "AUTHENTICATION_AND_AUTHORIZATION_ONLY",
    "auth_consolidation": "campaign_start",
    "on_blocker": "continue_other_workstreams",
    "morning_deliverable": "one_consolidated_report_plus_atlas_paste",
    "password_handling": "no_plaintext_retention_or_logging",
    "execution_authority": false
  }
}
```

**Adoption status:** CANDIDATE in Project store only. Continuity tip already carries Breadmaker 1a/1b; this standard **strengthens** MANUAL=0 / overnight parallelism without weakening security.

---

## 8. Morning consolidated report contract

Every overnight campaign must leave **one** morning-ready report under Project `docs/` containing:

1. Campaign ID, STOP/AUTO-READY, hard stops held
2. Per-WS completed work + evidence paths + classification
3. Blockers with exact Founder choices (A/B/C style when useful)
4. Exact next **live** qualification task (single sentence)
5. Atlas paste-block

---

## 9. Alignment checklist vs Project `preferences.md`

| Preference | Overnight standard |
| --- | --- |
| Atlas paste-block + copy affordance | Required on morning report and WS closeouts |
| Breadmaker / no lengthy guest typing | MANUAL=0 supersedes; Cursor delivers after auth |
| Founder authenticates only; Cursor executes | Identical role split |
| No password capture/store | Identical + explicit no-log rule |
| Do not weaken auth/isolation/integrity | Restated as hard invariant |

---

## Atlas paste block — WS4

```text
ATLAS — DRD-54 / WS4 overnight execution standard v1 (2026-12-04 PT)
Verdict: CANDIDATE standard published · security not weakened · no live ops
Rules: Founder authz only · FOUNDER_MANUAL_COMMAND_COUNT=0 · AUTH_AND_AUTHZ_ONLY
Consolidate auth at campaign start · secure bounded sessions / approved credential providers
No plaintext password retention/logging · on blocker continue other WS · one morning consolidated report
Provider: Cursor primary / Codex secondary · Atlas architects · DORY control untouched without separate auth
Handshake adoption: candidate text only (Project docs); do not merge into atlas/planning without Founder
Deliverable: docs/dory-overnight-execution-standard-v1.md · preferences.md aligned
```
