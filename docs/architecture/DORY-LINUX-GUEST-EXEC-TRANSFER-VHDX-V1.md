# DORY Linux Guest Execution — Transfer VHDX Architecture V1

**Status:** Candidate institutional architecture (non-authorizing).  
**Recorded:** 2026-12-02 America/Los_Angeles  
**Related QUAL:** Project-store report `dory-guest-exec-transfer-vhdx-linux-adapt-qual-v1` (DORY recovery drill).  
**Prior RCA:** Guest execution automation RCA V1 (transfer VHDX reuse; PSD unavailable on Linux).

## Problem

Ubuntu Gateway cannot use PowerShell Direct. C35-R4 proved VGA SendKeys/clipboard/basic-session remoting unqualified. File delivery alone is not command execution. Routine ops must not require lengthy Founder typing.

## Role split (permanent)

**The Founder authenticates. Cursor executes. Atlas architects and reviews.**

## Architecture

```text
Host (Cursor, authorized window)
  → build job package (marker + manifest + SHA-256 tree)
  → stage disposable transfer VHDX (never mutate C35-R4 / recovery disks)
  → attach under Founder-authorized procedure
Guest (Ubuntu Gateway)
  → mount allowlisted job volume
  → pinned runner verifies identity + authz pin hash + job digests
  → bounded exec → evidence JSON
Host
  → retrieve evidence (transfer disk after Off, or authorized COM/GSI path)
  → restore Off / empty DVD / preflight / STOP
```

## Channel ranking

1. **PRIMARY:** Transfer-VHDX payload + guest-resident pinned runner (preserves GSI=False).
2. **SECONDARY:** Virtual COM named-pipe TTY (exec/evidence; not a package bus).
3. **ALTERNATE:** GSI + Copy-VMFile only after explicit isolation-policy revise.
4. **REJECT:** VGA keyboard/clipboard; SSH/new listeners; inventing PSD-for-Linux.

## Security invariants

- No password capture, store, or log by automation
- No external network dependency for the guest-exec channel
- No unrestricted privileged service
- No unauthorized GSI enablement
- Dedicated synthetic artifacts for adapt tests
- Fail-closed on identity / authz / path / digest mismatch
- Always label **verified** vs **proposed**

## Qualification posture

Host-side synthetic transfer + inert job harness may run under development authorization without Start-VM. Live Linux qualification of the exact exec mechanism requires separate Founder approval.
