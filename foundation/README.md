# OMNIS Foundation — Build 001

Local-first, standard-library Python 3.10+ prototype for auditable knowledge. No API keys, hosted services, or network access are required.

## Run

From the repository root:

    python -m unittest discover -s foundation -v
    python foundation/omnis.py --db omnis.sqlite3 ingest /path/to/checkpoint_007.json
    python foundation/omnis.py --db omnis.sqlite3 list
    python foundation/omnis.py --db omnis.sqlite3 unresolved
    python foundation/omnis.py --db omnis.sqlite3 syllabus
    python foundation/omnis.py --db omnis.sqlite3 history G191
    python foundation/omnis.py --db omnis.sqlite3 reviews

The importer accepts a JSON list of records or a Genesis checkpoint delta with new_records, external_proposals and experiments. It preserves the source payload and SHA-256, rejects conflicting revisions and does not fabricate records from reported counts. The historical 195-seed registry is not bundled. Private research files remain local.

To add a record or consecutive revision, use the put command with a JSON object. Required fields: id, title, provenance.branch, and standing or status. revision defaults to 1. Typed relations use objects with type and target. Only depends_on and derived_from propagate review obligations. Related, extends and symbolic links do not imply causal or logical dependency.

A review flag is not a retraction. The prototype preserves previous revisions and never automatically promotes a proposition to validated. The queue is an audit log; review resolution, adjudication, robust temporal queries, full JSON Schema enforcement and multi-writer concurrency are not yet implemented.

## Architectural ownership

- Chronicle: append-only revision history and source payload fingerprints.
- Logos: structural checks and dependency review obligations; not an empirical truth oracle.
- Mēnē-9: Living Syllabus retrieval (LS identifiers).
- Chronos: original valid-time metadata is retained; full temporal query support is future work.
- Federation: namespaced IDs, branch provenance and reviewed Git integration.

Graphiti, Basic Memory and Cognee are future optional adapters, not installed dependencies. They must not bypass the canonical ledger or silently overwrite claims. Use synthetic examples for public demos and keep unpublished source files out of Git.

No autonomous learning, consciousness, or validated research-performance claims are made.
