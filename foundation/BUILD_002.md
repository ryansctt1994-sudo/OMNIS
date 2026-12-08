# OMNIS Foundation 002 — Epistemic integrity

Use Python 3.11+ and the new CLI; Build 001 is retained as a reference only. **Do not use the Build 001 writer on a migrated v2 database.** Make a backup before migration.

    python -m unittest discover -s foundation -v
    python foundation/ledger_v2.py --db omnis.sqlite3 ingest foundation/example.json
    python foundation/ledger_v2.py --db omnis.sqlite3 reviews
    python foundation/ledger_v2.py --db omnis.sqlite3 events
    python foundation/ledger_v2.py --db omnis.sqlite3 decide 1 resolved reviewer "Checked source and dependent revisions"
    python foundation/ledger_v2.py --db omnis.sqlite3 as-of 2026-12-08T12:00:00Z

For private checkpoint deltas with missing canonical provenance, supply --branch explicitly. External proposals must supply their own provenance. Full historical registry not bundled; do not publish private files.

## Policy final-graph-v2

One transaction per batch; input revisions of the same ID must be consecutive in input order. Exact repeats are no-ops. Every new or revised source triggers review for its reachable current dependents, using the final source and dependent revision. Intermediate revisions are preserved, not separately flagged. One final graph is built per batch. Traversal cost can grow with the number of changed sources; no global linear-time claim.

Review events are append-only through the API. Resolution/dismissal is attached to a specific source and dependent revision; subsequent changes create new obligations. A disposition does not change factual standing. Migrated v1 obligations preserve unknown original timestamps, not invented dates.

Record time is assigned at transaction processing time. The as-of command selects the latest known revision per ID at the cutoff, then optionally filters that revision by its valid-time interval (inclusive start, exclusive end; both unknown excludes it). This is not a full interval-splitting bitemporal database. Clock regressions, multi-writer stress testing, review authorization, migration of arbitrary legacy malformed data, complete JSON Schema enforcement, and performance benchmarking remain open. Direct SQLite access or legacy writers can bypass API guarantees.

## Verification

Local Python 3.13.5: 14 tests passed (5 original, 9 new), including all six permutations of a three-record batch, late arrival, rollback, exact revision review, migration, temporal filtering, and differential reachability checks over two 40-node graphs. Local checkpoint delta smoke test imported 98 actual records. No private checkpoint committed.

No deployed agent federation, external adapter calls, empirical truth guarantee or autonomous learning claims.
