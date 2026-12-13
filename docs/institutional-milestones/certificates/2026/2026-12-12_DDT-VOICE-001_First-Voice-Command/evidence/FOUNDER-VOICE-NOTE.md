# Package C Voice tip switch — Founder note

**Captured:** 2026-12-12 ~10:04 America/Los_Angeles (PT)  
**STOP ASSERTED · NO MERGE · broker off · PAPER-only**

## Runtime

| Item | Value |
| --- | --- |
| Worktree | `C:\Users\eejon\OneDrive\Desktop\AI_Projects\_worktrees\TradingBot-pkg-c-5592d91b` |
| Package C tip | `5592d91b469b53589c5951aab10368c9623b74fe` |
| Voice status fix HEAD | `d5ba420cada9ba57a46e8e7c33227e2ad36b67e6` (`cursor/pkg-c-voice-status-visible-cfd6`) |
| FE | `http://127.0.0.1:3017` · UP |
| Bridge | `http://127.0.0.1:4017/health` · UP · `connected:false` · clientId 17 · PAPER |
| Companion subtitle | **voice allowlisted** (not disabled / silent / deferred) |

## What UI should show

| Situation | Transcript strip | Status strip (`lastDecision`) |
| --- | --- | --- |
| Click Voice | — | `voice: LISTENING_ALLOWLISTED_ONLY` · button **Listening…** |
| Mapped: `run founder experience` | `heard: run founder experience` | `donum.research.founder_experience.run: DISPATCHED` (or authorize reason) |
| Unmapped phrase | `heard: …` | `voice: UNMAPPED_PHRASE` |
| Forbidden (submit paper / connect / merge) | `heard: …` | `voice: FORBIDDEN_PHRASE_FAIL_CLOSED` |
| STT ends with no speech / mic blocked without error path | — | `voice: NO_TRANSCRIPT_ENDED — allow mic in Edge (lock icon → Mic) or speak again` |
| Mic denied (error event) | — | `voice: ERROR not-allowed` (or similar) |
| No SpeechRecognition API | — | `voice: STT_UNAVAILABLE_IN_BROWSER` |

## Edge mic steps (if still blank before hard-refresh)

1. Hard-refresh `http://127.0.0.1:3017/founder-workspace?companionPanel=open`
2. Click padlock / site permissions → **Microphone** → Allow for `127.0.0.1`
3. Click **Voice**, wait for **Listening…**, say: `run founder experience`
4. Expect amber status under the Voice button (above the action list)

## Screenshots

- `01-companion-voice-before.png`
- `02-companion-voice-after-run-founder-experience.png`
- `03-companion-voice-silent-end.png`
