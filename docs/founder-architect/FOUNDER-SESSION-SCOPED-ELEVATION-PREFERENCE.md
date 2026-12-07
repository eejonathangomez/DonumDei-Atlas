# Founder Preference — Session-Scoped Elevated Execution

**Status:** Permanent Founder workflow preference  
**Recorded:** 2026-12-06 America/Los_Angeles  
**Authority:** Founder directive during DORY-GATE-D-QUALIFICATION-CAMPAIGN  
**Owner:** DonumDei-Atlas (institutional operating preference)

## Preference (normative)

For engineering campaigns that require Windows administrator operations (Hyper-V, VHD mount, Ext2Fsd, diskpart, guest offline edits):

1. **Consolidate elevation once per campaign session** wherever technically supported.
2. **Reuse one reviewed elevated broker / process** for all in-scope routine host/guest operations.
3. **Do not launch a separate elevated PowerShell / UAC prompt for every individual command.**
4. Use **explicit parameters**, **non-interactive** execution, and **bounded timeouts** on every elev job.
5. Request **additional Founder authorization only** for operations outside the approved campaign scope.
6. Preserve **STOP**, **AUTO-READY NO**, isolation, integrity, and rollback requirements.
7. **Do not disable Windows UAC.**
8. **Do not grant unrestricted permanent administrator privileges** to Cursor, agents, or the user session.
9. **Release elevated privileges and clear temporary credentials / broker state** when the campaign terminates.

Standing efficiency target remains `FOUNDER_MANUAL_COMMAND_COUNT=0` for routine operations; UAC approvals should be **batched**, not eliminated by weakening OS policy.

## What Cursor can and cannot do today

| Mechanism | Applicability to Gate D / Hyper-V host ops | Recommendation |
|-----------|--------------------------------------------|----------------|
| Cursor **Agents → Approvals & Execution** (Auto-review / Allowlist / Run Everything) | Controls **agent shell / MCP approval**, not Windows UAC elevation | Keep Auto-review or a tight Allowlist for non-elevated shells. Do **not** use Run Everything as a substitute for elevation discipline. |
| Cursor **sandbox** | Blocks privileged host ops; cannot replace admin for Hyper-V/VHD | Expect privileged work to leave the sandbox; route it through the elev broker. |
| **Cloud Agent VM** auto-run | Isolated VM identity — **does not** elevate the Founder’s Windows host | Irrelevant to local Hyper-V Pilot ops on the Founder machine / self-hosted worker. |
| **Run entire Cursor as Administrator** | Terminals inherit admin; broad permanent blast radius | **Not recommended** as standing practice. Violates preference #8 if made permanent. Session-temporary only if Founder explicitly chooses it for a short local IDE session. |
| **Third-party admin MCP** (per-command UAC) | Still one UAC per call unless wrapped | Prefer campaign broker over per-command MCP elevation. |
| **Campaign elev broker** (inbox/done job queue, single `RunAs`) | Matches this preference on self-hosted Windows | **Recommended default** for DORY Pilot / Gate campaigns. |

### Recommended configuration (Founder machine / self-hosted worker)

1. Cursor Approvals: **Auto-review** (or Allowlist of routine non-elevated commands).  
2. At campaign start: **one** Founder UAC approval for a **session elev broker** whose job allowlist is limited to the campaign’s reviewed scripts.  
3. Agent enqueues bounded `.ps1` jobs; broker executes with timeouts; agent reads evidence from outbox paths.  
4. On campaign end: write `RELEASE`, stop broker, delete temp broker dirs / job scripts, confirm no residual File-Backed Virtual disks.  
5. Never encode passwords, disable UAC, or leave a standing always-on elevated Cursor process.

## Operational pattern (DORY)

```text
[Founder UAC once] → elev-session-broker (READY)
        ↑ enqueue job.ps1 (explicit, non-interactive, timeout)
        ↓ done/failed + logs + evidence JSON
[Agent non-elev] → inventory / RCA / reports / git
[Campaign end] → RELEASE → broker STOPPED → privileges released
```

## Out of scope

- Disabling UAC or Windows integrity controls  
- Permanent “Cursor always admin”  
- Broader network, broker, merge, or STOP-clear authority  
- Silent LIVE retries after a failed Gate attempt  

## Related

- Efficiency Standard: `FOUNDER_MANUAL_COMMAND_COUNT=0`  
- Gate D campaign elev session path (runtime): `%TEMP%\dory-gate-d-elev-session\`  
- This preference applies to future Atlas/DORY engineering campaigns unless Founder supersedes it in the decision register.
