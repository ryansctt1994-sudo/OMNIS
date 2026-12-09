# CHRONICLE continuity 004: historical continuity and C13 coordinated rollback (Mandate TASK 004)

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Built on the integration candidate (`ccr-77f80940-w53vza`, PR #14, draft, do not merge).

**Gate note.** The review asked for Task 004 to be prepared after Oracle 003 passed both applicable CI gates. That has not happened at the latest head. `01b8d82` passed both. `7284727` passed the reference host, but the default runner went red on an INCONCLUSIVE memory stall (WEAVER_ORACLE_003.md §6.1–6.2). Ryan instructed this work to proceed. It touches no containment code. `05bb451`, the commit that adds this record, then passed both workflows. The containment code is unchanged since `7284727`, so the intermittent stall is not resolved (WEAVER_ORACLE_003.md §6.3).

## 1. Sources recovered from Weaver_Os (REPORTED)

Read from a read-only shallow clone of `ryansctt1994-sudo/Weaver_Os` at `f9b4a81c5b60ffbf8bd2a8732c5086c84872117f` (MIT, © 2026 Ryan Scott). No code was copied. The vectors are read from the clone at evaluation time and are not vendored.

| Spec | What it gives | Used here |
|---|---|---|
| `governance/specs/WX-CJSON-1.md` + `vectors/wx_cjson_1.json` (sha256 `c88eacfb…c9e5`) | RFC 8785 restricted to integers in the safe range; a strict reader; 19 valid and 14 reject vectors | Evaluation of OMNIS serializers (§3.1) |
| `WX-RECEIPT-1.md` | Commit receipt with sequence, predecessor and digest; integrity only, no signatures | Comparison (§3.3) |
| `WX-RECEIPT-LEDGER-1.md` | Single-owner ledger; anchors; explicit statement that truncation and full rewrites are undetectable without an anchor the operator cannot rewrite | Design principle for §2 |
| `WX-CHECKPOINT-1.md` | Witness checkpoints, REGRESSED and FORKED refusals, `freshness`, and `independence: NOT_ESTABLISHED`; no `WITNESSED` status | Status vocabulary for §2 |
| `WX-STATE-DIGEST-1.md` | State rebuilt from the ledger; `UNANCHORED` / `ANCHOR_MATCHED`; `authenticity` and `custody` always `NOT_ESTABLISHED` | Report fields for §2 |

These are Weaver_Os's own claims (R2[self] in its vocabulary). Their tests were not run here.

## 2. New: `chronicle_continuity.py` (TESTED)

- `checkpoint(path)`: for each table CHRONICLE protects (`records`, `reviews`, `imports`, `chronicle_guard`, and `review_events` on v2), it returns the row count and the head of a SHA-256 hash chain over the rows in rowid order. The genesis binds the format, the table name and the column list, and each link binds the predecessor. Values are typed (blob as hex, real as `float.hex`). It refuses if the CHRONICLE guard schema is missing or altered. It reads only, through a `mode=ro` connection.
- `verify(path, retained)` recomputes the chains and checks that each checkpointed table still begins with exactly the checkpointed prefix. Results:
  - `PREFIX_CONSISTENT`, with `appended_since_checkpoint` and `tables_not_covered`;
  - `REFUSED`, with a reason: `MALFORMED` (strict shape: exact keys, `type(...) is int`, lowercase 64-hex), `GUARD_SCHEMA`, `REGRESSED` (fewer rows, or an older schema version) or `FORKED` (prefix differs, or a checkpointed table is no longer protected).
- **Every report**, consistent or not, carries `freshness`, `rollback_resistance`, `checkpoint_custody` and `authenticity`, all `NOT_ESTABLISHED`, plus an explicit `assumptions` list. No status or field says *fresh*, *current*, *witnessed* or *authentic*, and a test checks this.

**Why a chain and not the existing snapshot.** `chronicle.snapshot` is an exact digest: any append changes it, so it cannot tell an honest extension from a rewrite. **Correction (after first publication at `05bb451`):** an earlier version of this paragraph said OMNIS had no consistency proof between checkpoints. That was wrong. `consistency.py` (Evidence 006) already gives succinct Merkle prefix-consistency proofs (RFC 9162 §2.1.4 construction) between commitments over the **Evidence proposals journal**. What did not exist was prefix consistency for the **CHRONICLE ledger tables**, which is what the chain adds. The chain's cost is that it needs the full store and gives no succinct proof.

## 3. TASK 004 items

| Item | State in OMNIS | Label |
|---|---|---|
| Canonical serialization | No OMNIS serializer conforms to WX-CJSON-1 (§3.1). OMNIS never claimed it did. Nothing is changed: digests are pinned in existing tests and receipts, so migration is a decision (C-CANON-001 analogue). | TESTED (evaluation) |
| Strictly typed evidence records | `evidence.py` (optional pydantic): `extra='forbid'`, `strict=True`, `load_exact` text binding. `str_strip_whitespace=True` normalises input, so stored text can differ from what a caller supplied. Not re-qualified here. | REPORTED |
| Authenticated record identity | **Not implemented.** Record IDs are caller-chosen strings. Every CHRONICLE, receipt and commitment digest is integrity only, with no key, signature or MAC. Weaver_Os is at the same point (signed receipts blocked on C-RCPT-001). It needs a key-custody decision, and a non-stdlib signature dependency or an HMAC with a custody story. | BLOCKED (founder decision) |
| Append-only history verification | CHRONICLE 001 triggers (local guard, not a boundary) plus the new chains, which detect privileged truncation, edits, reorders and back-dated inserts against a retained checkpoint (§4). | TESTED |
| Replay reconstruction | `receipts.verify` replays an execution journal against its configuration (`test_receipts`). `LedgerV2.as_of` reconstructs a temporal view. There is no ledger-wide state digest like `wx-state-digest-1`. | TESTED (existing) / not extended |
| Checkpoint verification | `commitments.verify_inclusion` and `consistency.verify` (existing, Evidence 005/006, for the proposals journal), and `chronicle_continuity.verify` (new, for the ledger tables). No checkpoint is signed or witnessed. | TESTED |
| Historical prefix consistency | Proposals journal: `consistency.verify` (existing; succinct Merkle proofs). Ledger tables: `chronicle_continuity.verify` (new; full recomputation). | TESTED |
| Explicit external freshness assumptions | They are in every report (`NOT_ESTABLISHED` fields plus the `assumptions` list). A checkpoint's age and holder are not verifiable by this code. | TESTED |

### 3.1 WX-CJSON-1 evaluation (TESTED; `integration_001/evidence/task004-wx-cjson-1-evaluation.json`)

Command: `python3 -I foundation/integration_001/wx_cjson_conformance.py foundation <clone>/packages/contracts/weaver_contracts/vectors/wx_cjson_1.json`

| Serializer | Agrees on (of 19 valid vectors) | Diverges on |
|---|---|---|
| `commitments.canonical`, `evidence.canonical` | 18 | V12 (keys sorted by code point, not UTF-16 code units) |
| `execution.canonical` (receipt digests) | 13 | V09–V13, V17 (`ensure_ascii` escapes; key order) |
| `omnis.encode` (stored `records.body`), `reaudit.stored_body` | 10 | whitespace separators and key order (V03–V05, V12–V16, V19) |

| Reader | Rejects (of 14 reject vectors) | When the vector is wrapped as an object member, accepts |
|---|---|---|
| `strict_json.load_exact` + `execution.canonical` | 14 | **X01/X02 floats, X09 lone surrogate, X10/X11 integers outside ±(2⁵³−1)** |
| Python `json.loads` | 3 | 10 |

`load_exact` rejects bare scalars only because it requires a top-level object, which is why the wrapped re-test was added. Its real gaps are floats, lone surrogates and unsafe integers inside objects. These are counterexamples to cross-runtime determinism, not defects against any claim OMNIS made.

### 3.2 Recorded but not changed

- The rowid order is the append order only while no one renumbers rows. SQLite does not promise that VACUUM keeps rowids. On this SQLite, VACUUM kept the order (test), and a reorder is reported as FORKED: it fails closed.
- `recorded_at` is part of every chained row, so re-appending the same records later is a fork, not a reproduction (test).

### 3.3 Not adopted from Weaver_Os, and why

Ed25519 witness checkpoints need a non-stdlib dependency and key custody. That needs approval, and every witness would still be simulated (W0). The single-owner dual-root ReceiptLedger would be a redesign of CHRONICLE, which is outside the freeze.

## 4. C13: database and anchor rolled back together (MANDATORY REGRESSION, TESTED)

Defined by Mandate 001, TASK 004: "a database and its corresponding anchor are rolled back together". `test_chronicle_continuity.C13CoordinatedRollback`. The setup takes history H1 with checkpoint A1, snapshot digest S1 and a backup, then appends to H2 with checkpoint A2. The rollback restores the H1 backup over the store, and the anchor kept with it reverts to A1.

| Case | Result | Meaning |
|---|---|---|
| Rolled-back store vs its own rolled-back anchor A1 | **PREFIX_CONSISTENT**, 0 appended, every freshness field `NOT_ESTABLISHED` | Known limit, pinned. Local verification cannot see C13. |
| CHRONICLE 001 `verify_snapshot(store, S1)` after the rollback | **True** | Hashes agree, and a rollback happened. Agreement is not rollback resistance. |
| Rolled-back store vs A2, held outside the rollback domain | **REFUSED / REGRESSED** | Detection comes only from a newer checkpoint held elsewhere. |
| Rollback, then divergent regrowth to H2's length | **REFUSED / FORKED** | An equal-length rewrite is caught by the head. |
| Rollback, then the same records re-appended | **REFUSED / FORKED** | Time of recording is bound. |
| Store, anchor *and* the external checkpoint all rolled back | **PREFIX_CONSISTENT** | Undetectable, pinned as a known limit. |

The same limit holds for the Evidence 005/006 Merkle commitments (`C13EvidenceCommitments`, 3 tests). An honest extension verifies. A journal and manifest rolled back together verify only against themselves. A retained newer commitment cannot be shown to be a prefix of the rolled-back tree by any of the proofs tried.

**Conclusion.** OMNIS has no rollback resistance. It has detection of rollback relative to a checkpoint that survives the rollback. Whether one survives depends on where it is kept, which this code cannot verify. No external anchoring, witness or transparency log exists, and none was published (mandate rule 9).

## 5. Tests and evidence

- `test_chronicle_continuity.py`: 24 tests (21 for the ledger chains, 3 for C13 on the Evidence commitments). 7 honest-history positive controls (so a reject-everything verifier fails), 6 C13 cases, and 8 tampering and malformed-input tests, with 11 malformed-checkpoint subtests. They cover: privileged truncation (REGRESSED), privileged edit with the guards reinstalled (FORKED), a back-dated insert at rowid −1 (FORKED), a reorder (FORKED), a missing guard (GUARD_SCHEMA), a schema-version regression, an unknown table, the v0→v2 migration (prefix kept; `review_events` reported not covered), VACUUM, and verifier purity (file bytes unchanged).
- Mutation check (`integration_001/task004_mutations.py`; output in `evidence/task004-mutations.txt`): **8 of 8 mutants killed**. They remove the length check, the prefix-head comparison, the predecessor link, the shape check, the schema-version check or the guard check; tolerate an unknown table; or force a consistent status.
- Local, full suite (this container, no cgroup v2): **316 discovered, 308 passed, 8 skipped, 0 failed, 0 errors**. The 8 skips are the scope tests. CI at `05bb451`, the commit that adds this file: regression 316 discovered, 306 passed, 10 skipped; reference host 316 discovered, 316 passed. All 21 continuity tests passed on both.

## 6. Open

1. Authenticated identity and signed or witnessed checkpoints. A key-custody decision is needed (founder).
2. An external, independently held checkpoint store. Without one, C13 detection is a procedure, not a property.
3. WX-CJSON-1 alignment of OMNIS serializers and the strict reader (§3.1). It changes pinned digests, so it is a decision, not a fix.
4. Succinct (Merkle) prefix proofs for the ledger tables, if needed. The proposals journal already has them (`consistency.py`).
5. Ordering that does not depend on rowid (an explicit sequence column) would need a schema migration, so it is outside the freeze.
