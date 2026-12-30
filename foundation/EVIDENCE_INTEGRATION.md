# External evidence integration — proposed contract

External audit results are evidence about a specified historical source snapshot, not automatic updates to the canonical registry. Keep external identifiers and namespaces intact; do not assume equivalence between different registries. Preserve original records, correction proposals, and audit assessments as separate objects.

## Verification scale

Use a domain-scoped source-support rubric, with explicit rubric identifier and version. Proposed generic adaptation:
- V0: discovery lead.
- V1: relevant source located but not substantively inspected.
- V2: inspected source attests the subject.
- V3: inspected source supports substantial description, with gaps.
- V4: all substantive scoped claims supported by inspected sources.
- V5: V4 plus independent corroboration of central claims.

The scale measures documentary support, not probability of truth, empirical replication, formal proof, or physical existence. Keep source quality, accessibility, cultural authority, evidence type, claim type and uncertainty separate. Do not transfer historical grades to revised claims or infer a final grade from model agreement.

## Required fields for future audit ingestion

External assessment identity; original subject ID and registry namespace; auditor identity as reported; source document reference; assessed snapshot identifier; exact record revision or null if unknown; rubric version; grade; claim scope; evidence locators; limitations; recorded time. Correction proposals additionally require their original proposal ID, target scope, rationale, proposed change, disposition and linked assessment where available. Unknown fields remain unknown. Do not invent source URLs or exact revisions.

## Governance

1. Stage private inputs outside the public repository.
2. Validate unique external assessment IDs and preserve original payload fingerprints when available.
3. Resolve explicit registry mappings only; report unresolved subjects without creating fictional canonical records.
4. Keep historical grades immutable and corrections pending until reviewed. Re-audit corrected claims separately; no silent grade promotion.
5. Treat source access, claim support and independent corroboration as different checks.
6. Preserve variant cultural accounts and restricted-knowledge boundaries.
7. Use synthetic fixtures for public tests. Do not publish private audit records, links, names or source excerpts.
8. Weaver or other orchestrators may propose evidence intake through a trusted host; they do not receive automatic canonical write authority.

## Acceptance criteria for a future implementation

Reject duplicate or malformed assessment IDs; preserve two grades for different snapshots; never promote a correction proposal into a validated claim without a separate review event; retain ambiguous target scope; retain provenance on export and re-import; prevent private payload publication. Test V5 claims for explicit source independence metadata. Do not treat a grade from a different rubric as directly comparable.

Status: design specification only. No external audit importer, registry merge, source revalidation, Weaver runtime integration or new security guarantee is implemented by this document.
