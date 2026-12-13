# First Verified End-to-End Broker-Executed Trade

| Field | Value |
| --- | --- |
| Title | First Verified End-to-End Broker-Executed Trade |
| Date | 2026-10-27 |
| Project / product | Donum Dei Trading Platform |
| Company / brand | Donum Dei Technologies |
| Why it qualifies | First complete verified IBKR PAPER round trip (entry filled, position proven, paired exit filled, account proven flat). Historical record only; not a development reset point; does not authorize further orders. |
| DORY sequence | 362 (`DONUM-DEI-FIRST-PAPER-ROUND-TRIP-V1`) |
| Historical status | Verified historical milestone. Archived into the company archive in DORY sequence 537. |
| Product checkpoint (trade) | `c353473f0609391f715b9cc97a111a141a7faf08` on `stage-2/ux-workflow-001` |
| Donum parked safe point (later; not rewritten here) | `8a973ad0831f3c5a5ae75c7510ad9292c8bd118a` (TASK parent record; this archive does not mutate Donum) |

## Verified technical facts

- Symbol: TSLA
- Environment: IBKR PAPER
- Round trip: BUY 1 MARKET → FILLED → Broker Truth position +1 → SELL 1 MARKET → FILLED → Broker Truth position 0
- Entry fill: $406.02 (broker order 5 / perm 283057215)
- Exit fill: $405.97 (broker order 6 / perm 283057216)
- LIVE transmissions: 0
- Authoritative preservation note (read-only; not edited): Donum worktree `docs/milestones/first-trade/2026-10-27/README.md` under `DonumDei-TradingPlatform-ux-workflow-001`

## Certificate

| Filename | SHA-256 |
| --- | --- |
| `2026-10-27_Donum_Dei_First-Trade_Certificate.png` | `99e98306fee46b0da2b66db621498298d469d66677811c73c3cbb98b217fa870` |

- Source original (left in place): `C:\Users\eejon\Downloads\Donum Dei First Trade Certificate.png`
- Copy method: byte-identical copy into this archive directory
- Search note: At sequence 362 preservation time the binary was absent from the product milestone folder. Workstation re-search for sequence 537 found this official PNG in Downloads; no additional First Trade certificate PDF/PNG variants were located. Original left in Downloads.

## Atlas WS8 provenance (2026-12-12 PT)

- Exact ChatGPT-style filename `Donum Dei First Trade Certificate(3).png`: **MISSING** (dependency BLOCKED for that name).
- Recovered print-ready PNG under `Donum Dei First Trade Certificate.png` (Downloads) — SHA-256 identical to this record.
- Prior company archive copy also present under `AI_Projects/kanban/Donum-Dei-Milestones/` (same SHA).
- No editable template recovered.
