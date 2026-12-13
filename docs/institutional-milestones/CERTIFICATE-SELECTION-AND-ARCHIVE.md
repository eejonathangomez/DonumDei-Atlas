# Certificate selection defaults and archive procedures

**Home:** `docs/institutional-milestones/`  
**Standard:** [`standards/MILESTONE-CERTIFICATE-STANDARD.md`](standards/MILESTONE-CERTIFICATE-STANDARD.md)  
**Governance:** Founder authorization required for OFFICIAL; STOP/NO MERGE does not promote status.

## Selection defaults (what to use)

| Decision | Default |
| --- | --- |
| Visual source of truth | Founder-approved historical certificates (First Trade PNG; corrected Family First Beta PNG/PDF) |
| Emblem / seal | Exact crops from approved reference artwork — never regenerate from memory |
| New ceremonial artwork | Prepare as **CANDIDATE** first; filename includes `-Certificate-CANDIDATE` when status is CANDIDATE |
| Claim boundary | Evidence-backed facts only; separate deferred milestones when completion evidence is absent |
| Editable masters | Prefer recovered `.psd` / `.ai` / `.fig` when present; otherwise document **NONE FOUND** — do not invent |
| Product tips in metadata | Cite verified tips with STOP/NO MERGE when applicable; do not treat tip SHAs as permanent protocol |

## Archive procedures (how to preserve)

1. **Read** the Milestone Certificate Standard and retrieve an approved visual reference.
2. **Assemble evidence** under the milestone folder (`evidence/`); do not invent claims.
3. **Generate CANDIDATE** PNG/PDF when authorized; keep historical OFFICIAL binaries untouched.
4. **Fingerprint** every archived file into `FINGERPRINTS.sha256` (SHA-256).
5. **Register** an append-only entry in `registry/MILESTONES.md` (corrections = new revision lines, not silent rewrites).
6. **Cross-link** campaign / Agent Store provenance by path + tip SHA; do not duplicate external masters into Atlas unless Founder directs.
7. **Promote to OFFICIAL** only after explicit Founder approval — create a revision entry; **never overwrite** the prior CANDIDATE or OFFICIAL original.
8. **Preserve** Founder-approved artworks byte-identical; redesign/replacement requires separate Founder authorization.

## Status vocabulary

| Status | Meaning |
| --- | --- |
| CANDIDATE | Artwork prepared; awaiting Founder OFFICIAL / APPROVED |
| OFFICIAL / APPROVED | Founder-approved immutable original |
| DEFERRED / NOT ISSUED | Milestone evaluated; certificate not produced (missing evidence or authorization) |
| BLOCKED | Dependency missing (e.g. exact filename not recovered) |

## Related

- Registry: [`registry/MILESTONES.md`](registry/MILESTONES.md)
- Fingerprints: [`FINGERPRINTS.sha256`](FINGERPRINTS.sha256)
- Detective Donum mascot (Companion UI — not certificate artwork): [`../design/detective-donum/CANONICAL-REFERENCE.md`](../design/detective-donum/CANONICAL-REFERENCE.md)
