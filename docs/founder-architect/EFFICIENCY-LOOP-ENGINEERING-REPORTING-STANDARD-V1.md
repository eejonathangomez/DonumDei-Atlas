# Efficiency Loop — Engineering Reporting Standard V1

**Status:** Founder permanent operating preference (2026-12-06 America/Los_Angeles)  
**Task ID that recorded it:** `DORY-EFFICIENCY-LOOP-HANDOFF-STANDARD-RESTORATION-V1`  
**Canonical handshake home:** [EFFICIENCY-LOOP-HANDSHAKE.md](../EFFICIENCY-LOOP-HANDSHAKE.md)  
**Authority:** Documentation / standing workflow only. Does **not** grant READY, STOP release, AUTO-READY, broker, merge, or LIVE windows.

## Roles (unchanged)

| Role | Responsibility |
|------|----------------|
| Founder | Strategic direction, priorities, authorization |
| Atlas | Architecture, task definition, independent review, next-task recommendation |
| DORY | Orchestration, task delivery, sequence management, result handoff |
| Cursor | Engineering execution, qualification, evidence, reporting (production DORY worker) |
| Codex | Secondary / manual engineering execution provider (when assigned) |

Cursor returns authority to Atlas and the Founder after each completed campaign.

## Mandatory execution lifecycle

For every engineering task:

1. Receive and validate the authorized task.
2. Recover relevant previously qualified work.
3. Execute within the authorized boundaries.
4. Perform qualification and regression testing.
5. Capture durable engineering evidence.
6. Restore the environment and release temporary privileges.
7. Produce the consolidated engineering execution report.
8. Deliver the complete report through the appropriate handoff channel.
9. Return the exact recommended next task for Atlas review.

Creating a report file without delivering the required handoff does **not** constitute full task completion.

## Mandatory reporting contract

Every final execution report must include:

- Exact task ID and sequence, when applicable
- Overall verdict: PASS / FAIL / BLOCKED
- Execution status
- Executive summary
- Actual actions performed
- Offline, mocked and LIVE qualification results, clearly distinguished
- Engineering evidence and artifact fingerprints
- Safety and host restoration status
- STOP and AUTO-READY status
- Founder intervention count
- Remaining blockers and risks
- Recommended next task
- Exact next authorization card, when applicable
- Decisions requiring Atlas review
- Authority returned to Atlas and Founder

### Delivery channels

- **MANUAL mode:** one complete, copy-ready report directly in the final visible chat response.
- **Qualified Efficiency Loop mode:** deliver through the canonical DORY handoff mechanism under its established sequence and publication rules.

Do not substitute artifact links or interim progress messages for the required final report.

## Continuity / anti-regression rules

- Never return obsolete authorization cards as current.
- Verify the latest authoritative checkpoint before starting.
- Distinguish historical evidence from current execution authority.
- Never advance beyond authorized boundaries without the appropriate review.
- Preserve the established Atlas independent-review relationship.
- Do not claim LIVE qualification from mocked or offline evidence alone.
- Ensure the current task ID matches the execution report.

## Relationship to existing handshake

This standard **extends** the existing handshake requirement for one fenced Markdown report from the engineering worker (task ID, result, mode, authority, evidence sections, VERIFIED/REPORTED/HISTORICAL/UNKNOWN labels). It does not replace atomic publication, STOP/READY gates, or Atlas ≠ DORY.

## Historical retrieval hazard (non-executable)

December 4 C35-R4 authorization packages and any chat “copy-control” text that points at them are **historical / non-executable**. Prefer Gate D CLOSED PASS evidence and the current Supervised Efficiency authorization card after 2026-12-06 PT.
