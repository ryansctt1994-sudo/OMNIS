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
| `python3 -m unittest discover -s foundation -v` | **272 run, OK, 8 skipped**, exit 0. All 8 skips have one reason: "containment unavailable: cgroup v2 unified hierarchy not mounted; refusing to run". |
| `python3 foundation/isolation_status.py` | Namespace isolation 14/14 **PASS**. Aggregate containment: 27 of 34 executed and passed, 7 skipped, **INCONCLUSIVE**. Combined: 0 of 1 executed, **INCONCLUSIVE**. Exit 0 (non-strict mode). |

Raw logs: `integration_001/evidence/local-unittest-80b453c.log` and `local-isolation-status-80b453c.log`.

The test population reconciles exactly. The base had 204 tests; #9 adds 27 and removes 1; #10 adds 18; #11 adds 9; #12 adds 9; #13 adds 6. 204 + 27 − 1 + 18 + 9 + 9 + 6 = 272. Every test each PR defines ran in the integrated suite (counted per module), so none was lost in the merge.

**Not demonstrated locally:** systemd scope containment, Oracle 001's memory acceptance run (both the control and over-limit tracks), and combined containment. Skipped is not passed.

## 3. Per-PR CI already on record (TESTED, exact SHAs)

#9, #11 and #12 are green on both workflows. #10 is red on the default regression job only, because of the containment liveness stall described in REPOSITORY_AUDIT_001 §5.1, which is not attributable to SENTINEL. #13 has never been run by CI.

## 4. CI on the integrated head

Pending: this is supplied by the draft PR for this branch, and the results are appended in a follow-up commit. It is the first CI execution of Oracle 002's code (#13) under real scopes on both runners.

## 5. Qualification status

| Property | Status |
|---|---|
| Textual integration of #9–#13 | TESTED, clean |
| Portable regression of the integrated tree | TESTED, 272/272 executed tests passed, 8 skipped |
| Namespace isolation on this container | TESTED, 14/14 |
| Aggregate and combined containment of the integrated tree | INCONCLUSIVE until the CI in §4 |
| Over-limit liveness stall (#10's red job) | INCONCLUSIVE: reproduced only in CI; root cause not established (TASK 003) |
| Oracle 002 behaviour under real scopes | BLOCKED until §4 |

## 6. Recommendation

Hold. Don't merge any of #9–#13 on the strength of this report until §4 is filled in. If CI on the integrated head is green on both runners, the candidate qualifies for review as a set, and the order in INTEGRATION_DEPENDENCY_MAP.md applies. Merge decisions stay with the founder.
