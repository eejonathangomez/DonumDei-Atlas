# DORY C.3.4 Execution Final Guard (`DORY-C34-EXECUTION-FINAL-GUARD-V1`)

- **Evaluated:** `2026-12-01 20:10:42 PST` (UTC-8)
- **Baseline:** `d31d40b283c3b803bd651b9c26afc38273da9a64` (`cursor/dory-c34-final-readiness-ffe1`)
- **Review branch:** `cursor/dory-c34-execution-final-guard-ffe1`
- **Authority:** `NONE` (`v2/STOP = STOP`, `AUTO-READY = NO`). Localized isolation RC-propagation fix + behavioral qualification only. No VM mutation, no guest execution, no DORY control write, no PR, no canonical merge.

## Scope closed

Corrected cleanup/`assert_isolated` failure propagation in `preparation/DORY-C34-EXECUTION-WINDOW-R1/`:
1. Explicit RC capture from every isolation assertion and command — never depend exclusively on `set -e`/`set +e`.
2. Verify administrative link-down (`eth0` DOWN) and absence of IPv4/IPv6 addresses (without mistaking MAC colons).
3. Cleanup always attempts safe unmount even when isolation verification fails.
4. Cleanup failures yield explicit nonzero final RC (`3` isolation / `2` unmount); successful cleanup preserves the original validation RC.
5. Failed isolation or unmount is never classified PASS.
6. Behavioral fixtures exercise the real shell (`guest_r2_validate.sh`) — not README string assertions alone.
7. Approved R2 ISO / launcher remain unmodified.

## Fresh readiness (`VERIFIED`)

- Behavioral shell fixtures: `9/9` PASS (`test_guest_r2_validate_behavior.py`).
- Live host preflight: `PASS` exit `0`, `11/11` checks at `2026-12-01T20:10:42-08:00` from isolated worktree script.
- Control: `origin/main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73`, sequence `636` COMPLETE YELLOW, local+published `v2/STOP=STOP`.
- Privilege: Cursor still `High` IL / admin; do **not** grant `Hyper-V Administrators` for read-only checks.

## Next action (not authorized by this file)

Founder-authorized Gate C.3.4 R2 guest validation using the corrected explicit-RC single-invocation procedure in `preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md`. Cursor may perform host preflight / ISO attach / Gateway start / `vmconnect` / DVD restore / final preflight only after explicit Founder authorization. Founder performs guest console login + one compound command + `sudo poweroff`.
