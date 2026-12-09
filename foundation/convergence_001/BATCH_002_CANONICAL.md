# PRAXIS-CONVERGENCE-001 — Batch 002: canonical intake and observation binding

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD.
Parent: 786caefb7906e94c96faa3aff5a30a2d5b07827f. No production implementation changes.

## Correspondence
Adapted canonical nesting, exact intake, and evidence-binding properties from the previously inspected Cathedral and Weaver OS inventories (not original-suite reproduction):
- [Cathedral canonical tests](https://github.com/ryansctt1994-sudo/Weaver--Cathedral-/blob/c78b90b098085b97baeecdb2cf5058b67d5836b5/core/authority/tests/test_canonical.py)
- [Weaver OS test inventory](https://github.com/ryansctt1994-sudo/Weaver_Os/tree/f9b4a81c5b60ffbf8bd2a8732c5086c84872117f/tests)

Targets: sentinel.parse, sentinel.review, strict_json.load_exact. The actual source blobs were reconstructed and Git-hash matched before local execution (sentinel.py 9e0f08a52ea3f5f939ec116193d594cb7c78b8c9; strict_json.py 2b1e9421fb224a0fbc2d2eee8445089f95161a87). No sibling code executed. Test fixture observations synthetic.

## Local execution
CPython 3.13.5, standard library only, isolated temporary directory containing target modules, census and one new test module. Both python -m unittest discover -s . -p test_convergence_002.py -v and python -O with the same arguments ran 14/14, zero errors/failures/skips. Both logs passed suite_census.py --no-skips against the local targeted test inventory. Normal 0.001 s; optimized 0.002 s. Not a full-suite rerun.

Two scratch-copy mutants:
- Remove exact serialization comparison in load_exact: 8 failure observations (including subtests), exit 1.
- Remove observation SHA-256 comparison in review: 1 failure observation, exit 1.
Both killed. These are finite targeted mutants, not exhaustive assurance.

Test Git blob: e4f3c38aa88e0f86d11c5a4e05a5c532b5023dbe.
Local log SHA-256:
- normal.log: 6c1ab1f13fbdc31d44acc673fab4894ed06b274727a04c6e99c7861e935dfb00
- optimized.log: 5abb6ce3e4f2ff8a63725a6ccbb7a57600d31d8301450d247f03e1a8909cd40e
- no_exact_check.log: e688ff3e0b28bbe58673b976e4a3667b0322ca971c2e57ce0d56682e1f658284
- no_digest_check.log: b5cb9efa982a5cf25555474ab6cf800af04b301fc3f654dd732bf135bcd62299

## Limits
Legacy ASCII profile deliberately preserved, including currently accepted negative zero, unsafe-size integer and escaped lone surrogate. B10 remains open; these are not WX-CJSON-1 or RFC8785 conformance tests. B20 unchanged. Candidate classification does not establish truth, source identity, independence or freshness. Raw local logs retained separately from the repository. Remote CI not verified. No merge or promotion.
