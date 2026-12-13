# ATLAS MANUAL CURSOR TASK — CERTIFICATE-LOGO-REPRODUCTION-QUAL-V1

**Founder objective:** independently recreate the approved First Official Logo Creation certificate, compare the recreated result one-to-one against the approved original, and qualify the reusable certificate renderer before attempting any other certificate.

## Authority and fences

- Mode: MANUAL / LOCAL OFFLINE QUALIFICATION, certificate archive only.
- STOP ASSERTED; AUTO-READY NO; MERGE NO; MAILBOX NO; HOST APPLY NO; BROKER NO; LIVE NO. DORY seq 664 closed-through at planning. Recheck control state and local workspace before work. Do not modify TradingBot, DORY control, existing approved artwork, registry, fingerprints, skill, or archive during this execution. No commit/push/publication of output without separate Founder authorization. The handoff is documentation, not execution authority outside this scope.
- Expected archive baseline: DonumDei-Atlas branch `cursor/ws8-institutional-milestone-archive-400f`, parent tip `c865f386f0cb044f77f35275f318593def4a420d` (this task's documentation commit is an authorized descendant). Verify branch/HEAD and local WIP; use isolated scratch location or clean worktree rather than disturb WIP. Credentials/dependencies: check all upfront; no broker, VM, elevation, secrets, network installs, or global configuration changes needed. AUTH NOT REQUIRED unless local repository access or approved Python environment is unavailable; report blocker rather than requesting sensitive secrets in chat.
- Execute first logo only. Other certificates remain queued, not authorized.

## Phase 0 — Read-only discovery / preflight

Read `.cursor/skills/milestone-certificate/SKILL.md` and renderer, sample spec, archive standard, selection procedure, official approval record, fingerprints, and approved source. Inspect actual code and tool dependencies (Python + ReportLab + Pillow + PyMuPDF, bundled fonts); identify what is already available. Verify exact approved source and current tip. Stop on mismatches; report local WIP untouched. Use no historical candidate as an alternative source of truth.

## Exact reference for one-to-one comparison

Directory: `docs/institutional-milestones/certificates/2026/2026-12-13_Donum_First-Official-Logo-Adoption/revisions/REV3-OFFICIAL-2026-12-13/`

- `2025-11-03_Donum_Dei_First_Official_Logo_Certificate-OFFICIAL.pdf` SHA-256 `fac313f43d2df61c7cac96e1724972de974b87df951761f2ef82ab77f51a0c8e` (preferred source; 11 × 8.5 in).
- `2025-11-03_Donum_Dei_First_Official_Logo_Certificate-OFFICIAL.png` SHA-256 `636950acea46005dcc258653bbbe5cc5b042ead086fa87be2142a13ea26dfdf0`.
- `print-renditions/2025-11-03_Donum_Dei_First_Official_Logo_Certificate-PRINT-600DPI.png` SHA-256 `18dc4e0abd179e31f121946a4772af8ab8e628e64d3c83744e378c8d296d583d`, 6600 × 5100.
- Official original gold logo: `../../evidence/Donum_Dei_Trading_Official_Gold_Logo.png` from the approval directory, SHA-256 `c9e8eeaec7c9e5f489ba4de72df61d3554dcf6291cde03f870be89d68667d408`. No recoloring, AI regeneration, substitutions, or artificial resolution claims.
- Historical date November 3, 2025; formal adoption December 13, 2026. Copy exact visible text from the OFFICIAL PDF and inspect its rendered image. Preserve all capitalization, punctuation, spacing hierarchy, positions, panel layout, logo placement, signature treatment, seal, background, and frame. No content changes.

## Phase 1 — Independent reproduction

1. Build a local JSON spec from the official reference. Use the actual repository skill and `render_general.py` at 600 DPI, with embedded fonts and exact source logo; generate new CANDIDATE PDF and PNG in scratch. Do not use the reference certificate as a flattened image/background or copy the existing artwork and call it a recreation. All text/rules/layout must come from renderer; only approved original brand assets/crops may be embedded.
2. Extract and compare normalized PDF text including every line, field, date, and labels. Report any changes/omissions. Verify font embedding, page size, physical aspect ratio, exact 6600 × 5100 output, effective logo resolution and safe print margins.
3. Render both PDFs using the same version of PyMuPDF at 600 DPI, RGB, no resizing, identical page geometry. Compare literal raster pixels (SHA-256, unequal pixel count/percentage, mean absolute per-channel error, maximum absolute channel difference; optional SSIM if already available). Make readable same-scale side-by-side montage, overlay, and amplified pixel-difference heatmap; label ORIGINAL and CURSOR RECREATION. Also report exact geometry/typography/layout difference by region (header, title, body, evidence panel, metadata, signature/seal, footer/frame). Attach or provide local paths for the two PDFs/PNGs and the comparison images. Do not downsample to score similarity; smaller previews for human review are permitted.
4. If any visual or text differences remain, report them factually, find their causes, and recommend minimal renderer changes. Do not silently tune the skill in the archive or change the approved original. If helpful, produce one isolated scratch-only corrected candidate and compare both results; keep baseline unmodified. If PDF bytes differ due to metadata, that alone need not mean visual difference; distinguish exact file identity, exact raster match, and near match.

## Phase 2 — Founder review gate

Return one task result with:
- preflight and AUTH status; archive HEAD and protected WIP; evidence hashes and renderer version;
- exact text/layout results, page/font/image validation, pixel metrics, side-by-side comparison and difference image;
- verdict `PIXEL-EXACT` only when both rendered images match all pixels and text/print checks pass; `PASS WITH CONDITIONS / NEAR MATCH` if there are visible differences (list each); `FAIL / BLOCKED` if fidelity/preflight not qualified.
- recommendation: if identical, propose promotion of renderer as reproducible template baseline (not new OFFICIAL certificate); otherwise ask Atlas/Founder for a bounded targeted fix. No automated next task. No official promotion, no archive mutation, no merge, no further certificates. STOP stays asserted.

**Next action:** wait for Founder to see and approve the one-to-one comparison; then issue separate bounded task for another certificate.
