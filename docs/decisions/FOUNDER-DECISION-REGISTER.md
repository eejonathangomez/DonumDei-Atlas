# Founder decision register

### Atlas candidate tip — December final qualification readiness (2026-12-02)

**RECORDED AS CANDIDATE CONTINUITY TIP ONLY (`DORY-DECEMBER-FINAL-QUALIFICATION-READINESS-CAMPAIGN-V1`). NOT CANONICAL MERGE AUTHORITY. NOT LIVE-DEPLOY AUTHORITY.**

1. Infrastructure restored to Off / empty DVD / preflight 11/11 / STOP asserted after outstanding live window.
2. Companion delivery candidate advanced to separately versioned **C3** (`DORYC34C3`); C1/C2/R2 bytes must remain unmodified.
3. Exact next proposed task is Founder-authorized `DORY-C34-C3-LIVE-VALIDATION-WINDOW-V1` only; no further prep campaign at the qualification-ready boundary.
4. Canonical adoption of this tip into `atlas/planning` / `main` requires separate Founder authorization. Draft PR review is allowed; merge is not.

Durable record: [December final qualification readiness](../../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-FINAL-QUALIFICATION-READINESS.md).

### Governance & Execution-Boundary Finding — Publication Precedence, Least-Privilege Constraint, and Strict Local-Only Incompatibility (2026-12-01)

**RECORDED AS VERIFIED EVIDENCE AND ARCHITECTURAL CONSTRAINT (`DORY-DECEMBER-ACCELERATION-CAMPAIGN-03-V1` / `DORY-DECEMBER-CAMPAIGN-04-QUALIFICATION-READINESS-V1`). NOT EXECUTION AUTHORITY.**

1. **Publication-Authority Precedence:** Later or stricter `DENY_PUBLICATION` directives supersede earlier `ALLOW_CANDIDATE_PR` grants and default cloud-agent PR workflow instructions unless explicitly re-authorized by the Founder for a named scope (`tests/test_publication_governance_precedence.py`). Protected dirty/behind checkouts and DORY control boundaries stay unconditionally denied.
2. **Technical Boundary Verification & Mode Incompatibility:** Read-only inspection of `PGOMEZGONZALEZ` confirmed `core.hookspath` contains only `commit-msg`/`prepare-commit-msg` hooks and **no `pre-push` or branch-guard hook**, while `credential.helper=manager` and Cursor OAuth remain active. Because non-publication in `CURSOR / AUTO` relies on prompt instruction compliance rather than technical boundary enforcement, **`CURSOR / AUTO` is classified as `INCOMPATIBLE` with strict local-only campaigns requiring hard technical no-publication enforcement**.
3. **Host Privilege Limitation & Least-Privilege Policy:** The live `CURSOR / AUTO` worker inherits `High` Mandatory Integrity Level (`S-1-16-12288`) and `BUILTIN\Administrators` from elevated parent GUI `Cursor.exe` (`PID 22448`) through `--service-sandbox-type=none` despite UAC `EnableLUA=1`. `Hyper-V Administrators` has `0` members. **Hard rule:** Do **NOT** grant `BUILTIN\Hyper-V Administrators` membership merely for read-only preflight checks (that group conveys full Hyper-V VM mutation authority). **Target transition:** launch Cursor/worker at non-elevated `Medium` IL, expose a constrained read-only JEA PowerShell endpoint (`Get-VM*`, `Get-Disk`, `Get-Volume`, `Get-NetAdapter`, `Get-FileHash`) for host preflight, and keep VM mutations behind a separately authorized mutation controller.

### Founder direction — Host operability, remote execution, and Breadmaker operating requirements (2026-12-01)

**RECORDED AS PERMANENT ARCHITECTURAL AND OPERATING DIRECTION (`DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1`). IMPLEMENTATION REMAINS PROPOSED — NOT EXECUTION AUTHORITY.** Under the Breadmaker operating principle (Campaign 02 Workstreams 7–9), the Founder established permanent requirements for Atlas, DORY, and Cursor workflows:

1. Require minimum necessary Founder intervention (single-invocation, verified workflows over nested manual reconstruction).
1a. Role split: **The Founder authenticates. Cursor executes. Atlas architects and reviews.** Count Founder interventions per live window.
1b. Eliminate lengthy manual guest command entry: Founder must never be required to manually type lengthy guest validation commands; after Founder authentication, Cursor delivers the approved guest procedure via a **probe-qualified** console channel or offline ISO one-liner (distinct companion media; never mutate approved R2 ISO bytes). Unqualified Hyper-V basic-session SendKeys/PostMessage must not be reused after a failed probe. Guest passwords remain Founder-only.
2. Eliminate repetitive copy-paste between agents by preferring connected GitHub task submission (`v2/atlas-publication-request.json` → `Publish-DoryAtomicReadyMailbox`) and `atlas/manual-results` evidence retrieval whenever eligible.
3. Automate routine host and infrastructure inspection via unprivileged or constrained read-only preflight, separating read-only diagnosis from explicitly authorized, identity-pinned, STOP-gated mutations.
4. Automate task delivery and evidence retrieval; prefer existing qualified automation over manual operations.
5. Support remotely operable engineering workflows so the Founder is not required to be physically present at home for routine infrastructure inspection and, once separately qualified and authorized, bounded pilot qualification operations.
6. Reserve Founder intervention strictly for strategic decisions, explicit authorization gates, exceptional authentication (vault/2FA/broker), and unavoidable physical operations (such as external Seagate drive connection).
7. Preserve quality, security, isolation, and recoverability: never grant unrestricted Administrator access to Cursor, do not equate Cursor Cloud Agent with the local execution environment, and do not introduce any new remote access service or host connectivity pathway without separate Atlas architectural review and explicit Founder authorization.

This entry authorizes documentation alignment only. It does not authorize privilege changes, new remote access pathways, VM execution, STOP release, READY publication, or roadmap ratification (`NONE`).

### Founder campaign — Cursor restored; December planning targets (2026-12-01)

**APPROVED AS MANUAL PROVIDER SELECTION AND PLANNING TARGETS. NOT PRODUCTION AUTHORITY.** Campaign `DORY-DECEMBER-ACCELERATION-CAMPAIGN-01-V1` restores Cursor as the preferred primary manual engineering provider. Codex remains the secondary manual provider and is not a qualified DORY worker. The production path remains Founder → Atlas → DORY → Cursor → DORY → Atlas/Founder, including the existing `CURSOR/READY` contract.

Accelerated planning targets are December 5–7, 2026, for the automated efficiency loop, or earlier only if qualification permits; December 14 as the secondary target; and a return to active Donum Dei development before December 31. These dates do not bypass a qualification gate, release STOP, publish READY or AUTO-READY, or approve a master roadmap. Approved roadmap version remains `NONE`.

Also retained: the Breadmaker single-invocation workflow, independent artifact verification, separate retrieval of `atlas/manual-results`, task-last reporting, and protected WIP. The immediate pilot task remains Founder-operated Gate C.3.4 R2 guest validation. R2 artifacts stay unmodified. No VM power change, live firewall application, Seagate reconnection, backup, broker access, or DORY control publication follows from this entry.

This entry supersedes only the 2026-11-24 manual-provider preference for Codex. The 2026-11-24 adoption record remains historical evidence. Durable campaign record: [December 1 acceleration campaign](../../reports/engineering-continuity/2026-12-01/DORY-DECEMBER-ACCELERATION-CAMPAIGN-01.md).

### Founder direction — continuous recovery, reconstruction, architecture and handshake maintenance (2026-11-26)

**APPROVED AS DOCUMENTATION AND MILESTONE CLOSURE DIRECTION ONLY.** Founder direction (2026-11-26): on every handshake and significant engineering change maintain four continuous obligations: comprehensive recovery documentation, enhanced as-built versus target architecture and design rationale, clean reconstruction from scratch with qualification evidence, and continuous handshake enhancement. Retrieve the current checkpoint and session index first; capture evidence during work, reconcile and publish at session close; never substitute chat memory for canonical evidence or grant execution authority. Before Gate D, close Gate C, reconcile the existing local RECOVERY.md, complete reconstruction and architecture documentation, expand and verify the backup manifest, then perform a separately authorized incremental checkpoint and targeted restoration. Preserve local divergent WIP; avoid duplicate authority. Independent-machine recovery remains open. See [installation checkpoint](../../reports/session-handoffs/2026-11-26/ATLAS-DORY-PILOT-INSTALLATION-CHECKPOINT.md). No change to approved master roadmap version NONE; no permission to clear STOP, attach uplinks, run production or perform backup without applicable authorization.

### Founder operating selection — Codex is the current manual engineering agent (2026-11-24)

**APPROVED AS MANUAL ENGINEERING TOOL PREFERENCE AND HANDSHAKE CONTINUITY, NOT PRODUCTION DORY WORKER REPLACEMENT.** While Cursor usage is constrained, use Codex in VS Code as the preferred **manually assigned engineering agent** for bounded, authorized investigations and later separately approved source changes. Atlas remains architect/reviewer; DORY remains orchestrator. The deployed DORY control path still invokes Cursor, its canonical `CURSOR/READY` envelope and independent terminal acceptance; Codex is **not yet qualified or activated** as a DORY worker. New Atlas handshake sessions must read the [canonical handshake](../EFFICIENCY-LOOP-HANDSHAKE.md), its [manifest](../../handshake/efficiency-loop-handshake.json), the [Codex adoption case](../provider-adoption/CODEX-ADOPTION-EXPERIENCE-2026-11-24.md) and [provider onboarding runbook](../provider-adoption/AI-PROVIDER-ONBOARDING-RUNBOOK-V1.md), and distinguish live verified GitHub/runtime status from worker-reported Codex results. Codex reported `AGENTS.md` global reporting persistence and a disposable **read-only** DORY 636→637 source readiness review `PASS WITH CONDITIONS`; no production authorization, STOP change, publisher/runner start, broker action, roadmap ratification, or Codex adapter activation follows. Proposed next engineering gate: separately authorized disposable commissioning qualification, followed by independently reviewed Founder approval for one automated task through the existing Cursor path.


### Founder direction — record AI-provider adoption as reusable engineering experience (2026-11-24)

**APPROVED FOR DOCUMENTATION AND CONTINUOUS EVIDENCE CAPTURE ONLY.** The Founder requires Atlas to document each meaningful step of onboarding Codex—including installation/permissions, unexpected environment observations, Git alignment, role handshake, reporting conventions, discrepancies, qualifications and safety conclusions—as a reusable precedent for introducing future AI suppliers and coding agents. Use the [Provider Onboarding Runbook](../provider-adoption/AI-PROVIDER-ONBOARDING-RUNBOOK-V1.md) and dated [Codex Adoption Experience](../provider-adoption/CODEX-ADOPTION-EXPERIENCE-2026-11-24.md). Classify independently verified evidence separately from Founder and worker reports. Preserve failures and unverified gates. No code deployment, provider contract purchase, DORY worker substitution, STOP/READY changes, unattended execution or change to the master roadmap is authorized. The current critical path remains **one completed supervised DORY task**.


### Founder architectural direction — AI organization and provider independence (2026-11-24)

**RECORDED AS TARGET ARCHITECTURE / DOCUMENTATION ONLY.** The Founder and Atlas aligned on a vendor-independent AI engineering organization: distinguish permanent positions (Founder, Atlas, DORY, worker, verification and knowledge) from externally contracted capabilities and interchangeable providers. DORY retains execution and acceptance authority; provider-specific implementation belongs behind qualified worker adapters. Record minimum service capabilities and phased portability/isolation requirements in [AI Organization and Provider Contracts — Architecture V1](../architecture/AI-ORGANIZATION-AND-PROVIDER-CONTRACTS-V1.md). **Immediate critical path remains one complete, separately authorized automated DORY task.** No new provider purchase, alternative worker activation, STOP release, READY, source changes, product/broker actions, or change to approved master roadmap version `NONE` is authorized by this entry.



### Founder architecture decision — PLAN / FOCUS / EXECUTE / REVIEW (2026-11-22)

**APPROVED AS TARGET DESIGN, NOT AS EXECUTION AUTHORITY.** Following an independent review of DORY's existing campaign continuation and safety architecture, the Founder adopted PLAN → FOCUS → EXECUTE → REVIEW: plan bounded engineering outcomes; approve a finite Focus contract; let DORY publish and supervise multiple *individually validated, in-scope* tasks through the existing atomic mailbox; then independently review results with Atlas. Reuse current selector, progress ledger, publisher, STOP and learning mechanisms; qualify them before generalizing. No new orchestration engine, unrestricted self-improvement, automatic STOP release or blanket unattended-mutating permission. Significant workflow improvements may precede Donum development **only when their expected, risk-adjusted benefit is justified**, with explicit stop/return criteria. The immediate critical path remains sequence 634 acknowledgement invariant correction before any supervised 635 attempt.

Full architecture assessment, as-built gaps, security caveat and staged exit criteria: [existing Atlas engineering continuity plan](../../planning/ATLAS-DORY-EVIDENCE-FIRST-ENGINEERING-CONTINUITY-2026-11-22.md), section 11. No master roadmap version change; `NONE` remains the approved roadmap value until separately ratified. This decision cannot authorize READY, AUTO-READY, STOP release, publication, product/broker work, or changes to existing safety gates.

### Founder decision — Prompt engineering knowledge and Atlas expert partnership (2026-11-22)

**APPROVED AS OPERATING DIRECTION / DOCUMENTATION.** The Founder wants a living, evidence-driven prompt-engineering knowledge base that Atlas consults when creating Cursor tasks, using tested recipes and current task context to exploit available AI capabilities efficiently. The Founder also directs Atlas to act with a **world-class AI systems engineering standard** and **co-founder-level thought-partnership, initiative, and independent judgment**. “Full trust,” “all green lights,” and “high-level clearance” express confidence and desired autonomy, **not literal delegation of unlimited operational authority or Founder identity**. Specific DORY task/campaign authorization and STOP, publisher, allowed-path, product, credential, broker, and safety boundaries remain mandatory.

Canonical reference: [Atlas Prompt Engineering Knowledge Base](../prompt-engineering/ATLAS-PROMPT-ENGINEERING-KNOWLEDGE-BASE.md); automatically retrieved via existing [Atlas handshake](../EFFICIENCY-LOOP-HANDSHAKE.md). No new data service or execution approval follows from this decision. Implementation and operational changes remain separately authorized.

### Founder decision — Atlas knows and uses DORY/GitHub operational capabilities (2026-11-22)

**APPROVED AS STANDING WORKFLOW AND HANDSHAKE RECOVERY RULE.** Every Atlas handshake must recover the *capabilities*, *autonomy boundaries* and *operational procedures* of DORY, not only architecture/state. When Founder requests `status`, Atlas independently checks fresh GitHub control and manual-result evidence (and local runner evidence if accessible), reviews outcomes, flags uncertainties, and recommends the smallest next action. When Founder says `send it`, Atlas should use the **existing DORY Atlas publication-request transport** through available GitHub write tools for an **explicitly approved, fully eligible task**, rather than default to manual copy/paste. Atlas verifies request submission separately from actual DORY atomic READY publication and worker completion. The Founder also approves use of connected GitHub read/search/review and **bounded, approved write/branch operations**, with verification. Atlas must check currently available tool permissions, not claim constant unrestricted access.

**No execution-authority expansion:** GitHub write capability is not DORY publication; status is read-only; STOP/SYNC_STOP, runner ownership, exact scope/allowed paths, approved production changes, protected WIP, and LIVE/PAPER/broker restrictions remain mandatory. This decision does not authorize pending sequence 634 production correction/publication, STOP release, runner restart, sequence 635, or broker work. Canonical operational reminder: [Atlas handshake — Operational capabilities](../EFFICIENCY-LOOP-HANDSHAKE.md). DORY as-built contract: [DORY current architecture](https://github.com/eejonathangomez/dory-loop-control/blob/main/docs/DORY_CURRENT_ARCHITECTURE.md).

### Founder decision — Engineering inventory, skill discovery and Atlas End Session (2026-11-22)

**APPROVED FOR ATLAS PLANNING DOCUMENTATION.** Preserve an index of current GitHub branches and their purposes, DORY/Donum/Family/Atlas repository roles, Cursor skills and invocation procedures, the Founder-reported Tailscale/Bitwarden/Backblaze tools, Restic/Seagate backup history, Hyper-V `DORY-Recovery-Test` VM and the actual working methods. On each handshake Atlas should recover **key concepts and where to find current facts**, not freeze a stale list of remote/local branch heads or assume a named service is healthy. Relevant sources: [Environment & Repository Map](../engineering-inventory/ENVIRONMENT-AND-REPOSITORY-MAP.md) and [Cursor & Atlas Skills Catalog](../engineering-inventory/CURSOR-SKILLS-CATALOG.md).

**APPROVED SKILL DESIGN / bounded docs execution on invocation:** The canonical `Atlas, End Session` skill at [Atlas End Session](../skills/atlas-end-session/SKILL.md) captures a dated, evidence-classified session handoff under `reports/session-handoffs/YYYY-MM-DD/`, updates `reports/session-handoffs/LATEST.md`, and makes only necessary Founder-approved changes to canonical Atlas planning documents. `Atlas, Create Skill: <workflow>` may define another GitHub-retrievable skill after inspecting existing procedures, with optional Cursor adapter, verified commit/read-back. **A skill creation is not skill execution.** Do not claim native ChatGPT custom-skill installation.

**Authority remains bounded:** No GitHub planning memo, branch directory, skill, session-handoff pointer, or new tooling name grants DORY READY, STOP release, local process control, credential access, offsite-restore qualification, product/broker mutations or blanket write access to production repos. Distinguish Founder-reported setup from verified current runtime and backups.

## Founder decisions recorded 2026-11-22 — current operating direction

The Founder approved: (1) evidence-first retrieval, context engineering and production-grade RAG principles as the daily target standard; (2) outcome-based Small / Standard / Campaign task contracts with independent verification, explicit authorization and bounded worker autonomy; (3) prioritizing substantial workflow improvements ahead of full Donum feature work when measured, risk-adjusted gains justify the cost; and (4) preserving the existing Founder → Atlas → DORY → Cursor → DORY → Atlas/Founder loop and all safety gates. **These decisions authorize architectural direction and planning, not production mutation, STOP release, READY, general AUTO-READY, broker activity, or a new approved master product roadmap.**

The current engineering continuity, evidence classification, recovery chronology, progression defect and next proposed task are recorded in [the consolidated 2026-11-22 plan](../../planning/ATLAS-DORY-EVIDENCE-FIRST-ENGINEERING-CONTINUITY-2026-11-22.md). Read it and independently reverify current state before execution. Current outstanding proposal: qualify the sequence 634 terminal-acknowledgement correction while STOP stays asserted; production correction requires separate authorization.


No decision-register file existed in DonumDei-Atlas. This index is the retrieval record for decisions that Phase 1 must preserve.

It is not execution authority. It does not grant READY. It does not replace the document that owns a decision.

| Owned by | Document |
| --- | --- |
| Recovery contract | `docs/EFFICIENCY-LOOP-HANDSHAKE.md` |
| Permanent partnership principles | `DORY_LOOP_CONTROL/atlas/handshake/founder-atlas-partnership-and-challenge-2026-11-05.md` |
| Historical operating checkpoint | `DORY_LOOP_CONTROL/atlas/README.md` |
| Draft continuity handshake | `DORY_LOOP_CONTROL/atlas/handshake/handshake.v0-draft.json`, status DRAFT |
| Knowledge phases | `ROADMAP.md` |

A later decision supersedes an earlier row only when this register says so. Chat memory does not.

## Decisions retained by Phase 1

Provenance for every row below: Founder task `ATLAS PERSISTENT PLANNING AND HANDSHAKE IMPLEMENTATION — PHASE 1`, 2026-11-15.

| Id | Decision | Rationale | Affects | Supersedes |
| --- | --- | --- | --- | --- |
| `FD-2026-11-15-01` | The collaboration order remains Founder → Atlas → DORY → Cursor → DORY → Atlas/Founder | The existing handshake already states this order. Phase 1 retains it | Handshake retrieval | None |
| `FD-2026-11-15-02` | DORY execution still requires the existing publication path and safety authorization | Phase 1 must not expand execution authority | Any proposed task | None |
| `FD-2026-11-15-03` | Disaster recovery retains three workstreams and the seven-step sequence | The sequence already existed. This task says to keep it. The procedure file remains the procedure | Recovery milestone | None. It does not replace `docs/RECOVERY.md` in the preparation package |
| `FD-2026-11-15-04` | Family Kanban recovery includes source code and development history. It excludes live board data, session history, and the ticket ledger | The Founder stated this exclusion in the Phase 1 task | Recovery scope for Family Kanban | The open question of whether the live board was still required |
| `FD-2026-11-15-05` | DORY production hardening stays separate from disaster recovery | A control-plane change must not reorder recovery, and recovery must not advance control `main` | Both workstreams | None |
| `FD-2026-11-15-06` | A proposed enhancement does not interrupt active work without approval | Planning records are not tasks | `planning/` and branch `atlas/planning` | None |
| `FD-2026-11-15-07` | Approved operating-roadmap version remains `NONE` | Phase 1 creates the retrieval record and does not approve a master roadmap | `docs/CURRENT-OPERATING-ROADMAP.md` | None |

## Not decided here

| Item | Status | Missing source |
| --- | --- | --- |
| Approved roadmap version other than `NONE` | NOT APPROVED | Founder decision not yet recorded |
| Current product milestone | `UNKNOWN` | No approved version names one |
| Push of Atlas `0a4a825` | NOT AUTHORIZED | Separate Founder decision |
| Advancing control `main` to `05744c4b` | NOT AUTHORIZED | Separate Founder decision |
| A six-phase DORY roadmap known only from chat | `UNKNOWN` | No local authoritative file |
| Ratification of `handshake.v0-draft.json` | Remains DRAFT | Existing ratification path |


### Founder decision — provider-neutral alignment and knowledge continuity (2026-11-24)

Approved: improve shared Atlas knowledge freshness, scoped blocker handling, safe engineering initiative and durable evidence; preserve existing Cursor usage, skills, instructions and production DORY/Cursor contracts unchanged. Approved bounded clean local Atlas planning fast-forward and separately isolated worker-free sequence-637 negative Sync-Pull qualification; no production mutation, STOP release, READY publication, runner/worker launch, broker action, adapter replacement or roadmap ratification. Codex remains manual only. See adoption case for evidence and remaining gates.


### Founder decision — standing manual evidence transfer and historical reuse (2026-11-24)

APPROVED, with per-use conditions in the canonical handshake. Founder authorized restoration and standing evidence-only workflow for Cursor and Codex, with activation after Atlas review. Evidence commit 98c08495674d4f62ef83919292e3e4e7ea51eb0c verified for branch ancestry, changed paths, pointer, manifest and decisive source/runtime retrieval; full independent byte sweep incomplete and restored publisher source remains local. Pin E38D4FDC601221C5C1B188B5D0EF988F772B69137F622D7113D9CAB6E590EE3E; no installation or deployment authority. Founder also approved retrieving and reusing accumulated provider-independent engineering experience within existing assignments, and deferred benchmarking and new provider projects. No production authority or roadmap ratification follows. Continue current DORY qualification and return to Donum.


### Founder decision — recovery maintenance and provider efficiency (2026-11-24)

APPROVED: reuse existing recovery mechanisms for a bounded checkpoint refresh; a screened one-run manifest copy may cover confirmed recent engineering omissions, retaining existing exclusions and credential protections. No permanent manifest change or recovery redevelopment. Fresh Family Kanban export waived for this refresh only, preserving historical coverage; live data freshness unverified. Do not redesign functioning mechanisms for Codex; if session authentication/access blocks completion, use established Founder/Cursor procedure when available. Restricted worker egress deferred until recovery refresh. Offline Sandbox qualification accepted with conditions; no real provider invocation or production commissioning authorized. See [session handoff](../../reports/session-handoffs/2026-11-24/ATLAS-SESSION-DORY-CODEX-RECOVERY-CHECKPOINT.md). No roadmap ratification.


### Founder authorization — bounded offline gateway installation (2026-11-26)

Explicitly approved 15 new packages and four dependency upgrades from the authenticated local bundle, zero removals, no general upgrade, no external network or service activation. Installation executed and accepted within observed scope; authority consumed. Founder requested stop at safe Gate B.5 boundary and preserve handshake/context. Gate C and recovery refresh remain separate; no new authorization or roadmap ratification. Evidence and reusable procedure: [offline installation closeout](../../reports/session-handoffs/2026-11-26/ATLAS-SESSION-DORY-OFFLINE-INSTALLATION-CLOSEOUT.md).
