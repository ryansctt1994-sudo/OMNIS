# Evidence re-audit policy (proposed)

Historical audit results are immutable observations, not immunity from scrutiny. A later reader may find supporting content that a prior audit missed or could not access. A negative source observation is scoped to the accessed version and inspection method. It is not proof of absence across all versions.

## Recovery

- Preserve the staging payload and digest. Store recovery proposals separately.
- Record candidate historical section locators and reported correction target fields. Do not infer an exact revision from a section heading or a contiguous identifier range.
- Distinguish hashes of raw source bytes from hashes of connector-extracted text and manually recovered excerpts.
- Retain unresolved mappings; do not grant publication authority to a recovery tool.
- Store each fresh observation with retrieval time, source reference, locator, scoped claim, and access limits. A search excerpt is not a full-document inspection.

## Adversarial correction review

- Reopen the specific source and examine all relevant captions, sections and variants before accepting a claim of missing support.
- Test the correction against the original claim, not just the prior auditor's summary.
- Preserve documentary, empirical and formal verification as distinct rubrics.
- Preserve source-specific variants rather than forcing agreement on all attributes.
- A fresh observation may challenge a pending correction; it may not erase the old assessment or silently award a grade.
- Require independently authorized adjudication and explicit publication approval.
- For public fixtures, use invented subjects and sources; do not disclose private archive content or source locators.

Status: proposed requirements only. No new review authority, historical revision binding, cryptographic journal anchoring, or Evidence 002 runtime integration is implemented by this document.
