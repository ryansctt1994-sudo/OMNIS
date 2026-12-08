# CHRONICLE 001 — ledger mutation guards and snapshot verification

Draft engineering increment; based on foundation commit 61879b9a026017372bd2e5c4c5caa50885b4c67c.

## Scope
Protect historical rows in records, reviews, imports and review_events, plus a guard-format marker. Persistent triggers reject UPDATE, DELETE and conflicting INSERT, including REPLACE with recursive triggers disabled, using known unique keys and rowid. Existing application append/revision and migration paths remain supported. Raw duplicate INSERT OR IGNORE now raises an integrity error rather than silently ignoring the collision; normal API replay remains idempotent.

Initialization serializes schema checks, creation and guard installation. Existing v0 and v2 stores are adopted on first open; v0 to v2 migration also guards the new review_events table. A marked store with missing or altered CHRONICLE triggers fails its guard check. Adoption is not authentication of pre-existing history. Older v0 writers may refuse the added marker table; no downgrade guarantee. Back up and independently verify existing stores before adoption.

## Snapshot API
`chronicle.snapshot(path)` returns a SHA-256 digest of an explicit read-only SQLite snapshot, binding typed logical row contents in the protected tables, including stored record text, timestamps, import bytes and review decisions. Import payload digests are checked during snapshot generation. Independently retain the digest and use `chronicle.verify_snapshot(path, expected)` to compare an exact snapshot. An ordinary append or schema migration also changes the digest. This is not a prefix-consistency proof, signature, trusted timestamp, backup or recovery mechanism. Do not treat an untrusted supplied digest as authority. No external anchoring service is implemented.

## Limits
Ordinary SQL guards are not a security boundary against privileged writers, schema changes, disabling triggers or whole-file replacement. A writer who removes the marker and all guards may cause re-adoption. Guard checks are performed on opening and snapshot generation, not on every statement. Direct new-row insertion is not authenticated; logical record validity, schema attestation and hostile DDL are outside this increment. The duplicate check is tied to the known schema; raw unusual rowids and conflicting inserts can be rejected conservatively. The snapshot is not a commitment to unrelated database objects or physical file bytes. Do not infer that an intact snapshot establishes truth, independent provenance or prior authenticity.

## Evidence
Python 3.13.5, SQLite 3.46.1, disposable synthetic databases: nine new unittest methods passed, zero skipped or failed, including legacy migration, v2 conflicts, atomicity, temporal behavior, concurrent first open, exact snapshot comparison, privileged rewrite detection with a retained digest, missing guard refusal and import corruption detection. Full existing suite not executed locally; CI and independent review required. No production database touched. No dependencies, live API, or network service added.

Next gates: integrated regression, older v2 fixture and schema compatibility review, performance measurement, independently retained prefix commitments and governed recovery. No automatic merge.
