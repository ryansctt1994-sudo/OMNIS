# Foundation Build 002 — scope and acceptance criteria

Status: proposed engineering specification, not implemented. Review of Build 001 commit 4fdf506ddbd7c751056340abebb958d5bd1ed14f.

## Review findings

The original five tests passed when rerun on local Python files with matching Git blob hashes (978f3136cba507e7134418f6a6e4655bdc9a18e9 and e7c0399533024505fb8594bd69d62efe4b41c8b2). The user-supplied external review correctly describes dependency propagation, except that the stack-based todo.pop() traversal is depth-first, not breadth-first. A review flag is not proof of falsehood.

Additional executed synthetic cases:
- Start with G001 revision 1. Ingest G001 revision 2 then a new H001 depending on G001: no review flag.
- Same initial state and same two records in opposite order: H001 receives a review flag.
- Insert H001 depending on absent G001, then insert G001 revision 1: unresolved reference disappears without a review flag.

These are documented prototype behaviors, not yet fixed. Future batch semantics must be explicit.

## Required invariants

1. Record identity includes namespace and identifier. No silent cross-branch overwrite or automatic semantic equivalence.
2. Historical revisions are immutable through the supported API. Same identifier/revision and same content is idempotent; different content is rejected. Explicitly document that direct database access can bypass API guarantees.
3. Import is atomic. Validate the entire batch and preserve exact raw bytes or a verifiable reference, SHA-256, and provenance. Report incomplete deltas rather than generating records from counts. No inferred branch provenance for external proposals without explicit mapping.
4. Treat each batch as a single reviewed state transition. For independent records, permutation of a batch must not change the final review obligations. Preserve explicit revision order where multiple revisions of one identifier occur. Flag dependents in the final graph for changed sources and newly resolved sources, unless explicitly reviewed against the exact source revision. Record the algorithm and policy version.
5. Only declared dependency edges propagate. Related, symbolic and analogy edges remain non-propagating unless explicitly reclassified. A structural flag must never automatically retract a claim or promote its evidentiary standing.
6. Review decisions are append-only events with reviewer, rationale, affected revision, exact source revision and timestamp. An old review cannot silently satisfy a new obligation. Preserve pending, resolved and dismissed dispositions without deleting history.
7. Separate recorded time from valid time. Recorded time is ledger transaction time; source publication and world applicability are distinct fields. Unknown valid times remain unknown. Historical queries must not leak future revisions.
8. Keep original private inputs and local databases out of the public repository. Use synthetic public fixtures; explicit release review is required for real research content.
9. A schema migration must be versioned, transactional and reproducible. Reject malformed structures, invalid timestamp intervals and unrecognized edge types rather than guessing. Preserve legacy records or document lossless conversion.

## Acceptance tests for Build 002

- Replay and collision rejection; rollback entire malformed batch.
- Permute independent records and compare review obligations; test multiple revisions, removed edges, cycles and duplicate input.
- Late arrival of a missing dependency produces a review obligation for the affected current records.
- Review resolution is auditable; subsequent source revision reopens an obligation without erasing earlier decisions.
- Query what was known at a record-time cutoff; test corrections with retroactive valid times and unknown temporal scope.
- Round-trip an approved or synthetic checkpoint, reporting actual counts, dangling references and source coverage. Do not claim full G001–G195 reconstruction until all 195 identifiers have traceable records.
- Compare indexed dependency traversal against the original reference implementation on generated cyclic and acyclic graphs. Report measured overhead and correctness.
- Run the existing regression suite plus new tests; report execution environment and observed results, not just planned assertions.

## Non-goals

No hosted database requirement, paid API dependency, autonomous research deployment, automatic truth adjudication, or compulsory graph engine. External adapters remain optional projections. No publication of private checkpoints. No claim of consciousness or demonstrated broad intelligence improvement.

Build 002 should first implement the ledger invariants and review lifecycle; the historical reconstruction is a separate ingestion milestone. The draft Build 001 PR can remain open while the scope is reviewed.
