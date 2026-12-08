# PRAXIS 002 — Phase 0 preparation

Status: **prepared, not authorized.** No live API call has been made and no money has been spent. The live transport refuses to construct until the founder approves the final configuration and data-handling terms, which is the condition set by the close-out directive.

Phase 0 is limited to: 11 development questions × 4 matched arms × 1 run = 44 attempts. Each attempt is capped at 20,000 tokens and US$0.045. The phase has a US$2 absolute ceiling and a one-hour deadline, with identical containment and model settings in every arm. Phases 1 and 2 are not started. Model-generated code is never executed: the harness interprets only the action vocabulary `search`, `lookup`, `delegate` and `answer`.

## 1. Model selection and where the identifier lives

The model is selected provisionally, by the founder, for Phase 0 only; this does not express a preference for its provider. OMNIS stays provider-agnostic, as follows:
- The adapter's prompts, schemas, request view and decoding are provider-neutral.
- One wire class (`AnthropicMessages`) holds everything specific to the provider.
- Another provider means another wire class. Nothing else changes.

**The exact model identifier is not stored in this repository.** It is given at run time (`praxis_live.py manifest --model …`) and recorded in the frozen Phase 0 manifest. That manifest is kept outside the repository, and its digest is what the founder approves. The tests use the placeholder `test-model-1`.

## 2. Pre-live verification

All sources are the provider's official documentation, read on 2026-12-08.

| Item | Status | Evidence / remaining action |
|---|---|---|
| Exact identifier and version guarantee | **Verified.** | The provider's models overview says every model ID is a pinned snapshot, including the dateless IDs used from the 4.6 generation on. The selected model is listed as active, with retirement no sooner than 2027-10-07. Every response is checked against the configured ID (below). |
| Data retention | **Partly verified.** | The API data-retention page says conversation content is not retained by default. The exception is a named set of "Covered Models" that require 30-day retention, and the selected model is not one of them. Zero data retention is arranged per organization, by contract. **Open:** the founder must confirm the commercial terms and any agreement that applies to the billing organization. |
| Training on inputs | **Partly verified.** | The same page says retained data is never used for model training without express permission. **Open:** confirm under the commercial terms that apply to the account. |
| Structured output | **Verified.** | The selected model is in the supported list for `output_config.format` (`json_schema`). Schemas use only supported constructs: `additionalProperties: false` on every object, and no numeric, length or array-size constraints. A test enforces this. A truncated response, or a refusal, may not match the schema, so both fail the attempt. |
| Reasoning-token accounting | **Verified by design.** | Thinking is **disabled**, which the model accepts at effort `high` or below; Phase 0 uses `low`. The output cap (`max_tokens`) bounds all output, including any thinking, and the reservation covers the full cap. If the response reports `output_tokens_details.thinking_tokens > 0`, the run halts. |
| Automatic retries disabled | **Verified.** | The adapter uses the standard-library `urllib`, which has no retry layer, and no SDK. Tests show an HTTP 429, 500 or 529 reaches the transport exactly once. |
| Prospective cost reservation | **Verified offline.** | Before each call the meter reserves the input bound plus the output cap. A failed or unmeasured call is charged the full reservation. A usage overrun halts the run. The token ceiling alone bounds the real cost of any attempt to 20,000 × the output rate, which is below the US$0.045 ceiling at the proposed prices. |
| Model identity on every response | **Verified offline.** | If the response `model` differs from the configured ID, a `StopRun` is raised: the attempt fails and every remaining attempt is recorded as `not_run`. A test shows nothing is sent after a mismatch. |
| Additional billable features disabled | **Verified offline.** | The request has no tools, server tools, caching, streaming, sampling parameters, batch or fallbacks, and sets `service_tier: "standard_only"` (a value confirmed in the API reference). The run halts if a response reports server-tool use, a service tier other than `standard`, tool-use or thinking blocks, or an unexpected stop reason. Cache tokens, if they appear at all, are charged as input. |
| Offline adapter tests | **Done.** | `test_praxis_live.py` has 27 tests; the full suite has 230 tests. No test opens a socket. Wherever a live transport is constructed in a test, its `send` is replaced by a stub that fails. |

## 3. Proposed configuration

The concrete model identifier and the manifest digest are given to the founder in the review conversation; see section 1 for why they are not stored here.

| Setting | Value |
|---|---|
| Endpoint and API version | `/v1/messages`, `anthropic-version: 2026-10-21` |
| Thinking / effort | disabled / `low`, identical for every role and arm |
| Output cap (`max_tokens`) | 1,536 per call |
| Sampling parameters | none sent (the API version rejects them for this model) |
| Structured output | per-role JSON schema (agent/worker step, planner queries, merger answer) |
| Service tier | `standard_only` |
| Tools, caching, streaming | none |
| Retries | 0 |
| Input reservation | ⌈request bytes ÷ 2⌉ + 1,024 tokens. Prompt tokens actually run about one per 3–4 bytes, including the newer tokenizer's roughly 30% higher count, so the margin is about 50% or more. Any shortfall is caught as an overrun, which halts the run. |
| Prices recorded in the manifest | input US$0.10 and output US$0.50 per million tokens, for prompts of 100K tokens or fewer. Every Phase 0 prompt is far below that threshold. Prices must be reconfirmed on the day of approval. |
| Per-attempt budget | 20,000 tokens, 12 tool calls, 120 s, US$0.045 |
| Phase ceiling | US$2.00 (44 × US$0.045 = US$1.98 reserved) |
| Stop rules | 3,600 s deadline, prospective: an attempt starts only if its 120 s ceiling fits. Halt on any `StopRun`, on any reservation overrun, after 3 consecutive failures, or after 6 failures in total. A halt carries across a resume. |

Every role prompt is the same in every arm. A request's prompt depends only on its role and on what the model is shown: the public question text and parts, the query, the observations split into located sentences (`DOC#N`), arm B's notes and the merger's subanswers. The model is never shown the run, the arm, the question type or the reference answer. Arm B's memory is taken from what was actually observed, never from the model's output. A test checks that the request bodies are the same across runs.

The prompts ask every arm to state claims in the words of their source sentences where possible. This is a preregistration choice. Arm D's verbatim verifier rejects paraphrase, so without this instruction arm D would abstain almost everywhere. With it, the verifier's cost to recall is still measured, through recall and `complete_and_supported`. The instruction applies equally to all arms.

## 4. Offline rehearsal

`praxis_live.py rehearse` runs the whole of Phase 0 through the real adapter, prompts, reservations and stop rules. Responses come from a simulated provider that decodes each request body, lets the synthetic development model decide, and returns well-formed responses with byte-estimated usage. It never opens a socket.

| | |
|---|---|
| Attempts | 44 (34 answered, 10 abstained; 0 failed, budget-exhausted or not run) |
| Calls through the adapter | 144 |
| Largest attempt | 5,316 tokens charged (ceiling 20,000) |
| Simulated cost | US$0.018 (reserved ceiling US$1.98) |

This rehearsal tests the plumbing and the budget arithmetic at real prompt sizes. It says nothing about how a live model will behave or perform.

## 5. Cancellation and financial tests (`test_praxis_live.py`)

- **Identity mismatch:** after one call the phase halts. The remaining 43 attempts are recorded `not_run`, and nothing more is sent.
- **Failure limits:** three consecutive failures halt the phase, with exactly three calls sent. A configurable total-failure limit also halts it.
- **Reservation overrun:** the attempt ends `budget_exhausted` with the overrun recorded, and the phase halts.
- **Deadline:** an attempt that cannot finish before the deadline is never started.
- **Resume:** a halt recorded in the log stops a resumed run, so the run cannot be restarted past it.
- **Refusal, truncation and HTTP 429/500/529:** each fails the attempt and is sent only once.
- **HTTP 401/403, missing API key, server-tool use, priority tier, unexpected content blocks or stop reason, or thinking tokens while thinking is disabled:** each halts the run. A missing key halts before anything is sent.
- **Charging:** a failed call, or a response with no usage, is charged the full reservation, and cache tokens are charged as input.
- **Live gate:** `HttpsTransport` refuses to construct unless the frozen manifest's digest is given both as an argument and in `OMNIS_PRAXIS_LIVE`. Five mismatching combinations are refused.
- **No model records in the repository:** the command line refuses to write a manifest or log inside the repository.

## 6. Still open before any live call

1. **Founder approval of the configuration in section 3 and of the manifest digest.** The digest is given in the review conversation. It covers the code, prompts, schemas, prices, budgets and stop rules.
2. **Data handling:** written confirmation of the commercial terms (retention, training and any zero-data-retention agreement) for the organization that will be billed.
3. **Prices reconfirmed** on the day of approval, from the official pricing page.
4. **API key** provisioned as a network secret for the inference host only. It is requested only after approval, and never stored in the repository, a log or the manifest.
5. **Containment:** the model client currently runs in the harness process. The proposal's requirement that it run under the same WEAVER containment profile on the reference host, with exactly one inference host allowed, is not yet met for live runs. Because no model output is executed, the risk is egress and credential scope, not code execution. This item is still to be decided: either accept in-process execution with a one-host network allowlist for Phase 0, or require containment.
6. **Billing reconciliation** after the run, against the results log. Usage is recorded normalized (input including cache, and output), not as the raw provider object. The raw object could be added if the founder wants it.

## 7. Constitutional reconciliation task: OEI-013 to OEI-021 (not started)

This repository defines OEI-001 to OEI-012 (EVIDENCE_004.md). Higher numbers appear only as citations, with no wording:
- OEI-013, OEI-014, OEI-017 and OEI-019 are cited in INTEGRITY_001.md, introduced in commit f11307c;
- OEI-013 and OEI-021 are mentioned in LOGOS_001.md;
- OEI-015, OEI-016, OEI-018 and OEI-020 do not appear at all.

The task, for a future increment:
1. Obtain the original OMNIS research records that define OEI-013 to OEI-021 from the founder, with their provenance: source, date and author.
2. Record each principle's wording verbatim, with its provenance, and **do not reconstruct wording from assumptions or from how it is cited here.**
3. Check each existing citation in INTEGRITY_001.md against the recovered wording, and record any mismatch as a correction.
4. Only then confirm the next free number and decide on formal adoption of the candidate recorded as OEI-022 (LOGOS_001.md).

Until this is done, OEI-022 remains a candidate identifier only. LOGOS 001 is preserved and not implemented, and the exact-quotation verifier remains the baseline.

## 8. Readiness

**Engineering:** ready for review. The adapter, enforcement, stop rules and gate are implemented and tested offline, and the full Phase 0 runs end to end without a network.

**Live execution:** **not ready.** Items 1–4 of section 6 are founder actions. Item 5 needs a decision.
