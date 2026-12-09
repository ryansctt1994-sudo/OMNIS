# TASK 010: verification of verification

Mandate 001, P1. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza`, PR #14 (draft, DO NOT MERGE).

**Question.** Can the foundation suite report more than it actually verified? This record checks the reporting machinery itself:
- test discovery and import origins;
- exit codes;
- normal and optimized Python;
- whether a missing dependency can masquerade as a pass or a refusal;
- whether skipped tests are counted as passing;
- what a green run does and does not prove.

**What was run.** Only the repository's own synthetic suite and small generated fixtures, in subprocesses:
- no network, no model calls;
- no sibling-repository code;
- no host change.

## 1. Method

| Check | Tool | Evidence |
|---|---|---|
| A discovery census | `integration_001/task010_verification_audit.py` (AST count of `test*` methods per class vs. loader-discovered ids; duplicate names; loader errors; TestCase files outside `test*.py`) | `evidence/task010-verification-audit.json` |
| B import origins | same; each foundation module the suite imports must resolve to `foundation/`; each foundation module name is also looked up with `foundation/` removed from `sys.path` | same |
| C exit codes | same; seven generated suites (pass, fail, error, import error, all skipped, Inconclusive, empty) and the `| tee` pipeline with and without `pipefail` | same |
| D optimized Python | same; AST search for `assert` statements in every `.py` under `foundation/`; full suite under `-O` and `-OO` | same |
| E missing dependency | same; full suite with `sys.modules['pydantic'] = None` | same |
| F skip census | same, plus the new `suite_census.py` replayed over every retained CI log | `evidence/task010-local-census.txt`, §4 |

Reproduce: `python3 foundation/integration_001/task010_verification_audit.py`. Python 3.13.18 in this container.

## 2. Results (TESTED, this container, final source of this commit)

**A. Discovery.**
- 347 test methods are defined and 347 are loaded.
- No defined test was left unloaded, no duplicate name shadows another, and the loader reported no errors.
- No TestCase file sits outside the discovery pattern.

**B. Import origins.**
- 48 of the 51 foundation modules are imported by the suite, and all 48 resolve to `foundation/`.
- No foundation module name resolves anywhere else on `sys.path`, so nothing in the standard library or site-packages can shadow one.
- The three modules the suite does not import:
  - `isolation_eval` and `isolation_status` are CI command-line scripts;
  - `synthetic_workers` is run as a subprocess script by the containment tests.

**C. Exit codes.**

| Fixture | unittest exit | Summary |
|---|---|---|
| pass | 0 | OK |
| fail | 1 | FAILED (failures=1) |
| error | 1 | FAILED (errors=1) |
| import error | 1 | FAILED (errors=1) |
| Inconclusive (subclass of AssertionError) | 1 | FAILED (failures=1) |
| **all skipped** | **0** | **OK (skipped=1)** |
| empty (no tests) | 5 | NO TESTS RAN |
| failing suite `| tee`, no pipefail | **0** | step would be green |
| failing suite `| tee`, `set -o pipefail` | 1 | step fails |

- **Defect class confirmed (TESTED):** unittest exits 0 when every test is skipped.
  - Before this commit, the default-runner regression job decided pass or fail by that exit status alone.
  - `isolation_status.py` already reports skips, but only for the acceptance groups.
  - `isolation_status.py --require`, on the reference host only, fails on any acceptance skip.
  - **Gap:** neither check covered a skip in a non-acceptance test, nor a test lost before execution.
- **Inconclusive fails closed:** an `Inconclusive` outcome is reported as a unittest failure, never as a pass.
- **The tee pipeline:** the masking failure seen in the earlier `dce37ab` review is reproduced. The `pipefail` fix (in place since `7284727`) is confirmed effective.

**D. Optimized Python.**
- The suite gives the same result under normal, `-O` and `-OO` interpretation: 347 run, OK, 9 skipped.
- No shipped module or test relies on a bare `assert`.
- **Two bare asserts were found**, in `integration_001/task004_mutations.py:21` and `task006_mutations.py:23`. Each guarded that a mutation pattern occurs exactly once.
  - Under `python -O` the guard is removed. A pattern that is absent would leave the source unchanged and be reported as a SURVIVED mutant. A pattern that occurs twice would silently apply a different mutant from the one declared.
  - **Fixed:** an explicit `raise SystemExit`.
  - Both campaigns were re-run after the fix, task006 under `-O`. The output is byte-identical to the retained `task004-mutations.txt` (8/8 killed) and `task006-mutations.txt` (10/10 killed).

**E. Missing dependency.**
- With pydantic unimportable, the run fails: exit 1, `FAILED (errors=3, skipped=9)`.
- The three test modules that import `evidence` (`test_evidence`, `test_foundation_integrity`, `test_hardening`) are reported as loader errors, not as refusals or passes.
- No foundation module catches `ImportError` or `ModuleNotFoundError`, which was checked by searching every `except` clause.
- `cryptography` is not imported anywhere in `foundation/`.

**F. Skip census.**
- Here, 9 tests skip, all systemd-scope containment tests: "containment unavailable: cgroup v2 unified hierarchy not mounted; refusing to run".
- On the default CI runner, 10 tests skip, all bubblewrap-dependent: "isolation unavailable: bubblewrap failed to start; refusing to run". That includes three `FailClosedTests` that need a working bubblewrap to inject faults into.
- On the reference host, nothing skips.
- At every head recorded since `c97fc3c`, each of the 338 tests at that head executed on at least one runner.

## 3. Correction made: `suite_census.py` (TESTED)

`foundation/suite_census.py` reads the verbose suite log and **refuses** (exit 1) unless all of these hold:
- the run ended in OK;
- the tests run equal the test methods defined in source, so a test lost at discovery shows;
- no duplicate test name shadows another;
- every skip line is accounted for by the summary count, and the reverse;
- every skip is an isolation or containment acceptance test refusing for lack of its containment;
- there are no expected failures and no unexpected successes;
- with `--no-skips`, used on the reference host, nothing was skipped at all.

A log it cannot read as exactly one complete run gives exit 2 (UNREADABLE), which is not a pass.

**Wiring.**
- It runs as a step after the suite in both workflows, `if: ${{ !cancelled() }}`, with output in `census.log` kept as evidence.
- It **only adds refusals**. It changes no existing test, criterion, deadline or limit.
- In the same edit, the reference-host "Capability report" step gained `shell: bash`. GitHub then runs the step with `-eo pipefail`; without it, a crash of `isolation_eval.py` would have been masked by `tee` (INSPECTED).

**Tests.** `test_suite_census.py` has 9 tests with subtests, covering every refusal above. While writing them, one test caught a census defect before commit: the summary-count parser ignored multi-word keys (`unexpected successes`). Fixed.

## 4. Replay over every retained CI log (TESTED)

Each retained job log, with its timestamps stripped, was checked against the source tree of its own commit (`git archive`). Default-runner logs used the default policy; reference-host logs used `--no-skips`.

| Head | regression (recorded) | census | reference-host (recorded) | census |
|---|---|---|---|---|
| c97fc3c | pass | PASS (10 policy skips) | pass | PASS |
| dce37ab | FAILED | FAIL (errors=1) | FAILED | FAIL (errors=1) |
| 01b8d82 | pass | PASS (10) | pass | PASS |
| 7284727 | FAILED (stall) | FAIL | pass | PASS |
| 05bb451 | pass | PASS (10) | pass | PASS |
| 6de6aa5 | FAILED (control OOM) | FAIL | pass | PASS |
| 7c53745 | pass | PASS (10) | pass | PASS |
| 49389a7 | pass | PASS (10) | pass | PASS |

- The census agrees with every recorded verdict and **would not have changed any of them**. The skips seen on CI so far were all policy skips.
- The SENTINEL excerpt log (`ci-job-147837038237`) is a partial excerpt, not a whole run, and is correctly UNREADABLE.

## 5. What a green run does and does not establish

- **Finite corpus, not universal proof (MODELED).** Every test is an example-based check over a fixed, finite set of inputs.
  - No test in `foundation/` is a property-based, exhaustive or formal proof.
  - The one randomized test (`test_ledger_v2.py`, `random.Random(717)`) uses a fixed seed, so its graph is still one fixed input.
  - A green suite shows that those inputs behave as specified on that host, at that commit, with that interpreter. It does not show the property holds for all inputs.
- **Mutation scores are about the listed mutants only.**
  - 8/8 (Task 004) and 10/10 (Task 006) killed means the tests detect those specific hand-written mutants.
  - No mutation campaign has been run over the other modules.
- **Vacuous tests are not detected.** The census proves that tests ran, not that they assert anything meaningful. A test with no assertion, or one asserting the wrong thing, passes. No automated check for this exists (PROPOSED: extend mutation testing module by module).
- **Census limits.**
  - It parses Python 3.13 verbose output. A format change makes it UNREADABLE, which fails closed.
  - Inherited or generated test methods are not counted from source. The suite has none today; if they appear, the count mismatch fails closed until the census is extended.
  - The skip policy is a list in code. Widening it is a reviewable change, and it should be treated as an acceptance-criteria change.
- **`isolation_status.py` has no direct unit test (INSPECTED).** Its `verdict` function is tested in `test_acceptance_gate.py`. Its per-group arithmetic (executed, passed, inconclusive) is exercised only through CI runs. Recorded as an open item, B18 below.
- **Not established here:** SENTINEL independence, assurance grade, rollback resistance, or any property of sibling repositories.

## 6. Counterexamples and blockers

- **CX-ALLSKIP-OK** (TESTED, mitigated by `suite_census.py`): an all-skipped suite exits 0.
- **CX-OPT-ASSERT** (TESTED, fixed): the mutation-script guards were stripped by `-O`.
- **CX-TEE-MASK** (TESTED, mitigated since `7284727`, now also on the capability step): `| tee` masks a failing exit status.
- **B18** (new, PROPOSED): direct tests for `isolation_status.py` group arithmetic. *Resolved later; see §7.*
- **B19** (new, decision for Ryan): whether to extend mutation testing beyond Tasks 004 and 006, which needs a module order and time budget.
- No founder decision is needed for the census itself. It only adds refusals.

## 7. Follow-up after independent review

- **Missed failure mode.** `isolation_status.py` exited 0 when an executed test was INCONCLUSIVE and `--require` was absent. This let a stall at `4eab47f` sit under a green job (CX-REPORT-GREEN-INCONCLUSIVE).
  - §2C of this record tested unittest's exit codes, not the report's, so it did not catch this. That was a gap in this task.
  - **Fixed:** `exit_status()` now fails on any executed-inconclusive case.
- **B18 resolved.** The per-group arithmetic is now a pure `tally()`, with 14 direct tests in `test_isolation_status.py`. Those cover subtests counting once, a failure dominating an inconclusive in the same case, class-level errors, all-skipped groups and grouped skip reasons.
- **Census by identity, not count.** `suite_census.py` now requires the executed test ids to be exactly the defined ids, each once. Two cases this refuses:
  - a lost test compensated by a repeated or undefined one;
  - an unknown or malformed summary field (UNREADABLE).

  Subtest lines and worker output are not counted as tests.
- **Per-runner skip policy.** The default runner now runs `--allow isolation`, so a loss of systemd scopes there can no longer pass silently.
  - An all-skipped run whose skips are all in permitted categories still passes the default policy by design. The skips are reported.
  - The reference host's `--no-skips` refuses it.
- **Replay.** The new census replayed over all 24 retained full CI logs, each against its own commit's source, agrees with every recorded verdict and gives no false findings.

