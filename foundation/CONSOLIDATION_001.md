# Consolidation 001 — hardening and release gates

Review of the cumulative draft through Evidence 006. Baseline: 57 tests passed on Python 3.13.5 / Pydantic 2.13.5. After hardening: 61 tests passed. Run from the repository root after installing foundation/requirements-evidence.txt:

    python -m unittest discover -s foundation -v

## Changes

- Build 001 legacy Ledger refuses migrated schema versions on construction and rechecks under BEGIN IMMEDIATE before put/ingest. LedgerV2 remains the supported migrated writer. The check applies to this version of the legacy API, not old copies of software or arbitrary SQL.
- Stage rejects ordinary UPDATE, DELETE and conflicting INSERT/REPLACE with triggers; ingestion acquires a write transaction before checking identities. Replay and export verify normalized payload digests and identity fields. Existing databases acquire triggers when opened by the updated Stage. Back up private databases before upgrading.
- Journal rejects conflicting inserts explicitly, including INSERT OR REPLACE regardless of recursive trigger settings. Existing journals acquire the new trigger when opened by the updated Journal. This does not authenticate direct inserts, prevent schema tampering, or protect against a whole-file rewrite.
- Four synthetic regression tests cover these changes. Private copies of the existing evidence store and proposal journal were opened with the updated code; all 153 staged payloads and three journal events were checked and the existing Merkle commitment reproduced. Original private files were not changed. No private data, identifiers, manifest, journal head or commitment is included in this commit.

## Remaining gates

1. Resolve exact historical record revisions and recover the missing Evidence 002 implementation. Its reported twenty tests are not included in the 61-test count.
2. Source presence is not scientific verification. Qualify inherited retrieval claims where original retrieval evidence cannot be reproduced; retain the original metadata. No automatic grade promotion.
3. Obtain independent review before adjudication. Authenticate reviewers separately from cryptographic integrity checks; externally anchor commitments only after deliberate release review.
4. Keep canonical records, private evidence staging, review proposals and cryptographic manifests separate. Trusted host authentication, authorization, isolation, resource limits and release approval remain necessary.
5. Establish CI and review the cumulative draft before merge. No autonomous deployment, external timestamp, formal security audit, or full historical reconstruction is claimed.

Treat recursive verification as a bounded, evidence-triggered practice. Pause new subsystem construction until the most important unresolved identity and integration gates are addressed.
