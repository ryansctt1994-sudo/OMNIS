# PRAXIS-CONVERGENCE-001 — Batch 003: golden snapshot and historical binding

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD.
Parent: 912043688ae66cd72d0a51e02bec1ca15a0d0b28. No production code changes.

## Correspondence
Adapts ZOREL's deterministic golden-receipt discipline and Cathedral's historical digest binding:
- [ZOREL receipt tests](https://github.com/ryansctt1994-sudo/zorel-kernel/blob/be1e54bfa6b08f5212e2df08241239eaefe210b9/tests/test_receipt_golden.py)
- [Cathedral authority tests](https://github.com/ryansctt1994-sudo/Weaver--Cathedral-/tree/c78b90b098085b97baeecdb2cf5058b67d5836b5/core/authority/tests)

Targets actual OMNIS chronicle.snapshot/verify_snapshot/adopt at chronicle.py Git blob 021a1f96507174d52a560a79d847a46692966b47. Reconstructed exact source and verified Git hash before running. Synthetic SQLite fixture uses the inspected legacy v0 table schema, not a full LedgerV2 execution. No original sibling test execution.

Golden digest 7db9be0303c55be351dd30db0b640c3c5942df956ef9cad759855df9acd32d3a calculated independently from a hand-constructed snapshot transcript (version, columns, typed synthetic rows and end markers, with length-prefixed ASCII JSON and domain separator). Golden is not evidence of an external event or independent custodian.

## Local execution
CPython 3.13.5; standard library only. Normal and -O runs of python -m unittest discover -s . -p test_convergence_003.py -v: 10/10 passed, no errors/failures/skips. Normal 0.103 s, optimized 0.088 s. Both logs passed suite_census.py --no-skips against the isolated test inventory.

Two scratch-copy mutants, both killed:
- Replace snapshot digest comparison with unconditional True: 4 failed test observations, exit 1.
- Remove imported payload digest validation: 1 failed test observation, exit 1.

Test Git blob: 36c2aea805b23399653dbddd9e05797dff77f423.
Local log SHA-256:
- normal.log: 57ad4e0e837c99940b5703201b06653b2bcff58827d6761068b2dd2554df982b
- optimized.log: d52c5ca8ff18a6910704f9c0162f2a6b6ecb5367f3ecd40d3eb01b8ed4d630bf
- no_snapshot_binding.log: 5685c7f6cb6e2f967fe5348cf6fd9fe7fa667c92187c2afee32e27797a320c91
- no_import_check.log: 5a0c200d4d0b2883e9b4e2b73c3c2177e9d7d1c13daa5651c0c172b1748dec26

## Limits
Exact logical snapshots are not prefix proofs. Restored old snapshot with a retained newer digest refuses; restored old snapshot plus old digest still verifies. C13 remains an explicit known limitation, not a solved property. No custody, authenticity or freshness claim. Raw logs preserved separately. Full-suite and remote CI not verified. No merge or promotion.
