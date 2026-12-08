# Independent Engineering Increment 001 — Foundation Integrity

Independent audit by Claude Code. Scope: P0 only. No new runtime dependencies, no new named subsystem, no private data.

## 1. Baseline reproduction

| Item | Value |
|---|---|
| Base commit | `ae324b0e75e5857672d18d0303a8b7f74b0b026d` (remote head of `foundation/build-001`, PR #1) |
| Environment | Ubuntu 24.04.5 LTS, Linux 6.18 x86_64, CPython 3.13.18, isolated venv |
| Dependencies | pydantic 2.13.5, pydantic_core 2.46.5, annotated-types 0.8.0, typing_extensions 4.16.0, typing-inspection 0.4.5 |
| Commands | `python -m pip install -r foundation/requirements-evidence.txt`; `python -m unittest discover -s foundation -v` (same as CI) |
| Baseline result | **82 run, 82 passed**, 0 failed, 0 skipped. Matches the reported 82. |
| Warnings | 2–6 nondeterministic `ResourceWarning: unclosed database`. Present at baseline. Cause: test fixtures use `with sqlite3.connect(...)`, which commits but does not close (`test_commitments.py`, `test_reaudit.py`). Test hygiene only. |
| After this increment | **94 run, 94 passed** (82 unchanged + 12 new, including the cross-review follow-up). Repeated; stable. |

Reproducibility notes: CI pins Python 3.13 but only `pydantic` is pinned. Transitive packages float and no hashes are used. README says Python 3.10+, BUILD_002 says 3.11+, CI tests only 3.13. The root `README.md` is a one-line placeholder, and `foundation/README.md` still describes Build 001.

## 2. Architectural maturity (evidence-based)

| Component | Classification | Evidence |
|---|---|---|
| MNEME (memory) | **Implemented** (prototype) | `omnis.Ledger`, `ledger_v2.LedgerV2`: SQLite records with immutable `(id, revision)`, collision rejection, atomic batches. Tests: `test_omnis`, `test_ledger_v2`. |
| CHRONICLE (history/provenance) | **Implemented** (prototype) | Revision history, raw import bytes + SHA-256 (`imports`), append-only review events, hash-chained proposal journal (`reaudit.Journal`), Merkle commitments/consistency (`commitments`, `consistency`). |
| CHRONOS (temporal) | **Partially Implemented** | `LedgerV2.as_of` (record-time cutoff + valid-time filter). Not bitemporal interval splitting. Clock regressions were unhandled (fixed here, I-002). |
| GUARDIAN (governance) | **Partially Implemented** | `governor.Grant`/`Broker` (read-only, ID allowlists, budgets), `execution.Execution` (charged, serialized admission). In-process only: no authentication, isolation or deadlines. |
| WEAVER NEXUS 369 | **Partially Implemented** | `research.Track/Session/Lead`, `execution`, `receipts`. Host-side bridge only. No worker runtime, scheduler or transport. |
| LOGOS (reasoning/verification) | **Partially Implemented** (structural only) | `validate`/`checked` schema checks, dependency review obligations, `evidence.Assessment` grade-submission gate (metadata only). No evidence evaluation or inference. |
| PRAXIS (experimentation) | **Partially Implemented** | `benchmark.py`: one deterministic synthetic conformance ablation (18 requests). No live or statistical evaluation. |
| DIALECTIC (challenge) | **Stub / Design-Only** | Closest code: `reaudit.Journal` "reconsider/narrow_scope" proposals. No contradiction detection. `EVIDENCE_REAUDIT.md` is policy text. |
| MĒNĒ-9 (reflective learning) | **Stub** | `Ledger.syllabus()` is an `LS` ID-prefix filter. |
| SENTINEL (defensive security) | **Missing** as a component | Security work exists as tests (`test_hardening`) and CI, not as code. |
| GENESIS (discovery) | **Missing** | Only a checkpoint-delta import format and a default provenance branch name. |
| EVOLUTIO, MYTHOS, SEMIOSIS, AXIOLOGY | **Missing** | No code. MYTHOS appears only as a `symbolic` edge type. |

Independently verified WEAVER claims (by reading code and running tests): bounded tracks, capability-scoped access, host-charged accounting (including the concurrent-admission test), read-only broker, deterministic replay, configuration-bound receipts, and exclusive-create persistent receipts all hold **within their documented limits**. None of them provide process isolation, authenticated routing, wall-clock deadlines, cancellation of running work or transport byte bounds. The documentation already says so; it is accurate.

Structural observations (not defects):

- There are two ledger writers. The legacy `omnis.Ledger` still writes. Retire it to read-only after migration.
- `canonical()` is defined four times with different `ensure_ascii` settings. `unique_pairs` was duplicated twice (now three times, see I-001). Consolidate them in one place.
- The cost of `LedgerV2._batch` grows with total ledger size: it rebuilds `current()` and the reverse index on every write. Measured: 500 sequential puts take 0.57 s; 2,000 take 6.1 s. That is superlinear.

## 3. Defensive audit summary

Tools (run from a throwaway venv, not added to the repository):

| Tool | Result |
|---|---|
| Bandit 1.9.4, non-test code (1,208 LOC) | 0 issues, so no false-positive burden |
| pip-audit 2.10.1 on `requirements-evidence.txt` | No known vulnerabilities |
| Secret-pattern grep | No credentials; only a synthetic `secret=` fixture field |

The tools found nothing. All three confirmed defects came from manual review plus executable probes. For this codebase, tool value is mainly cheap negative assurance.

CI: `permissions: contents: read`, `persist-credentials: false`, no `pull_request_target`. That is good. Actions are pinned by mutable tag, not by commit SHA (OpenSSF Scorecard Pinned-Dependencies). With no secrets and a read-only token, residual risk is low (P2).

Areas reviewed with no defect found: Merkle domain separation (0x00/0x01), split rule and empty root; inclusion and consistency verifiers (sibling exhaustion, size bounds, `m > n`, equal and empty trees); nonce preservation in `extend`; receipt canonical load with duplicate-key rejection; exclusive hard-link publication; broker plan validation (bool-as-int rejection, unknown keys, aggregate budgets); request size cap before parsing; deep-nesting `RecursionError` handling; budget accounting under concurrency.

## 4. Fixed findings

### I-001 (High): hash-chain verification did not bind stored bytes

*Invariant:* if verification succeeds against a trusted head, the stored record is the committed record (OEI-004, OEI-009, OEI-019).

*Defect:* `reaudit.Journal.verify`, `commitments.journal_hashes` and `evidence.Stage.checked_payload` hashed `json.loads(body)`, not the stored text. Anyone with file write access (triggers can be dropped) could store `{"observation": "FORGED", …, "observation": "original"}`. Python keeps the last duplicate key, so the digest and the trusted head still verified. A first-wins parser, or a person reading the row, saw the forged text. Reformatting a body also passed. Malformed bodies (`[]`, `null`, `"x"`) raised `TypeError`/`KeyError` instead of an integrity error, so callers that catch `ValueError`, as documented, crashed.

*Reproduction:* `test_foundation_integrity.JournalBodyBindingTests` and `StageBodyBindingTests`. Both failed on the baseline.

*Fix:* new `strict_json.load_exact` requires a dict, rejects duplicate keys, and requires `serialize(value) == stored text`. Every failure becomes `ValueError`. The journal writer and verifier share `reaudit.stored_body`.

*Compatibility:* the serializers used to write these rows are unchanged since they were introduced (checked across git history), so every row written through the API still verifies. A private store that fails after this upgrade has been modified outside the API, and needs investigation before any reuse.

*Limits:* this does not authenticate writers. Someone who can rewrite the whole file and the trusted head can still forge a consistent chain. That is unchanged and documented.

### I-002 (Medium): `as_of` could report a state that never existed

*Invariant:* historical queries must not leak future revisions (BUILD_002_SCOPE invariant 7, OEI-014, OEI-017).

*Defect:* if the wall clock regressed, `LedgerV2` accepted revision 2 with an earlier `recorded_at` than revision 1. `as_of` then returned revision 2 at a cutoff where revision 1 was not yet recorded.

*Reproduction:* `TemporalPrefixTests`. It failed on the baseline.

*Fix:*
1. Write path: before the first insert of a batch, reject a transaction time earlier than any existing record (`ValueError`, nothing written). Equal instants are allowed. No-op repeat batches are unaffected.
2. Read path: `as_of` selects only revisions whose predecessors are all within the cutoff. This also protects ledgers that already contain regressed rows.

*Cost:* about 7–8% on sequential puts (0.61 s vs 0.57 s for 500). The check is O(n) per write batch.

*Limits:* a backward clock jump now blocks writes until the clock passes the latest record. That is deliberate fail-closed behaviour; recover by fixing the clock. Review-event times (`decide`) are not covered.

### I-003 (Low–Medium): opening an unsupported database modified it before refusing

*Invariant:* validate before writing; never alter a file the code does not own.

*Defect:* `LedgerV2(path)` on a database with `user_version` 7 created `records`, `reviews` and `imports` tables, then raised "unsupported ledger schema version".

*Reproduction:* `SchemaGateTests`. It failed on the baseline.

*Fix:* `Ledger.__init__` calls a `_check_schema_version()` hook before `_create_tables()`. `LedgerV2` overrides the hook to accept versions 0 and 2. The existing check under `BEGIN IMMEDIATE` remains authoritative. Behaviour for supported databases is unchanged.

### Supporting change

The CI `pull_request` trigger now includes `foundation/**`, so pull requests stacked on the development branch get the same read-only regression run. Before this, PRs into `foundation/build-001` ran no CI.

### Cross-review 001 follow-up (questions from an independent ChatGPT review of PR #2)

Each question was answered with an executable probe; findings are labeled confirmed or theoretical.

| Question | Result | Action |
|---|---|---|
| Non-finite numbers (NaN, ±Infinity, 1e999) at verification entry points | Every end-to-end verifier (`Journal.verify`, `journal_hashes`, `Stage` export/ingest, `receipts.load`) already rejected them with `ValueError`. The helper `reaudit.parse_body` alone accepted NaN; it was rejected later by the digest. | **Hardened, not a bypass.** `stored_body` now uses `allow_nan=False`, so the helper itself fails closed. |
| Malformed or deep nesting, nested duplicate keys | Nested duplicate keys were rejected everywhere. `receipts.load` on 200,000-deep nesting raised `RecursionError`, not `ValueError` (pre-existing, but it still failed closed). | **Confirmed (minor).** `load` maps `RecursionError` to `ValueError`. |
| Monotonic review-event timestamps | No query reads `review_events.recorded_at`. Order is `event_id`, and decisions are bound to exact revisions, not times. | **Theoretical; no change.** Apply the I-002 rule (reject regressions, prefix-consistent reads) when a temporal review query is added. |
| Unrelated database with `user_version` 0 | **Confirmed defect** (same class as I-003). A foreign SQLite file (e.g. one with an `invoices` table), or one with a wrong-shaped `records` table, was adopted: OMNIS tables were added and it was stamped `user_version` 2. | At version 0, open only an empty database or one whose non-internal tables exactly match the Build 001 tables and columns. Otherwise refuse with nothing written. |
| Concurrent initialization | Before this follow-up: 20 rounds × 8 threads, 0 errors. The first version of the table check **introduced a race**: an opener read version 0, then saw `review_events` committed by another opener's migration (66 of 160 opens failed). | Version and table checks now run in one read transaction, a single snapshot. 100 × 8 opens: 0 errors. Regression test `test_concurrent_first_open_of_new_file` fails without the fix. |

Compatibility: a version-0 database containing extra tables is now refused instead of adopted. Build 001 ledgers and empty files are unaffected (tested). Indexes and views are not tables and do not trigger refusal.

## 5. Defensive economics (measured only)

| Measure | Value |
|---|---|
| Detection | Manual reading of about 1,200 LOC plus 2 probe scripts. Automated tools found 0 issues and produced 0 false positives. |
| Validation | 3 findings, each reproduced by an executable probe and then by a failing unit test (12 failing assertions on baseline) |
| Remediation | 5 production files changed (+51/−12 lines), 1 helper module (27 lines), 8 tests |
| Regression | 94/94 pass after the cross-review follow-up (82 original + 12 new). Suite time ~0.25 s → ~0.3–0.45 s (the concurrency test dominates). |
| Operational overhead | ~7–8% on ledger writes. Writes are refused after a clock regression. |
| Remaining exposure | Unauthenticated writers and whole-file rewrite (by design until signatures or external anchoring exist). Unpinned transitive dependencies and actions. Superlinear write cost. |

No financial savings are claimed.

## 6. Prioritized proposals (not implemented)

1. **P1: validate the Execution snapshot.** `Execution` accepts records without passing them through `ledger_v2.checked`. A record missing `title` makes `search` raise `KeyError` after the budget is charged and before the journal entry is written. Sealing then fails closed ("not reproducible"), but the session is lost. Validate records at construction.
2. **P1: scale `LedgerV2` writes.** Maintain the reverse dependency index incrementally, or use a `relations` table, instead of rebuilding `current()` on every batch.
3. **P2: supply chain.** Pin `actions/checkout` and `actions/setup-python` by commit SHA. Add a hash-locked CI constraints file (`pip install --require-hashes`) that covers transitive packages.
4. **P2: consolidation.** One `canonical`/`unique_pairs` module. Make the legacy writer read-only. Close test connections. Reconcile the documented minimum Python version with CI (add a 3.11 matrix entry, or document 3.13 only).
5. **P2: CLI robustness.** `LedgerV2.ingest` raises `AttributeError` when `experiments` is not an object. It should raise `ValueError`.

## 7. Increment 002 plan: controlled worker execution (WEAVER 004)

The current bridge is safe only while the worker *is* the trusted host's own code. Before any model or untrusted worker is connected, in order:

1. **Process boundary.** Run each worker as a separate OS process started by the host (`subprocess` with a minimal environment, `close_fds`, an empty working directory, no inherited handles). The worker talks only over a framed stdin/stdout protocol to the host, which owns `Execution`. A subprocess is not a sandbox. On Linux, add rlimits (CPU, address space, file size, process count) and, where available, namespaces/seccomp via an established tool (bubblewrap, nsjail, or a container runtime), chosen after evaluation. Document what each tool actually isolates.
2. **Bounded transport.** Use length-prefixed frames with a byte cap checked *before* reading the body, and enforce the existing 4,096-character request cap after decoding. Cap total bytes per session and response size.
3. **Deadlines and cancellation.** Apply a per-operation and per-session wall-clock deadline enforced by the host (a timer, then SIGTERM, then SIGKILL of the process group). Cancellation closes the track through `Session.close(..., 'cancelled')` and is journaled. Test it with deterministic synthetic workers that hang, flood, crash and send malformed frames.
4. **Routing identity.** The host binds one process to one track at spawn, and the track ID comes from the host, never from the worker. If workers are ever remote, add mutual authentication (for example an Ed25519 key per spawn) as a separate reviewed dependency decision.
5. **Durable live journal.** Append each admitted operation to the existing hash-chained, byte-bound journal format (I-001) before responding, so an interrupted session can be audited. `receipts.seal` remains the finalization step.
6. **Structured failures.** Worker crash, timeout, protocol error and budget exhaustion are distinct journaled outcomes, never silent drops.
7. **Untrusted content.** Broker output stays data. The worker protocol has no instruction channel from retrieved text into host actions. Add synthetic prompt-injection fixtures, records whose text asks for writes or escalation, and assert that host state is unchanged.

Acceptance for Increment 002: deterministic synthetic workers (cooperative, hanging, flooding, crashing, malicious-framing) each produce the expected journaled outcome, within the deadline, with no orphan processes. The full regression suite and CI must pass, and the limits of the isolation used must be stated.

## 8. Historical evidence

The Evidence 002 implementation and the exact historical claim-revision identities are not in this repository. No artifact for them exists on any branch (`main`, `foundation/build-001`). They remain open blockers, as CONSOLIDATION_001 states. Nothing was reconstructed.

## 9. Recommendation: WEAVER 004 / Increment 002

Conclude Increment 001 once PR #2 is reviewed. Begin Increment 002 with **one** vertical slice, not the whole runtime: a host process that runs one deterministic synthetic worker per track over framed stdin/stdout. Wall-clock deadlines are enforced by process-group kill, admitted operations are appended to the existing hash-chained journal before each response, and `receipts.seal` remains the finalization step. Build the adversarial synthetic workers (hang, flood, crash, malformed frame, injected-instruction records) **before** the cooperative one, so the acceptance tests define the boundary. Choose an OS isolation tool (bubblewrap, nsjail or a container runtime) only after measuring what it actually isolates on the target host; that choice is a runtime-dependency decision for Ryan. Do not connect a live model until this slice passes and the PRAXIS live-evaluation protocol is preregistered.

## 10. Statement of limits

This is a code-level audit of a small prototype at one commit. It is not a formal security assessment, a penetration test of a deployment, or evidence of research capability. Cryptographic and structural integrity checks say nothing about the truth of recorded claims (OEI-013, OEI-019).
