---
cursor:
  subagentId: "bc-93c680c7-8f40-5e59-8d81-fb90db1fcfd6"
---

# Package C Voice tip switch + blank-after-speak diagnosis

**PT:** 2026-12-12 ~10:04 America/Los_Angeles  
**STOP ASSERTED · NO MERGE · broker off · PAPER-only**

## Verdict

Host FE/bridge now run from isolated worktree at Package C lineage. Live Companion subtitle is **voice allowlisted**. Founder’s “Voice works but sees nothing” was a **product gap**: `SpeechRecognition.onend` cleared Listening without updating status when no `onresult` fired, and `lastDecision` sat **below** the scrollable action list (easy to miss). Minimal fix shipped on follow-up branch (stacked PR #23).

## HEAD / health

| Item | Value |
| --- | --- |
| Worktree | `C:\Users\eejon\OneDrive\Desktop\AI_Projects\_worktrees\TradingBot-pkg-c-5592d91b` |
| Package C tip | `5592d91b469b53589c5951aab10368c9623b74fe` |
| Running fix HEAD | `d5ba420cada9ba57a46e8e7c33227e2ad36b67e6` |
| Branch | `cursor/pkg-c-voice-status-visible-cfd6` |
| FE `:3017` | UP |
| Bridge `:4017` | UP · `connected:false` · clientId 17 · expectedEnvironment PAPER |
| Broker | not connected |

## Edge / SpeechRecognition

Playwright (channel=msedge, mic permission granted, fake UI for media):

- `SpeechRecognition` / `webkitSpeechRecognition`: **function** (supported)
- `data-voice-mode`: `allowlisted-stt`
- Subtitle contains **voice allowlisted**

## Mock phrase result (`run founder experience`)

- Transcript: `heard: run founder experience`
- Status: `donum.research.founder_experience.run: DISPATCHED`

## Silent end (no transcript) after fix

- Status: `voice: NO_TRANSCRIPT_ENDED — allow mic in Edge (lock icon → Mic) or speak again`

## Root cause (pre-fix tip `5592d91b`)

In `DonumCompanionMascot.tsx`, `onend` only did `setListening(false)`. If STT ended without `onresult` (common when mic permission unsettled, no speech detected, or recognition aborted quietly), UI returned to **Voice** with **no transcript** and status left at `LISTENING_ALLOWLISTED_ONLY` or blank-looking because the 9px status was under the inventory scroll.

Not a silent total failure on error path: `onerror` already set `voice: ERROR …`. Gap was **no-result end**.

## Map vs unmapped (expected UI)

| Input | Expected |
| --- | --- |
| `run founder experience` | heard + `…founder_experience.run: DISPATCHED` (or authorize reason) |
| Unknown speech | heard + `voice: UNMAPPED_PHRASE` |
| `submit paper order` / connect / merge | heard + `voice: FORBIDDEN_PHRASE_FAIL_CLOSED` |
| Listen end, no audio | `voice: NO_TRANSCRIPT_ENDED…` (post-fix) |

## Media

`media/package-c-voice-tip-switch-2026-12-12/` — screenshots + `FOUNDER-VOICE-NOTE.md` + JSON probes.

## PRs

- Package C draft: https://github.com/eejonathangomez/TradingBot/pull/22 (**NO MERGE**)
- Voice status visibility: https://github.com/eejonathangomez/TradingBot/pull/23 (stacked on #22; **NO MERGE** without Founder)
