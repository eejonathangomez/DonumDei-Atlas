# Current checkpoint

## December 2, 2026 Pacific — C35 live application Phase 1 (await Founder auth of C35-R4)

Campaign tip: [DORY-C35-CONTAINMENT-R2-LIVE-APPLICATION-PHASE1](../reports/engineering-continuity/2026-12-01/DORY-C35-CONTAINMENT-R2-LIVE-APPLICATION-PHASE1.md). Ancestral: C35-R3 fail-closed `eb43398`, C35-R2 `00d2452`, C4 live PASS. This file is evidence. It cannot authorize READY, AUTO-READY, STOP release, live C.3.5, or product execution.

**Infrastructure:** all four VMs Off; DVD empty; host preflight **PASS 11/11** at `2026-12-02T18:01:05-08:00`; local+published STOP.

**Final delivery artifact (authorize before attach):** `preparation/DORY-C35-CONTAINMENT-DELIVERY-R4/DORY-C35-R4-CONTAINMENT-DELIVERY.iso` label `DORYC35R4` sha256 `98115cbcddbf45c96e65b1ec0c647507dad1926a231c79fa9de4ec7b6467c9a5` (159744).

**Founder one-liner (after auth of THIS ISO):**
`mkdir -p /mnt/c35r4 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c35r4 && DORY_C35_LIVE_APPLY=1 bash /mnt/c35r4/RUN.SH`

**Live C4 (preserved):** PASS. Gate C.3.4 companion validate-only closed.

**Phase 2/3:** NOT started. No attach until Founder authorizes the C35-R4 ISO above.

## Historical — C35-R3 fail-closed / C35-R2 qualification

Preserved ISO bytes; superseded as live candidate by C35-R4 Phase 0 corrections.

**Handshake retrieval:** `Atlas, Handshake` reads the canonical handshake, the newest decision-register entry, this top section, `reports/session-handoffs/LATEST.md`, and fresh DORY control plus `atlas/manual-results`. Fresh control evidence outranks this checkpoint.

| Field | State | Value |
| --- | --- | --- |
| Approved roadmap version | VERIFIED | `NONE` |
| DORY control | VERIFIED `2026-12-02 18:01 PST` | `main` `9f4d63025fd32d82eee08ac04fa438a26c0e5c73`. `v2/STOP` is `STOP`. READY/SYNC_STOP/AUTO-READY absent |
| Live automated host preflight | VERIFIED `2026-12-02T18:01:05-08:00 (PST)` | `PASS` 11/11, `authority_grant: none` |
| Gate C.3.4 companion live | VERIFIED PASS | C4 live validate-only; cleanup PASS |
| Gate C.3.5 containment | PREPARED / AWAITING FOUNDER AUTH | C35-R4 ISO fingerprinted; live NOT started |
| Protected product WIP | VERIFIED | `ac676ce9` and `DORY_LOOP_CONTROL` WIP preserved |
| Active Focus | VERIFIED | NO ACTIVE APPROVED FOCUS. AUTO-READY remains NO |
