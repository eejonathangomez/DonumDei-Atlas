---
name: milestone-certificate
description: Create, revise, verify, and archive Donum Dei first-achievement certificates using the Founder-approved First Trade (trading milestones) or First Beta Deployment (general milestones) visual format. Use for certificate requests, firsts, mascot or logo adoption, product releases, milestone history, or approving/revising an existing certificate. Preserve exact brand artwork and require Founder approval before OFFICIAL status.
---

# Donum Dei milestone certificate

## Establish scope and authoritative source

1. Work in the DonumDei-Atlas institutional milestone archive, currently `docs/institutional-milestones/` on `cursor/ws8-institutional-milestone-archive-400f`. Inspect current branch/HEAD and worktree, and honor Founder authorization, STOP and NO MERGE; never change unrelated WIP, trading systems, control/mailbox, or production. Do not silently switch or merge branches. Use the verified archive branch or a Founder-authorized successor.
2. Read `standards/MILESTONE-CERTIFICATE-STANDARD.md`, `CERTIFICATE-SELECTION-AND-ARCHIVE.md`, `registry/MILESTONES.md`, and `templates/README.md` under the archive. Check whether the milestone already exists. Follow append-only governance and fingerprinting.
3. Confirm the milestone date and claim from evidence. Separate original event, later approval, and archive date; label any estimated date explicitly and do not invent evidence, fills, broker authorization, or signatures. A candidate may be created for review; leave unverified claims deferred. For a major milestone, obtain Founder approval of actual artwork before OFFICIAL promotion.

## Choose the correct existing format (not a new design)

| Request | Default approved reference |
| --- | --- |
| Trading execution, first automated trade, broker or strategy milestone | `certificates/2026/2026-10-27_Donum_First-Trade/2026-10-27_Donum_Dei_First-Trade_Certificate.png` (ornate square navy/gold, bull, mountains, trading evidence panel). |
| All other achievements, e.g. beta, voice, mascot, logo, engineering delivery | `certificates/2026/2026-10-31_Family_First-Beta-Deployment/Donum_Dei_First_Beta_Certificate.png` (landscape, formal navy/gold frame, parchment, central evidence panel), with recovered print PDF as reference. |

Inspect the reference visually before rendering. Preserve composition, emblem and seal, typography hierarchy, colors, borders, inscriptions, footer, and Founder-approved signature treatment. Change only milestone-specific content and relevant imagery. Do not substitute a new AI-generated design, fabricated signature, generic monogram, or new logo. If an editable master is absent, document that limitation and make a controlled reproduction with a review preview; never overwrite the source or claim pixel-identical output. For trade format use the archived trade PNG as the visual source: preserve approved background decorative artwork, reconstruct only the changing content regions using a deterministic layout and inspect for residual old claims; use an approved editable master if found. Do not claim the general renderer implements the ornate trade template. If a faithful trade layout cannot be rendered, deliver a blocked draft/plan rather than a wrong-style certificate.

## Official artwork and rendering

- Canonical gold logo: `certificates/2026/2026-12-13_Donum_First-Official-Logo-Adoption/evidence/Donum_Dei_Trading_Official_Gold_Logo.png` under archive home; verify SHA-256 `c9e8eeaec7c9e5f489ba4de72df61d3554dcf6291cde03f870be89d68667d408`. It is the Founder-approved original with gold diamond, Saint Benedict medal and Donum Dei Trading wordmark. Keep the Our Lady version as separate heritage art, do not substitute it. Use exact source crops or approved emblem/seal assets, not regenerated approximations.
- For general certificates, use `scripts/render_general.py` with a JSON milestone specification in a scratch output folder. It recreates the general layout used for the approved official-logo certificate (not a recovered editable Beta master). See `references/general-spec.json` for a synthetic example. Start from this, replace verified content, and compare with the Beta reference. Optional approved central image (e.g. mascot) must be independently verified; never distort it.
- Command (from repository root): `python .cursor/skills/milestone-certificate/scripts/render_general.py --spec <path-to-spec.json> --out <scratch-candidate-dir> --repo .` Dependencies: Python 3.10+, ReportLab, Pillow, PyMuPDF. Use an existing approved environment; do not install packages globally or run unapproved network operations. Script writes landscape Letter PDF and 300 dpi PNG to a new directory. Preserve output names with `CANDIDATE`. For installations without the required packages, report the dependency, or use an already-approved local renderer with equivalent checks.
- Inspect the full PNG at useful zoom; check title/date, text spelling, evidence, logo, seal, alignment, footer, legibility, no overflow/clipping, one print page, no prior milestone text. Extract PDF text and compare expected key facts. Verify asset and result hashes. Show the Founder the candidate image and PDF before approval. Never misrepresent a candidate as official.

## Archive publication

1. For requested archival, add a new milestone folder and `milestone.md` with event date, evidence references, official source asset, template, precise claim, candidate status, and SHA-256 of all files. Maintain `FINGERPRINTS.sha256` and append a registry entry. Include PNG and print-ready PDF; do not store transient work or secrets. `scripts/verify_archive.py --repo .` verifies all manifest entries without writing.
2. On explicit Founder approval of actual rendered candidate, archive byte-identical OFFICIAL PNG/PDF copies or references and an approval revision, with date and explicit Founder approval evidence. Update registry append-only; do not alter historical CANDIDATE or OFFICIAL artwork. Corrections are new revisions. Keep original asset byte-identical. Verify SHA-256 and repository tree after authorized publication.
3. Report certificate title/date, chosen template, artifact paths, visual/test outcome, archive status, branch/commit if published, and remaining gaps. Never merge, enable trading, modify DORY STOP, or publish outside authorized archive scope. A skill invocation is not independent execution or publication authority.
