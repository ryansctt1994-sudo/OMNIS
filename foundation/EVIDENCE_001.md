# Evidence staging 001

Optional dependency: pip install -r foundation/requirements-evidence.txt
Run: python -m unittest discover -s foundation -p test_evidence.py -v

The trusted host passes normalized assessment and correction dictionaries to Stage.ingest in a separate private SQLite database. Pydantic v2 rejects extra fields. Identical normalized payloads under the same kind/namespace/ID are idempotent across imports; duplicate identities within a batch are rejected. Changed payloads under that identity are rejected, not replaced. Distinct assessments of different snapshots require distinct IDs.

Historical reported grades can be staged with unknown exact revision or scope. requested_grade is only a proposed submission, not a verified grade. It requires an exact revision, scope, evidence and locators; V5 also requires two distinct references with disjoint declared roots. The gate checks metadata, not actual independence or evidence validity. Model-generated grades are not promoted.

Corrections are pending references, not edits. No canonical ledger access, mapping, resolution lifecycle, full source verification, or automated publication is implemented. Identity syntax is currently nonempty string validation, not registry-specific grammar. Cross-ID semantic duplicates, missing subject resolution, and assessment links are not yet audited. Export preserves normalized payloads, not database event times. Source-document byte preservation is a caller responsibility. The host must enforce privacy, authentication, input limits and isolation. SQLite direct access can bypass the API. Private data must never be committed; public tests use synthetic data only.

Tests: eight new tests ran locally with Pydantic 2.13.5. The earlier suite was not rerun as part of this addition. The optional module does not change the original standard-library ledger.
