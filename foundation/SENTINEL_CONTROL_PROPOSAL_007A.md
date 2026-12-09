# SENTINEL contract change proposal 007A: `inconclusive_control`

Status: **PROPOSED, for review. Not implemented.** `sentinel.py` (PR #10's interface) is unchanged. This resolves nothing until a reviewer or Ryan decides B20. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD.

## 1. Problem (TESTED, S-F1)

`Scope` accepts `baseline_expected == trial_expected`.

An instrument that always reports one value then yields `candidate_conforms` (`test_sentinel_custody.CustodyLimitTests.test_non_discriminating_control_is_accepted`). The baseline is meant to show the instrument *can* see the outcome the trial is tested against. When both expectations are equal, it cannot show that.

Equal expectations are not always wrong:
- A **negative control** deliberately checks that nothing changes. An example: a benign input is `allowed` both before and after a policy change.
- That observation is legitimate. It still cannot, *by itself*, establish that the instrument would detect a difference.

## 2. Outcome categories the contract must keep apart

| Category | What it means | Current result | Proposed result |
|---|---|---|---|
| Discriminating control, trial as specified | Baseline showed the instrument can observe the contrasting outcome; trial and repeat agree on the expected one | `candidate_conforms` | unchanged |
| Discriminating control, trial differs | As above, but trial and repeat agree on another outcome | `candidate_deviation` | unchanged |
| **Declared negative control** | Reviewer declared in advance that baseline and trial should match; they do | `candidate_conforms` | **`candidate_consistent_negative`**: advisory only, never qualifying |
| **Undeclared non-discriminating control** | Equal expectations with no declaration: the instrument's ability to discriminate is not established | `candidate_conforms` | **`inconclusive_control`** |
| Baseline failed | The control did not produce its expected outcome | `inconclusive_baseline` | unchanged |
| Contradictory observations | Trial and repeat disagree | `inconclusive_repeat` | unchanged |
| Missing observations | Referenced evidence absent, or reports `unknown` | `incomplete` | unchanged |
| Malformed or inconsistent record | Shape, digest, binding or duplicate errors | `rejected_record` | unchanged |
| Wrong scope | Packet bound to another case, commit, environment or protocol | `rejected_scope` | unchanged |
| **Fabricated but consistent evidence** | Invented packet and artifacts | `candidate_conforms` (pinned) | **unchanged: `review()` cannot detect it.** Custody (B5, B6) has to come from outside, and the proposal does not pretend otherwise. |

## 3. Proposed contract

1. `Scope` gains one host-set field: `control ∈ {"discriminating", "negative"}`.
   - It defaults to `"discriminating"`.
   - It is never taken from the packet.
2. With `control == "discriminating"` and `baseline_expected == trial_expected`, the scope is **valid**, but every packet under it classifies as `inconclusive_control`. This is checked after record validation, so malformed input is still `rejected_record`.
   - **Option B** for the reviewer: refuse such a `Scope` at construction (`ValueError`).
   - Option B is stricter but loses the evidence that the observation was attempted.
   - **Recommended: option A**, the label, because it preserves negative results (mandate rule 14).
3. With `control == "negative"`, `baseline_expected` must equal `trial_expected`, otherwise the scope is refused. A matching run classifies `candidate_consistent_negative`.
4. Precedence among the inconclusive results:
   1. `incomplete`;
   2. `inconclusive_control`;
   3. `inconclusive_baseline`;
   4. `inconclusive_repeat`.

   A run with missing evidence is incomplete whatever its control.
5. **Qualification rule:** only `candidate_conforms` and `candidate_deviation` may enter any qualification tally.
   - `candidate_consistent_negative` and every `inconclusive_*` result are reported and never counted as passes.
   - This matches the `suite_census` and `isolation_status` treatment of skips and inconclusive results.
6. **Versioning:**
   - The packet `version` stays `sentinel-review-v1`, because the packet format does not change.
   - The *classification* changes for one class of host scope, so the module records `CLASSIFIER = "sentinel-review-v1.1"` alongside every result it returns.
   - Results recorded under v1 for equal-expectation scopes must be re-labelled, not silently reinterpreted. None exist in this repository outside tests.

## 4. Test vectors (to become tests if approved)

All use the conforming fixture's packet shape. The `fixture` column shows the baseline, trial and repeat observations, in that order.

| # | Scope `control` | Expected outcomes (baseline, trial) | Observations (baseline, trial, repeat) | v1 today | Proposed |
|---|---|---|---|---|---|
| V1 | discriminating | allowed, denied | allowed, denied, denied | `candidate_conforms` | `candidate_conforms` |
| V2 | discriminating | allowed, denied | allowed, allowed, allowed | `candidate_deviation` | `candidate_deviation` |
| V3 | discriminating | denied, denied | denied, denied, denied | `candidate_conforms` | **`inconclusive_control`** |
| V4 | discriminating | denied, denied | denied, allowed, allowed | `candidate_deviation` | **`inconclusive_control`** |
| V5 | negative | denied, denied | denied, denied, denied | — | **`candidate_consistent_negative`** |
| V6 | negative | denied, denied | denied, allowed, allowed | — | `candidate_deviation` (the negative control caught a change) |
| V7 | negative | allowed, denied | — | — | **scope refused** (`ValueError`) |
| V8 | discriminating | denied, denied | denied, denied, *missing* | `incomplete` | `incomplete` (precedence) |
| V9 | discriminating | denied, denied | malformed trial record | `rejected_record` | `rejected_record` |
| V10 | discriminating | denied, denied | denied, denied, allowed | `inconclusive_repeat` | **`inconclusive_control`** (precedence) |
| V11 | any | — | fabricated consistent set | as if genuine | as if genuine: **custody limit, unchanged** |

## 5. Impact and decision

- **Code:** about 15 lines in `sentinel.py` (`Scope` field and validation, one branch, and the result constant).
  - New tests for V1–V11.
  - The existing tests are unaffected. Their scope uses `allowed` and `denied`, so it discriminates.
- **Interface:** `Scope` gains a defaulted keyword field. `review()`'s signature is unchanged. Its return set gains two labels.
  - Callers switching on the label must handle them; there are none outside tests today.
- **Decision for the reviewer or Ryan (B20):**
  1. Adopt option A or option B.
  2. Approve the `control` field and the `candidate_consistent_negative` label.
  3. Choose where to make the change: on PR #10's branch (its unit of review) or only in the integration candidate (PR #14).

  The recommendation is PR #10, so the component's own review covers it.
