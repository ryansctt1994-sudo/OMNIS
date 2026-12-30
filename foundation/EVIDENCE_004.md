# Evidence 004 — Recursive verification and review proposals

## Evidence constitution (adopted as design requirements, not proof of implementation)

OEI-001 Evidence is not interpretation.
OEI-002 Interpretation is not verification.
OEI-003 Verification is not publication authority.
OEI-004 Historical judgments must remain recoverable.
OEI-005 Corrections are themselves falsifiable propositions.
OEI-006 Independent sources must be distinguished from derivative sources.
OEI-007 Unresolved identity prevents authoritative promotion.
OEI-008 Contradictory evidence must remain visible.
OEI-009 Every authoritative revision must retain its provenance.
OEI-010 Learning must not silently rewrite historical evidence.
OEI-011 Review authority does not imply epistemic infallibility.
OEI-012 Missing historical evidence must remain explicitly unknown.

Recursive verification: every epistemic judgment remains open to subsequent evidence-based examination, regardless of originating authority. No automated endless re-audit loop is required; reopen when material evidence or a justified challenge arises.

## Executable scope

reaudit.Journal opens an Evidence 001 staging database read-only and writes a separate local proposal journal. Each proposal binds to the staged correction identity, subject and normalized payload digest. Exact historical revision binding is not implemented and must remain null. The API allows only recommendations to reconsider, retain pending, or narrow scope. No grade, adjudication, canonical write or publication operation is offered. Replays are idempotent, changed content under an existing proposal ID is rejected, and SQLite triggers block ordinary UPDATE and DELETE operations.

The journal links event digests and accepts an optional expected head for integrity checking. Keep any expected head in a separately trusted location. A party who can rewrite the database can also rewrite its entire chain; local hashing and triggers are not signatures, external anchoring or a security boundary. Actor names are reported strings, not authenticated identities. Source locators and observations are supplied by the host, not independently validated by this code. The staging database must be a trusted immutable input during processing. Candidate snapshots are not exact revision bindings. Raw source byte preservation, review appeals, authenticated adjudication, and independent publication approval remain future work.

## Verification

Run from repository root: python -m unittest discover -s foundation -v (install the optional Evidence 001 Pydantic dependency first). Six new synthetic tests and the 38 earlier available tests passed together locally with Python 3.13.5. Evidence 002's separately reported suite was not available and is not counted. No private data, journal heads, source excerpts, or corpus paths are included in this commit. Private review and learning proposals remain local and pending adjudication.
