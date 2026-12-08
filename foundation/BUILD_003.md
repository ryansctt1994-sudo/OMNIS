# Foundation Build 003 — Reconstruction tooling

This release adds a local snapshot audit and optional transactional import through LedgerV2. Python 3.11+; standard library only.

Run from the repository root:

    python -m unittest discover -s foundation -v
    python foundation/reconstruction.py /path/to/local/registry.json
    python foundation/reconstruction.py /path/to/local/registry.json --db /path/to/local/omnis.sqlite3

Inputs must be a JSON list of revision-1 records satisfying the ledger's structural checks. Each record requires an identifier, title, explicit branch provenance and standing or status. Source anchors, if present, must be objects with a nonempty citation, url or doi. Duplicate identifiers and duplicate JSON object keys are rejected. Use --first and --last to specify a different expected canonical seed range. A missing or unexpected seed ID returns exit status 2 and prevents import. The audit reports namespaced proposals and dangling relations without filling gaps.

The audit distinguishes an identifier recovered, a claim present and a source anchor present. None of those measures establishes truth or completeness of the original claim. Source anchor strings are not independently verified by this utility. The tool does not perform semantic deduplication, resolve competing claims, or infer missing evidence. Candidate overlaps should be reviewed separately rather than automatically merged.

For privacy, no historical checkpoints, source documents, reconstructed research data, local databases, or personal conversation content are included in this public repository. Keep such inputs local. The seven new tests use synthetic data.

Verification: 21 tests passed locally on Python 3.13.5 (14 prior tests plus 7 new). The local reconstruction was separately imported and replayed; the actual data is not published. A complete historical knowledge graph, comprehensive source verification, and external graph adapters remain out of scope.

A database initialized with LedgerV2 must not be written through the legacy Build 001 writer. Structural validation is not a security boundary or a truth oracle.
