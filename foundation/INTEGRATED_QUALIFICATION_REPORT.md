# INTEGRATED QUALIFICATION REPORT: integration candidate 001

Mandate TASK 002. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. **This is a candidate, not a merge.** No original branch was changed, nothing was merged into `foundation/build-001` or `main`, and nothing was force-pushed.

## 1. Candidate

Branch `ccr-77f80940-w53vza`, built from `foundation/build-001` @ `61879b9` by `git merge --no-ff` of each PR head in this order:

| Merge commit | PR | Head merged |
|---|---|---|
| `b94be10` | #9 PRAXIS Phase 0 | `0cd4314` |
| `c7efb09` | #10 SENTINEL 001 | `ff0914b` |
| `1ff750c` | #11 CHRONICLE 001 | `dc4355c` |
| `4f24483` | #12 WEAVER Oracle 001 | `f3e5375` |
| `80b453c` | #13 WEAVER Oracle 002 | `1149b59` |

All five merges were clean, with no conflicts (TESTED). The tested code tree is `80b453c`. The commit that adds these reports changes only documentation and evidence files under `foundation/`, plus no code (see `git diff --stat 80b453c..HEAD`).

## 2. Local regression on the integrated tree (TESTED)

Environment: this cloud container, Python 3.13.18, pydantic 2.13.5 installed. bubblewrap works here; the cgroup v2 unified hierarchy is not mounted.

| Command | Result |
|---|---|
| `python3 -m unittest discover -s foundation -v` | **272 discovered, 264 passed, 8 skipped, 0 failed, 0 errors**, exit 0. All 8 skips have one reason: "containment unavailable: cgroup v2 unified hierarchy not mounted; refusing to run". |
| `python3 foundation/isolation_status.py` | Namespace isolation 14/14 **PASS**. Aggregate containment: 27 of 34 executed and passed, 7 skipped, **INCONCLUSIVE**. Combined: 0 of 1 executed, **INCONCLUSIVE**. Exit 0 (non-strict mode). |

Raw logs: `integration_001/evidence/local-unittest-80b453c.log` and `local-isolation-status-80b453c.log`.

The test population reconciles exactly. The base had 204 tests; #9 adds 27 and removes 1; #10 adds 18; #11 adds 9; #12 adds 9; #13 adds 6. 204 + 27 − 1 + 18 + 9 + 9 + 6 = 272. Every test each PR defines ran in the integrated suite (counted per module), so none was lost in the merge.

**Not demonstrated locally:** systemd scope containment, Oracle 001's memory acceptance run (both the control and over-limit tracks), and combined containment. Skipped is not passed.

## 3. Per-PR CI already on record (TESTED, exact SHAs)

#9, #11 and #12 are green on both workflows. #10 is red on the default regression job only, because of the containment liveness stall described in REPOSITORY_AUDIT_001 §5.1, which is likely, but not proven, to be independent of SENTINEL. #13 has never been run by CI on its own PR.

## 4. CI on the integrated head (TESTED)

PR #14, head `c97fc3c`. Its code tree is identical to `80b453c`, and the commit adds documentation only. Both jobs passed. This is the first CI execution of Oracle 002's code (#13).

| Job | Suite | Namespace isolation | Aggregate containment | Combined |
|---|---|---|---|---|
| regression, default runner (147925054231) | 272 discovered, 262 passed, 10 skipped, 0 failed, 0 errors | 5/14 executed, INCONCLUSIVE (bwrap refused, as expected on this runner) | **34/34 PASS** | INCONCLUSIVE (needs bwrap) |
| reference host (147925053342) | **272 discovered, 272 passed, 0 skipped** | **14/14 PASS** | **34/34 PASS** | **1/1 PASS** |

The scope prerequisite diagnostic, new in Oracle 002, reported `present` (user manager reachable) on both runners.

Oracle 001 memory acceptance, one evidence line per track. Each job runs the test twice, once in the suite and once in the acceptance report:

| Job | Track | Acceptance | Liveness | Δ max / oom / oom_kill | Final peak (bytes) |
|---|---|---|---|---|---|
| regression | a, below limit | passed | finished | 0 / 0 / 0 | 21,389,312 · 21,676,032 |
| regression | b, over limit | passed | finished | 251/10/4 · 186/7/4 | 67,108,864 (= limit) |
| reference | a, below limit | passed | finished | 0 / 0 / 0 | 21,577,728 · 21,397,504 |
| reference | b, over limit | passed | finished | 340/15/4 · 183/7/4 | 67,108,864 · 67,108,864 (= limit) |

Raw logs: `integration_001/evidence/ci-job-147925054231-regression-c97fc3c.log` and `ci-job-147925053342-reference-host-c97fc3c.log`.

Two observations. These are exploratory single runs, not campaign trials:
- The over-limit peak equals `memory.max` exactly in all four runs. The oracle accepts `peak <= limit`, so the bound is met with no margin, as the kernel's limit implies.
- The `max` and `oom` event deltas vary severalfold between runs, from 183 to 340 and from 7 to 15, while `oom_kill` is always 4. No liveness stall occurred in these runs, so they do not reproduce #10's red job.

### 4.1 Later heads of PR #14 (TESTED)

Each later head's full record is in WEAVER_ORACLE_003.md §6 and HANDOFF_TO_RYAN.md. This table covers only the two most recent heads, which this section had not yet recorded.

| Head | Regression (default runner) | Reference host | Suite census (new at `7b32dda`) | Oracle 003 memory verdict |
|---|---|---|---|---|
| `49389a7` (147945307991 / 147945308251) | 338 discovered, 328 passed, 10 skipped | 338/338 | not yet present | PASS on both |
| `4eab47f` (147943668785 / 147943669174) | job **green**, but the report step's memory execution was **INCONCLUSIVE** (stall 2; WEAVER_ORACLE_003.md §6.7) | 338/338 | not yet present | suite PASS; report step INCONCLUSIVE on the default runner |
| `7b32dda` (147951336776 / 147951336719) | 347 discovered, 337 passed, 10 skipped | 347/347 | **PASS** on both: 10 policy skips (bubblewrap unavailable) on the default runner; 0 skips with `--no-skips` on the reference host | PASS on both |

Acceptance on the default runner at `7b32dda`:
- **Aggregate containment:** 63/63 PASS.
- **Namespace isolation:** 5/14 executed, INCONCLUSIVE, because bubblewrap is unavailable on this runner, as at every earlier head.
- **Combined containment:** INCONCLUSIVE, for the same reason.

The reference host passes all three groups.

Corrected tally, `01b8d82` to `3d73a23`: 40 memory executions, **38 PASS, 2 INCONCLUSIVE**, both on the default runner. These are exploratory observations, not a reliability estimate.

At `fa0b581` (147963583443 / 147963583713) both jobs pass, at 379/379 with the identity census PASS, and all four memory executions PASS. The running tally is 44 executions: 42 PASS, 2 INCONCLUSIVE.

At `8c046e2` (147965811516 / 147965811503) the regression job passes. The **reference-host job fails**: its suite passes (399/399, census PASS), but the report step's memory execution is INCONCLUSIVE. This is stall 3, the first on the reference host (WEAVER_ORACLE_003.md §6.8). The corrected gate turned the job red. **Running tally: 48 executions, 45 PASS, 3 INCONCLUSIVE.** `c492950`, `77e8722` and `448aff8` then pass on both runners (402 tests, census PASS, memory PASS ×12), giving **60 executions: 57 PASS, 3 INCONCLUSIVE**.

Raw logs: `integration_001/evidence/ci-job-147943668785-regression-4eab47f-INCONCLUSIVE.log`, `integration_001/evidence/ci-job-1479453079*-49389a7.log`, `ci-job-14795133671*-7b32dda.log`, `ci-job-14795133677*-7b32dda.log`.

## 5. Qualification status

| Property | Status |
|---|---|
| Textual integration of #9–#13 | TESTED, clean |
| Portable regression of the integrated tree | TESTED, 272 discovered, 264 passed, 8 skipped, 0 failed, 0 errors (locally; no cgroup v2) |
| Namespace isolation on this container | TESTED, 14/14 |
| Aggregate and combined containment of the integrated tree | TESTED in CI: PASS on both runners (combined: reference host only) |
| Over-limit liveness stall (#10's red job) | INCONCLUSIVE: not reproduced in 4 further over-limit runs; root cause not established (TASK 003) |
| Oracle 002 behaviour under real scopes | TESTED in CI on the integrated head; PASS |

## 6. Recommendation

The candidate qualifies for **review as a set**. Every gate that can run on GitHub-hosted runners passed on the integrated head. The rest are listed below. If the founder decides to merge, use the order in INTEGRATION_DEPENDENCY_MAP.md. Merging is the founder's decision.

What is still not shown:
- reliability of the containment gate across repeated runs (the proposed 20-attempt campaign, TASK 003);
- a second, independently administered host;
- the cause of the intermittent over-limit stall;
- anything about workloads beyond these synthetic probes.

Later heads: `5ca711e`, `6537422` and `c6b9c6a` pass on both runners. At `61e321b` the regression job failed with an INCONCLUSIVE suite-step memory execution: an **early exit**, not a stall (WEAVER_ORACLE_003.md §6.9). The reference host passed. **Running tally: 76 executions, 72 PASS, 4 INCONCLUSIVE.**
