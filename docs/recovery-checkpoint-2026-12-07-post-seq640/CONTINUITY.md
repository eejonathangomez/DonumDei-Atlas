# Continuity note — post seq 640 final recovery checkpoint

## What changed since C.3.5 milestone checkpoint (PR #5)

1. Efficiency Loop mailbox recovery through supervised RO **640** (auth + watchdog bind integrated).
2. Harness continuity: ArgumentList watchdog launch; qualified API-key smoke; no undrained runner redirect.
3. Handshake / reporting docs advanced on PR stack `#6` / `#7` (elevation preference; Breadmaker handshake; reporting standard).
4. Historical 636 COMPLETE and 637–639 BLOCKED preserved; tip includes ACCEPTANCE SUPERVISED 640.

## Architectural principles (permanent)

Provider-independent adapters; recover before reinventing; integrated lifecycle qualification; auth preflight in real spawn context; minimum Founder intervention; fail-closed authentic provenance; generational continuity (no tip rewrite / no prune of prior DR snapshots).

## Permanent handshake pack (recorded this checkpoint)

Fresh-session recoverability required for: execution visibility V1; credential efficiency + Canonical BW V1; MANUAL=0; recovery by default; MOCKED/VERIFIED LIVE/REPORTED/HISTORICAL/UNKNOWN; Founder→Atlas→DORY→Cursor primary / Codex secondary; mandatory consolidated ATLAS ENGINEERING EXECUTION REPORT. See FOUNDER-DECISION-REGISTER 2026-12-07 entry and Efficiency Loop Handshake §4b.

## Next after this checkpoint

- Task card: `DORY-DONUM-DEI-RESUMPTION-POST-SEQ640-V1` (product mutations require a **new** Founder LIVE card).
- Do not begin Trading Platform mutations under backup auth.
