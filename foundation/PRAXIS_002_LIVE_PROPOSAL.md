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

Each ceiling is checked before and after every model call. Hitting one ends the attempt as `budget_exhausted`, and the attempt stays in the denominator.

## 4. Total cost and phases

Each phase needs its own approval. The cap is a hard stop, computed from the metered prices and checked after every call.

| Phase | Scope | Attempts | Hard cap |
|---|---|---|---|
| 0. Smoke | Development set, 1 run, 4 arms (10 questions) | 40 | US$2 |
| 1. Development | Development set (~30 questions), 3 runs, 4 arms | 360 | US$20 |
| 2. Held-out | Held-out set (≥ 100 questions), 3 runs, 4 arms, frozen manifest | ≥ 1,200 | US$60 + 10% contingency for the actual question count, fixed in the manifest |

The worst case is the per-attempt cost ceiling times the number of attempts, so each cap is reachable only if every attempt hits its ceiling. The proposed caps sit at or above that bound for phases 0 and 1. For phase 2 the cap is set from the final question count before freezing.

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

## Decision requested

To approve, the founder:
- chooses the provider and the exact model version;
- confirms the data-handling terms;
- approves or amends the per-attempt ceilings, the phase 0 cap and its deadline.

Phases 1 and 2 are decided after the phase 0 report.
