# PRAXIS 002: bounded live-inference authorization proposal

Status: **proposal only, nothing authorized.** No API key has been requested, no provider contacted and no paid call made. `praxis.LiveModel` refuses to construct. Nothing here takes effect until the founder approves each parameter in writing. Approval of one phase does not extend to the next.

## 1. Provider and model

| Parameter | Proposal |
|---|---|
| Provider | One provider, chosen by the founder. |
| Model version | One exact, dated model snapshot, never a floating alias that can change under a running experiment. It is recorded in the manifest with the provider's response model field, and the run stops if that field ever differs. |
| Sampling | Fixed temperature and maximum output per call, recorded in the manifest. The seed is passed where the provider supports it. Otherwise non-determinism is measured by the k repeated runs, not assumed away. |
| Same model for every arm and role | Planner, worker, merger and single agent all use the one snapshot and the one set of settings. |

The adapter is written against the provider's documented request format as a `LiveModel` subclass with the same `describe()` and `complete(request)` interface as `SyntheticModel`. It is reviewed before it is enabled. Its output passes through the same `check_answer` and action-vocabulary checks; anything else is a recorded failure.

## 2. Data handling and privacy

- **Sent to the provider:** the frozen source snapshot passages a model retrieves, the question text and parts, and the harness's structured requests. Nothing else.
- **Never sent:**
  - reference answers;
  - scores, judgments or the unblinding key;
  - credentials;
  - private research records, journals, checkpoints, nonces or commitments;
  - any repository content outside the snapshot.
- The held-out questions are exposed to the provider when they are run. Prefer a provider account with zero data retention and no training on inputs, and confirm the terms in writing. Treat the held-out set as spent after one preregistered run.
- Snapshot content must be licensed for this use and must contain no personal data.
- **Credentials:** a single API key, held as a network secret in the run environment, injected by the proxy for the provider host only. It is never in the repository, never in logs and never in a manifest. It is revoked after the run.
- **Logs:** prompts and responses are written to the results log and kept under the same access control as the held-out set until the results are released.

## 3. Ceilings (per attempt, identical for all arms)

| Parameter | Proposal | Enforced by |
|---|---|---|
| Model tokens (input + output, all calls in the attempt) | 20,000 | `Budget.tokens` and `Meter` |
| Maximum output per model call | 1,024 tokens | adapter request parameter |
| Tool calls | 12 | `Budget.tool_calls` |
| Wall-clock time | 120 s | `Budget.seconds` |
| Cost | US$0.05, using the provider's published per-token prices recorded in the manifest | `Budget.cost_usd` |

**Enforcement is prospective.** Before every call, the harness reserves the call's worst case at the manifest's prices: the input count plus the output cap, which covers reasoning tokens. It makes the call only if that reservation fits what remains (`Meter.call`).

Afterwards, actual input, output and reasoning tokens are charged. Two cases are charged the full reservation:
- a failed request;
- a response with missing or invalid usage.

Usage above the reservation is recorded as an adapter fault and ends the attempt. Hitting any ceiling ends the attempt as `budget_exhausted`, and the attempt stays in the denominator.

The live adapter must also:
- disable the provider client's automatic retries, so every billable request passes through the meter;
- set the provider's own maximum-output parameter to the output cap;
- pass the remaining time as the request timeout;
- record the provider's reported usage fields, including reasoning tokens, verbatim.

After each phase the provider's billing record is reconciled against the results log. Any difference is reported.

**Is US$0.05 per attempt realistic?** This must be checked for the chosen model before approval. At the chosen model's published prices, compute:
- the cost of the 20,000-token ceiling as all input;
- the same as all output;
- the cost of a typical attempt (about six calls for arms C and D).

If the token ceiling costs more than US$0.05 at output prices, the cost ceiling, not the token ceiling, will end long attempts. That is acceptable only if it is stated in the manifest.

The synthetic runs use about 300–550 tokens per attempt. That figure is not a guide to live usage.

## 4. Total cost and phases

Each phase needs its own approval. The cap is a hard stop, computed from the metered prices and checked after every call.

| Phase | Scope | Attempts | Hard cap |
|---|---|---|---|
| 0. Smoke | Development fixtures (11 questions), 1 run, 4 arms, per-attempt cost ceiling US$0.045 so that 44 × 0.045 = US$1.98 fits the cap | 44 | US$2 |
| 1. Development | Development set (~30 questions), 3 runs, 4 arms | 360 | US$20 |
| 2. Held-out | Held-out set (≥ 100 questions), 3 runs, 4 arms, frozen manifest | ≥ 1,200 | US$60 + 10% contingency for the actual question count, fixed in the manifest |

The phase cap is in the manifest (`cost_cap_usd`) and is enforced prospectively. An attempt starts only if the spend so far plus its full ceiling fits. Otherwise it is recorded as `not_run` and counts as a failure. The worst case is the per-attempt cost ceiling times the number of attempts, so each cap is reachable only if every attempt hits its ceiling. The proposed caps sit at or above that bound for phases 0 and 1. For phase 2 the cap is set from the final question count before freezing.

## 5. Tools and execution

- **Tools:** only `search` and `lookup` over the frozen snapshot through the GUARDIAN Broker, at most 5 results per call. Models have no web access, no file system and no code execution.
- **No execution of model-generated programs.** The harness interprets a fixed action vocabulary as data. Model text is never evaluated, compiled, run or passed to a shell.
- The model client for every arm runs under the same WEAVER `isolation='required'` and `containment='required'` profile on the reference host, so containment does not differ between arms.

## 6. Network permissions

- Exactly one outbound host: the provider's inference API endpoint, through the egress proxy. Nothing else is added to the allowlist.
- No package installation during the run.
- No other host is contacted, and any refused connection is logged.
- Workers have no network access themselves. Only the trusted harness process makes provider calls.

## 7. Deadlines

- Phase 0 completes within 1 hour of starting.
- Phase 1 completes within 24 hours.
- Phase 2 completes within 72 hours.
- Each phase's results are reported within 7 days of its completion, whatever the outcome.

Unrun attempts at a deadline are recorded as `unanswered` and reported.

## 8. Cancellation and stop conditions

The run stops immediately, keeping every recorded attempt and reporting the stop as a deviation, when any of these occurs:

1. The phase's cost cap is reached.
2. The provider reports a model version different from the one in the manifest.
3. Any connection is attempted to a host other than the provider endpoint.
4. More than 20% of the first 40 attempts are `failed` (for example a malformed action or provider error), which indicates an adapter fault rather than model behaviour.
5. A provider rate limit or outage lasts more than 30 minutes.
6. Credentials, private material or reference answers appear in a request.
7. The founder, or the reviewer controlling the held-out set, says stop.
8. The deadline passes.

After a stop, attempts are never re-run selectively. Continuing requires a new authorization and is reported as a deviation.

## 9. What approval would cover

Approval would cover only the phase and parameters approved, on the reference host, with the frozen manifest. It would not cover:
- other models;
- web access;
- code execution;
- persistent deployment;
- any change to host security policy.

## Phase 0 preparation (done; nothing run)

- `praxis.PHASE0` holds the proposed Phase 0 settings: 1 run, US$2 cap, and per-attempt ceilings of 20,000 tokens, 12 tool calls, 120 s and US$0.045.
- `test_praxis.py` runs a dry rehearsal with a priced synthetic model:
  - all 44 attempts run;
  - none is `not_run`;
  - recorded spend stays under the cap.
- A provider adapter has not been written. It is written only after the provider and model are chosen, and reviewed before use.

## Decision requested

To approve, the founder:
- chooses the provider and the exact model version;
- confirms the data-handling terms;
- approves or amends the per-attempt ceilings, the phase 0 cap and its deadline.

Phases 1 and 2 are decided after the phase 0 report.

## Phase 0 readiness checklist

Each item must be done and recorded before the first paid call. ☐ = open. Status of each item after Phase 0 preparation: [PRAXIS_002_PHASE0.md](PRAXIS_002_PHASE0.md).

**Decisions (founder)**
- ☐ Provider and exact model version chosen. Confirm against the provider's model listing that the identifier is a fixed snapshot, not an alias.
- ☐ Prices recorded from the provider's official pricing page on the day of approval: input, output, reasoning-token billing and any long-context tier.
- ☐ Data handling confirmed in writing: retention period, no training on inputs, and zero-data-retention eligibility where it is required.
- ☐ Phase 0 spend of US$2 approved, with a deadline.

**Configuration (manifest)**
- ☐ Thinking or reasoning mode and effort level fixed, and identical for every role and arm. Sampling parameters the provider no longer accepts are left out, and the omission is recorded.
- ☐ Output cap per call (the adapter's `max_output_tokens`) set. It must cover reasoning tokens where the provider bills them as output.
- ☐ Worst-case cost per call at that cap checked: input estimate plus the cap, times prices. It must leave room for about six calls within the US$0.045 per-attempt ceiling, or the cap must be lowered.
- ☐ Input count from the provider's token-counting endpoint, or a conservative estimate whose error is measured on the development set.

**Adapter (code, reviewed before use)**
- ☐ A `LiveModel` subclass implementing `count_input`, `max_output_tokens`, `describe` and `complete(request, timeout)`.
- ☐ The client's automatic retries are disabled, so every billable request passes through the meter.
- ☐ The provider's maximum-output parameter is set to the cap, and the remaining time is passed as the timeout.
- ☐ Responses are constrained to the action vocabulary by structured output where available, and validated by the harness regardless.
- ☐ The run stops if the provider's response names a model other than the manifest's.
- ☐ Reported usage, including reasoning tokens, is recorded verbatim. Missing usage is charged at the reservation (already enforced).
- ☐ Offline tests against prerecorded provider responses, with no network access.

**Environment**
- ☐ The API key is held as a network secret for the provider host only: never in the repository, logs or manifest. Requested only after approval.
- ☐ The network allowlist has exactly one inference host.
- ☐ The model client runs under the same WEAVER containment profile for every arm, on the reference host.

**Run and after**
- ☐ The manifest is frozen, and its digest is recorded before the first call.
- ☐ Stop conditions are monitored (section 8).
- ☐ After the run, the provider's billing record is reconciled against the results log.
- ☐ The report is published within 7 days, whatever the outcome.
