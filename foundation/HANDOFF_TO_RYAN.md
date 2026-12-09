# Handoff to Ryan: Mandate 001, P0 (Tasks 001–006) and P1 progress

Standing: **CANDIDATE_UNRATIFIED · W0 · O0 · HOLD.** Nothing here is ratified, merged, published or promoted. PR #14 (`ccr-77f80940-w53vza` → `foundation/build-001`) is a **draft integration candidate: do not merge**. The constituent PRs #9–#13 stay the units of review, and their original branches are untouched.

## Where each P0 task stands

| Task | Status | Record | Key commits |
|---|---|---|---|
| 001 Repository audit | Done, with blockers B7, B8, B15 and B16 | REPOSITORY_AUDIT_001.md | `c97fc3c` |
| 002 Integration | Integrated head of #9–#13 built; CI green on it (`c97fc3c`) | INTEGRATION_DEPENDENCY_MAP.md, INTEGRATED_QUALIFICATION_REPORT.md | `b94be10`…`80b453c`, `c97fc3c`, `c4bb7b1` |
| 003 WEAVER Oracle 003 | Instrument built and corrected. **Gate not consistently met:** an intermittent stall: **4 INCONCLUSIVE in 76** memory executions (`01b8d82`…`61e321b`: three deadline stalls and one 0.5 s early exit at `61e321b`, a different mode; WEAVER_ORACLE_003 §6.9), two on the default runner and one on the reference host. One was in the suite step (job red); one was in the report step under a **green** job at `4eab47f`, a gate defect now corrected. No criterion was weakened. | WEAVER_ORACLE_003.md, CONTAINMENT_QUALIFICATION_PROTOCOL_001.md (PROPOSED + Amendment A), PROCESS_MODE_POLICY_001.md (PROPOSED) | `dce37ab`, `01b8d82`, `7284727`, `6de6aa5`, `7c53745` |
| 004 CHRONICLE continuity | Prefix-consistency verifier plus the **C13 mandatory regression** (ledger chains and Evidence commitments). No rollback resistance is claimed. Authenticated identity is BLOCKED (B5). | CHRONICLE_CONTINUITY_004.md | `05bb451`, `7c53745` |
| 005 GUARDIAN authority | Evaluated. OMNIS has no authenticated effects. Cathedral ADR-0001 inspected; findings C-F1 and C-F2. Rust runtime, GIE and Choir not located (B7). | GUARDIAN_AUTHORITY_005_006.md §2–3 | `7c53745` |
| 006 Authority resurrection | 13 synthetic regressions × 3 freshness sources; the table of which threats need independent freshness | GUARDIAN_AUTHORITY_005_006.md §4 | `7c53745` |

## P1 progress

| Task | Status | Record |
|---|---|---|
| 009 Counterexample register | 31 records; nothing marked resolved without evidence; Lumen's ten and the Choir case NOT_LOCATED | COUNTEREXAMPLE_REGISTER.json |
| 007 SENTINEL evidence custody | Mutation score raised from 12/19 to 19/19 with 7 gap tests; 20,000-case fuzz raised nothing. Fabrication, selective reporting, replay and run independence pinned as limits. New finding S-F1: a non-discriminating control conforms (B20). OMNIS's own evidence: `TEST_EVIDENCE_MANIFEST.json`; all 20 retained CI logs byte-identical to GitHub's copies. | SENTINEL_CUSTODY_007.md, TEST_EVIDENCE_MANIFEST.json |
| 007A SENTINEL control proposal | `inconclusive_control` and a declared-negative-control label specified with 11 test vectors (v1 column verified against the code). **Not implemented**: awaits B20. | SENTINEL_CONTROL_PROPOSAL_007A.md |
| 008 LOGOS contracts | LOGOS is unimplemented; the contracts of the existing verifiers (strict JSON, receipts, Evidence gate, PRAXIS arm D) are stated and tested (20 tests). Findings: L-F1 self-declared V5 provenance (B21), L-F2 locator aliases, L-F3 late surrogate error. The ten Lumen counterexamples are still not located (Drive and Dropbox searched). WX-CJSON-1 profile-registry migration proposed (B10). | LOGOS_CONTRACTS_008.md |
| 010 Verification of verification | Discovery, import origins, exit codes, `-O`/`-OO` and missing-dependency behaviour checked. Two defects found and corrected: an all-skipped run passes (now refused by `suite_census.py` in both workflows), and the mutation scripts' guards were `-O`-strippable asserts (fixed; results unchanged). | VERIFICATION_OF_VERIFICATION_010.md |
| 011 Proof-to-runtime correspondence | 20-row traceability matrix; the reference check covers 48 code references. **OMNIS has no formal specification of any property.** Sibling formal artifacts were INSPECTED and are not bound to OMNIS code; WitnessBoundary's key invariant holds by construction and cannot express C13. No correctness is inferred from theorem counts. New blocker B23. | REQUIREMENTS_TRACEABILITY_MATRIX.csv, PROOF_RUNTIME_CORRESPONDENCE.md |
| 012 Protected-effect specification | **Design only, PROPOSED; nothing implemented, no authority.** PE-1 to PE-10 (binding, separate issuer and owner, signatures, freshness from an authority rather than the caller, burn-before-commit, atomic commit, independent observer, crash reconciliation, C13 stated as NOT CLAIMED). 20 negative controls: 9 existing, 2 partial, 9 to write (all on the synthetic model). Decisions D1 to D8. Found a specification gap: the model has no crash reconciliation, so independent mode stops being live after a mid-commit crash. **Follow-up:** 7 characterisation tests (`SpecificationGapTests`) pin four gaps. The most serious: **a deleted authority is silently re-created as genesis, so a consumed grant commits again and the effect happens twice** (CX-AUTHORITY-GENESIS-ON-MISSING). Two faithful fixes in a scratch copy were each detected by exactly their own test. | PROTECTED_EFFECT_SPEC_012.md |
| 012 step 2 (approved) | **D1–D8 ratified as recommended** (B20 not treated as ratified; D7 authorises no filing). New synthetic specimen `protected_effect_model.py` implements PE-1 to PE-9: 27 tests and 20 of 20 mutants killed (18 of 20 at first; two missing tests added). ~~Every pinned gap in the baseline is closed in the specimen except NC-4 (HMAC).~~ **Overstated:** independent review (PR #15) found four further defects (PE-F1 retry binding; PE-F2 dispatch before divergence; PE-F3 duplicates reconciled; PE-F4 effect identity by `operation_id` only), all confirmed by reading the code (spec §9.1). C13 is still not prevented: it is absorbed by an idempotent target and detected by the Observer otherwise. No authority, no production code. | PROTECTED_EFFECT_SPEC_012.md §9 |
| B23 formal modelling (approved) | First formal artifact in OMNIS: `formal/tla/ChronicleContinuity.tla` (R10). TLC 2.19: **no C13, no error** (27,297 distinct states); **C13 violates `NoUndetectedRollback`** in 4 steps; a negative-control weak verifier is also violated. Bound to the real code by a seeded replay: verdicts agree at every step, and the C13 counterexample reproduces on real stores. Two verifier mutants were caught. Bounded, sampled, not independently reproduced; R11 not modelled. | formal/tla/README.md |

## CI at each exact head (both workflows)

| Head | Regression (default runner) | Reference host |
|---|---|---|
| `c97fc3c` | 272 discovered, 262 passed, 10 skipped | 272/272 |
| `dce37ab` | FAILED (`KeyError: 'request'`) | FAILED (same) |
| `01b8d82` | 288 discovered, 278 passed, 10 skipped | 288/288 |
| `7284727` | **FAILED**: memory stall, INCONCLUSIVE | 295/295 |
| `05bb451` | 316 discovered, 306 passed, 10 skipped | 316/316 |
| `6de6aa5` | **FAILED**: diagnostic control INCONCLUSIVE (worker OOM-killed) | 322/322 |
| `7c53745` | 338 discovered, 328 passed, 10 skipped (diagnostic control PASS) | 338/338 |
| `4eab47f` | job green, **but** the report step's memory execution was INCONCLUSIVE (stall 2; I first misrecorded this head as a pass without reading its log) | pass |
| `49389a7` | 338 discovered, 328 passed, 10 skipped | 338/338 |
| `7b32dda` | 347 discovered, 337 passed, 10 skipped; suite census PASS | 347/347; census PASS with no skips |
| `4848334` | pass (docs only; memory PASS twice, log read) | pass |
| `3d73a23` | 360 discovered, 350 passed, 10 skipped; census PASS; memory PASS twice | 360/360; census PASS |
| `fa0b581` | 379 discovered, 369 passed, 10 skipped; identity census PASS; memory PASS twice | 379/379; identity census PASS (no skips); memory PASS twice |
| `8c046e2` | 399 discovered, 389 passed, 10 skipped; census PASS; memory PASS twice | **FAILED**: suite 399/399 and census PASS, but the report step's memory execution was **INCONCLUSIVE** (stall 3, the first on the reference host; WEAVER_ORACLE_003.md §6.8) |
| `c492950` | 402 discovered, 392 passed, 10 skipped; census PASS; memory PASS twice | 402/402; census PASS; memory PASS twice |
| `77e8722` | same | same |
| `448aff8` | same | same |
| `5ca711e` | 409 discovered, 399 passed, 10 skipped; census PASS; memory PASS twice | 409/409; census PASS; memory PASS twice |
| `6537422` | 436 discovered, 426 passed, 10 skipped; census PASS; memory PASS twice | 436/436; census PASS; memory PASS twice |
| `c6b9c6a` | 438 discovered, 428 passed, 10 skipped; census PASS; memory PASS twice | 438/438; census PASS; memory PASS twice |
| `61e321b` | **FAILED**: the suite step's memory execution was **INCONCLUSIVE** (an early exit after 0.51 s with four OOM kills; not a stall; §6.9). The report step passed. | 438/438; census PASS; memory PASS twice |

All job logs are kept in `integration_001/evidence/`.

## What is established, and what is not

- **Established (TESTED).**
  - The 64 MiB aggregate memory bound acts on the CI runners in every executed stimulus run, with valid negative and positive controls.
  - The collector sees reclaim, major faults and refaults on the reference host.
  - The C13 rollback is **not** detectable locally, and is detectable against a newer checkpoint held elsewhere.
  - A local resource owner cannot resist a database restore. Independent freshness can, except under a coordinated rollback of everything.
- **Not established.**
  - The stall's cause. File reclaim/refault is strongly disfavoured, not excluded, for both stalled runs: every diagnostic counter has a passing positive control on both runner types, and all of them read 0 in both runs. CPU-throttled OOM retries are only MODELED.
  - Containment for arbitrary or adversarial workloads.
  - Rollback resistance of any kind.
  - Authenticated authority anywhere in OMNIS.
  - Independence of any witness.
  - The behaviour of Cathedral's code under execution (inspected only).

## Decisions only you can make

See OPEN_BLOCKERS.md. The ones that unblock the most:
1. **B1/B2:** how to proceed on the stall. Freeze the protocol with Amendment A (exploratory CPU-quota arm outside the gate), or set another direction.
2. **B5/B6:** key custody (and the `cryptography` dependency), and whether an independently controlled freshness or checkpoint store should exist.
3. **B7/B8:** where the Cathedral Rust runtime, GIE, Choir and Decision Memory live, and the seven reference documents.
4. **B9:** the process-mode policy (recommended: an explicit, audited trust declaration).
5. **B12:** whether sibling repositories' code may be executed for review.
6. **B14:** merges, which are yours only.

## Corrections made during this work (not hidden)

- CI accounting in the reports now uses discovered / passed / skipped / failed / errors. Earlier text said "272 run, OK".
- SENTINEL attribution was restated: independence is *not proven*.
- CHRONICLE_CONTINUITY_004 first said OMNIS had no consistency proofs between checkpoints. `consistency.py` already had them, and the record was corrected.
- Two mutation survivors in TASK 006 exposed missing tests, which were added.
- The stall tally was wrong: I reported "1 in 28" after skipping three heads' logs, missing the `4eab47f` stall. An independent review caught it. Correct figure: 2 in 40. With later heads: **3 in 60** (to `448aff8`), the third on the reference host at `8c046e2`.
- `isolation_status.py` now fails on an executed INCONCLUSIVE case. That file belongs to PRs #12/#13, so the fix lives only in #14 until it's carried back (B22).
- TASK 010 found that the mutation scripts' pattern guards were bare asserts, which `python -O` removes. Fixed. Both campaigns re-ran with byte-identical results.
- A test helper was briefly inserted between a skip decorator and its class. That was caught before commit (the suite would otherwise have run scope tests unguarded locally) and fixed.

## Next steps once you've decided

- TASK 003: run the frozen protocol, or follow the direction chosen in B1.
- P1, Tasks 007–012: TASK 012 (integrated protected-effect specimen) can build on `resurrection_model.py` and `chronicle_continuity.py` once B5 is decided.
