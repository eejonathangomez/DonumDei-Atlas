---
cursor:
  subagentId: "bc-b42d12b4-97c8-5888-b4ef-5835391eb86d"
---

# Runbook note — FOUNDER_MANUAL_COMMAND_COUNT=0

**Permanent operating rule (Founder-authorized 2026-12-03 America/Los_Angeles):**

- `FOUNDER_MANUAL_COMMAND_COUNT=0`
- `FOUNDER_INTERVENTION=AUTHENTICATION_AND_AUTHORIZATION_ONLY`

## Meaning

- Founder authenticates (password) and authorizes work windows.
- Founder must **not** be asked to type or paste guest/host commands, scripts, paths, or hashes.
- Cursor owns delivery, execution, monitoring, evidence, and cleanup after auth.
- If sudo/password is required again: prepare the operation so Founder enters **only** the password.
- Do not weaken auth, isolation, or artifact integrity to automate.

## Install card

See `docs/dory-linux-runner-founder-install-card.md` (AUTH-ONLY).
