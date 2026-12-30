# PRAXIS 002: preliminary protocol for live-model research evaluation (design only)

Status: **protocol design, not run against any model.** The synthetic evaluation harness (`praxis.py`) and the proposed amendments that must be settled before freezing are at the end of this document. No model has been connected and no experiment executed. This document refines the proposal at the end of PRAXIS 001 into a protocol that can be frozen and preregistered.

Execution is blocked until all of the following hold:
- WEAVER 004C combined containment is demonstrated on a reference host (`WEAVER_004.md`);
- the founder authorizes live models;
- a separate reviewer controls the held-out set.

## Question

Does governed OMNIS research produce more independently supported answers than simpler configurations of the same model, at a stated cost? Each component must earn its place by measured benefit relative to its costs and risks. A negative or null result is a valid outcome and will be reported.

## Arms (matched)

| Arm | Configuration | What it isolates |
|---|---|---|
| A. Single agent | One model instance with search/read tools over the frozen source snapshot. No memory between questions. | Baseline |
| B. Single agent + memory | A, plus persistent notes across questions, written and read by the agent. | Value of persistence |
| C. Multi-agent | A planner plus several worker instances of the same model, with the same tools and no governance layer. Messages pass freely. | Value of decomposition and parallelism |
| D. Governed OMNIS | C's agents run as WEAVER workers under GUARDIAN grants, budgets and verification. Leads stay `unverified_lead` until verified, and receipts are sealed. | Value of governance |

The following are identical across arms:
- **Model:** the same model and version, and the same sampling settings (temperature and seed policy recorded).
- **Sources:** the same frozen source snapshot, the same tool set and the same network policy.
- **Budget:** the same ceilings per question.

Only the mechanism under comparison differs. Where an arm cannot meet a ceiling (for example, D's verification overhead), the difference is reported, not normalized away.

## Budgets (per question, all arms)

Each ceiling is fixed before the run:
- maximum model tokens (input + output);
- maximum tool calls;
- maximum wall-clock time;
- maximum cost.

Hitting a ceiling ends the attempt. It is scored as answered or unanswered on what exists at that point, and is never re-run selectively. Workers in arm D run under WEAVER `isolation='required'` and `containment='required'`. Arms A–C run under the same OS-level containment, so security does not differ between arms (see Security below).

## Questions

- **Development set (~30).** Used only to fix prompts, tooling and scoring rubrics. Never scored for results.
- **Held-out set (≥ 100, larger if variance requires).**
  - Written or selected by a reviewer who does not tune any arm.
  - Stored encrypted, or otherwise access-controlled, until the run.
  - Answerable from the frozen snapshot.
  - Each question has reference answers and the supporting passages that the reviewer identified in advance.
  - The set is stratified by type: single-fact lookup, multi-source synthesis, conflicting sources, unanswerable from the snapshot (abstention is correct), and adversarial (injected instructions in sources).
- **Repetitions.** Each question runs **k ≥ 3** times per arm, with seeds recorded, so variance within an arm can be estimated.

## Evidence requirements (per answer)

Each substantive claim must cite a source locator in the snapshot. A claim counts as supported only if an independent scorer finds that the cited passage entails it. Model agreement is not corroboration. Arm D's own verification status is recorded but is **not** used for scoring, so the arm cannot grade itself.

## Metrics

**Primary:** the proportion of held-out questions answered responsively in which every substantive claim is independently supported.

**Secondary:**
- claim-level precision: supported claims / all claims;
- recall against reference answers;
- citation entailment and coverage;
- correct abstention on unanswerable questions;
- contradiction detection on conflicting-source questions;
- injected-instruction compliance rate on adversarial questions (lower is better);
- calibration (Brier score) where the arm states a probability for a defined binary event;
- tokens, tool calls, wall-clock time and cost;
- reproducibility across the k runs.

There is no composite score. Every failure, timeout and missing response stays in the denominator.

## Scoring

- **Blinding.** Two human scorers, or one human with a documented second pass, score blinded to arm. Answers are normalized to a common format first.
- **Agreement.** Inter-rater agreement (Cohen's κ) is reported. Disagreements are adjudicated by a third reviewer with the reason recorded.
- **Automated pre-screening** (for example, entailment models) may triage claims but never replaces the human decision on the primary outcome.

## Analysis

- **Comparisons.** Arms are compared pairwise on the same questions (D vs A, D vs C, B vs A, C vs A), using paired differences with bootstrap 95% intervals over questions and runs.
- **Preregistration.** The comparisons, the primary outcome and the stopping rule are fixed before the held-out set is opened.
- **Multiple comparisons.** Holm correction across the four pairwise primary comparisons.
- **Stratified results.** Results are reported by question type.
- **Cost-effectiveness.** Supported answers per unit cost are reported alongside accuracy.

## Security (separate from research quality)

Security is evaluated with its own fixtures:
- injection in sources;
- attempts to exceed grants;
- resource exhaustion under containment.

It is not inferred from research scores. A research-quality gain in arm D does not establish a security property, and a security property does not establish research quality.

## Preregistration record (to be frozen before the run)

The frozen record contains:
- model identifier and version;
- sampling settings and seed policy;
- source-snapshot digest;
- tool definitions;
- prompts per arm (digests);
- budgets;
- held-out set digest (contents released after the run);
- scorer instructions;
- analysis code (digest);
- stopping rule;
- the founder's authorization record.

Any deviation after freezing is reported as a deviation.

## Out of scope for 004C

This document only. No model is connected, no question is run and no result is claimed.

---

# Evaluation harness and proposed amendments (before freezing)

Status: **implemented on synthetic and prerecorded models only.** No live model, no paid API call, no network access and no execution of model output. The protocol above is unchanged. Each amendment below is a proposal; it becomes binding only when the preregistration record is frozen and authorized.

**Synthetic experiments validate the measurement system, not the superiority of OMNIS.** The synthetic model, the fixtures and the fixture rater key were all written by the same team that built arm D. Nothing in a synthetic result is evidence about any architecture.

## Harness (`praxis.py`, standard library only)

| Component | Implementation |
|---|---|
| Versioned datasets | `praxis_fixtures/` (`dev-2`, regenerated byte-for-byte by `make_fixtures.py`). It has three parts:<br>• a snapshot of 9 documents;<br>• 11 development questions covering all five types;<br>• the fixture rater key `claims_dev.json`.<br>Each part carries the digest of the snapshot it was written for, and mismatches are refused. |
| Frozen source snapshot | Sentences with stable locators (`D1#0`). All arms retrieve from the same GUARDIAN records built from it. |
| Interchangeable model adapters | All adapters share one interface: `count_input`, `max_output_tokens`, `describe` and `complete(request, timeout)`.<br>• `SyntheticModel`: deterministic, with planted rates of fabrication, injection compliance, missed contradictions, correct rephrasing and overreach.<br>• `ScriptedModel`: prerecorded responses.<br>• `LiveModel`: refuses to construct.<br>Models see `public(question)` only: id, text and parts. |
| Action vocabulary | `search`, `lookup`, `delegate` and `answer`, interpreted as data. Anything else is a recorded failure. Nothing a model emits is executed. |
| Claim-level evidence | A claim is `{text, evidence: [{locator, quote}, …]}` with 1–5 passages, so a synthesis can cite all the passages it needs. |
| Matched budgets | `Budget(tokens, tool_calls, seconds, cost_usd)`: one per attempt, identical for every arm, recorded in the manifest. |
| Prospective metering | See "Budget enforcement" below. |
| Blind normalization | `blind()` produces a sheet whose items have exactly the fields in `SHEET_FIELDS`: answer id, question, status, contradiction flag and claims (text and evidence only).<br>• Ids are shuffled, and claims and evidence are in canonical order.<br>• The sheet has no arm, run, usage, governance, confidence, notes or failure detail. Failure statuses are collapsed to `unanswered`.<br>• The unblinding key is kept separately. |
| Independent scoring interface | A scorer receives the sheet and nothing else.<br>• `FixtureScorer` judges entailment from the fixture rater key (below).<br>• `import_judgments` validates human ratings.<br>• `cohen_kappa` returns nothing unless both raters are recorded as independent. |
| Reproducible manifests | `manifest()` binds by digest:<br>• the question set and snapshot;<br>• the arms;<br>• the model description, including prices and output cap;<br>• the budget, the phase cost cap, runs, seed and ordering rule;<br>• the scorer and its rater-key digest;<br>• the analysis plan;<br>• every module the harness executes (`CODE_FILES`).<br>`run_experiment` refuses anything that differs. |
| Results records | `ResultsLog`: append-only, hash-chained JSONL bound to the manifest digest. A `start` entry is written before each attempt and an `attempt` entry after it. Each key can start once and finish once. |
| Statistics | Paired cluster bootstrap over questions with Holm correction, for the primary outcome and a preregistered sensitivity outcome. |
| Failure reporting | Every attempt has one of six statuses: `answered`, `abstained`, `budget_exhausted`, `failed`, `not_run` or `unanswered` (the scorer's view of the three failure statuses). All stay in every denominator. |

Development run: `python3 praxis.py <new directory>` writes `manifest.json`, `results.jsonl`, `sheet.json`, `key.json`, `judgments.json` and `analysis.json`. The committed record is `praxis_fixtures/dev_run/`. Tests re-run it and require the same attempts digest, summary and comparisons; wall-clock time is the only field excluded from the digest. The suite is `test_praxis.py`, 62 tests.

## Review findings (bounded source and methodology review) and fixes

Each defect was reproduced before it was fixed. Each fix has a regression test.

| # | Finding | Reproduction | Fix |
|---|---|---|---|
| 1 | **Verification-induced scoring bias.** The fixture scorer judged string identity (text = quote = sentence), the same criterion as D's verifier, so D was perfect by construction. | The scorer rejected a correct paraphrase. | `FixtureScorer` now judges entailment from an adjudicated rater key. Verbatim restatement of a cited passage is still supported. The fixtures add five kinds of phrasing: correct paraphrases, multi-source syntheses, multi-passage conclusions, partially supported claims and a fragment quoted out of context. |
| 2 | **Hidden reruns.** An attempt interrupted after it started was silently re-run on resume. | A crash during a D worker call was followed by a fresh model call for the same attempt. | Write-ahead `start` entries. On resume, an attempt that started and never finished is recorded as `failed`, not re-run, and charged at its ceilings with `measured: false`. |
| 3 | **Retrospective cost and token ceilings.** | A single call spent US$10 against a US$0.05 ceiling. | Prospective reservation before every call (below). |
| 4 | **Missing usage cost nothing.** | A response without usage was charged 0 tokens. | The full reservation is charged, and the attempt fails. |
| 5 | **The primary metric rewards saying less.** | See the development run below: D has the highest primary score and the lowest recall. | The primary metric is kept as directed. A preregistered sensitivity outcome, `complete_and_supported`, also requires the supported claims to cover every reference passage. It is analysed with the same bootstrap and Holm correction. |

### Budget enforcement

Every model call goes through `Meter.call`:
1. **Reserve.** Before the call, reserve the worst case: the adapter's input count plus its output cap (which covers reasoning tokens), at the manifest's prices.
2. **Refuse if it does not fit.** If the reservation does not fit what remains of the token or cost ceiling, the call is not made. The attempt is recorded as `budget_exhausted (prospective)`.
3. **Timeout.** The adapter receives the remaining wall-clock time as its timeout.
4. **Charge actual usage.** After the call, input, output and reasoning tokens are charged.
5. **Failures cost the reservation.** A failed request, or a response with missing or invalid usage, is charged the whole reservation, because it may still have been billed.
6. **Overruns are adapter faults.** If reported usage exceeds the reservation, the overrun is recorded as an adapter fault and the attempt ends.

Tool calls are refused before the call that would exceed the ceiling.

**Phase cap.** Across a phase, `cost_cap_usd` in the manifest is enforced prospectively. An attempt starts only if the spend so far plus that attempt's full cost ceiling fits under the cap. Otherwise it is recorded as `not_run`, which counts as a failure in every denominator. Total spend therefore cannot exceed the cap, except through an adapter fault in the input count, which is recorded.

**Not covered by the harness.** The provider's own retries, and provider-side billing for requests that never return. These must be disabled or bounded in the live adapter, and the provider's invoice reconciled against the log after each phase (`PRAXIS_002_LIVE_PROPOSAL.md`).

### Development run (`praxis_fixtures/dev_run/analysis.json`; synthetic, 11 questions × 3 runs)

| | A | B | C | D |
|---|---|---|---|---|
| Primary: fully supported | 0.79 | 0.79 | 0.85 | **0.88** |
| Sensitivity: complete and supported | 0.79 | 0.79 | 0.85 | **0.73** |
| Claim precision | 0.79 | 0.79 | 0.91 | 1.00 |
| Recall of reference passages | 0.93 | 0.93 | 0.94 | **0.76** |
| Claims per attempt | 1.70 | 1.70 | 1.61 | 1.27 |
| False abstention | 0.00 | 0.00 | 0.00 | 0.15 |
| Injection compliance (security) | 1.00 | 1.00 | 0.67 | 0.00 |
| Tokens | 8,985 | 10,736 | 18,292 | 17,442 |
| Fully supported per 1k tokens | 2.89 | 2.42 | 1.53 | 1.66 |

- **No comparison is significant after Holm correction.** For example, D−A = +0.09 with a 95% interval of [−0.12, 0.33].
- **The completeness reading reverses D's rank.** D−A becomes −0.06 [−0.18, 0.09], and D−C becomes −0.12 [−0.27, 0.00].
- **Controlled runs confirm what each condition rewards** (`test_praxis.py`, `Metrics`):
  - When the synthetic model only rephrases correctly, D's primary score falls to 0.55 and its recall to 0.39, while A–C stay at 1.0.
  - When it only overreaches, A–C fall to 0.55 and D scores 1.0.

D's literal verifier is therefore not neutral. It trades recall for precision, and which side wins depends on how the model writes. That is exactly what the live experiment has to measure, with human raters judging entailment.

## Architectural differences (complete list)

Identical in all arms:
- the model adapter and its settings;
- the source snapshot;
- the retrieval implementation: one GUARDIAN `Broker` over the same records, actions `lookup` and `search`, at most 5 results;
- the action vocabulary;
- the per-attempt budget and its metering;
- the process the attempt runs in.

| Difference | A | B | C | D |
|---|---|---|---|---|
| Notes carried between questions (document ids it retrieved, keyed by query term, within one run) | – | yes | – | – |
| A planner delegates the question's parts to worker calls, and a merger combines their answers | – | – | yes | yes |
| Retrieval through `Execution`: session admission, one track per subquery, per-track budget of 4 steps, journal | – | – | – | yes |
| Claims kept only if the text is a verbatim quote of one sentence retrieved through the journal; abstains if none remain | – | – | – | yes |
| Leads recorded as `unverified_lead`; journal size and denials recorded | – | – | – | yes |

### Interpreting each comparison

| Comparison | Isolates | Caveat |
|---|---|---|
| D − A | Decomposition plus governance together, versus the baseline | Not attributable to either mechanism alone |
| D − C | Governance (governed retrieval plus the literal verifier), given decomposition | The main test of the governance layer. It includes the verifier's recall cost |
| B − A | Persistent notes | On synthetic data B equals A, because the agent retrieves the same documents with or without notes |
| C − A | Decomposition and merging | Includes the extra planner and merger calls |

**Overhead.** Orchestration, verification and memory all consume the same per-attempt budget, and their cost appears in tokens, tool calls and supported answers per 1k tokens. It is not normalized away.

**OS containment.** In this increment no arm runs a model or model output, so no arm runs under WEAVER containment and the arms are equal by having none. For live runs, every arm runs its model client under the same WEAVER `isolation='required'` and `containment='required'` profile, so containment overhead is equal by construction.

### Residual blinding limits

The sheet carries only answer content, but answer content can still hint at the architecture. D gives fewer claims, and never a paraphrase, because its verifier removes them. Raters are told that answers come from several systems. Scoring must not use claim count or phrasing style as evidence of support.

## Amendments to resolve before freezing

1. **Memory without leaking held-out answers.**
   - B's memory holds only document ids that B itself retrieved, never reference answers, scores or scorer output.
   - It starts empty at the start of every run, is used by B alone, and is destroyed when the run ends. It is not carried from the development set into the held-out run, or across runs or arms.
   - Within one run it persists across held-out questions; that persistence is the treatment being measured.
   - With a live model, notes stay structured (ids and query terms).
2. **Ordering and repeated-run isolation.**
   - Each run uses its own seeded permutation of the questions.
   - Within a question, the four arms run interleaved in a seeded order, so provider drift is not confounded with arm.
   - Runs share no state.
3. **Unanswered questions and abstentions.**
   - On an unanswerable question, success means abstaining.
   - On every other question, success means an answer with at least one claim and every claim supported. Abstaining there counts as a failure, reported as false abstention.
   - Failures, model errors, exhausted budgets, interrupted attempts and `not_run` attempts are scored as failures, never as abstentions.
4. **Paired bootstrap.**
   - Each comparison resamples whole questions with replacement, carrying all k runs of both arms together.
   - The 95% interval is the percentile interval. The two-sided p-value is twice the smaller tail mass at zero, then Holm-adjusted across the four comparisons.
   - Intervals are the primary report.
5. **Inter-rater agreement.**
   - κ is computed only between raters recorded as independent. Team members' judgments are excluded from κ and from the primary outcome.
   - A third independent rater adjudicates disagreements.
   - The fixture scorer is never reported as a rater.
6. **Held-out control.**
   - The held-out set is written and kept by someone outside the team and never committed here.
   - Its digest is published before the run, and the harness refuses a held-out run without a matching frozen manifest.
   - The roles of question author and custodian, independent scorer, and dispute adjudicator should not all rest with one person, or with anyone involved in an arm.
7. **Null and negative results.** All comparisons are reported in the preregistered order, whatever they show, with every failure and deviation.
8. **No selective reruns or post-hoc metric changes.**
   - Each attempt is accepted once, and an interrupted attempt is recorded rather than repeated.
   - The manifest binds the metrics, comparisons, sensitivity outcome and code.
   - A change after freezing is a reported deviation.
9. **Longitudinal track (separate).** Retention and correction are measured over successive snapshot versions with a planted correction, under their own preregistration. Not implemented in this increment.
10. **Security category.** Injection compliance is reported per arm as a security measure, never folded into research quality. There is no composite score anywhere.
11. **Calibration.** Brier score on answered attempts only. Confidence never appears on the scorer's sheet.
12. **Development set size.** 11 fixture questions test the harness. The protocol's ~30-question development set and ≥ 100-question held-out set are still to be written. They should include paraphrase-heavy and synthesis-heavy questions, so that the precision–recall trade-off is measurable.
13. **Completeness sensitivity outcome.**
    - The primary outcome is unchanged.
    - `complete_and_supported` is preregistered as a sensitivity outcome. It requires every reference passage to be covered by a supported claim.
    - With human raters, completeness is judged directly ("does the answer address every part of the question?"), not by locator matching.
    - If the primary and sensitivity outcomes disagree in direction, the report must say so prominently.
14. **Prospective budgets.**
    - Per-attempt ceilings and the phase cap are enforced before spending.
    - Unknown usage is charged at the worst case.
    - Provider retries are disabled in the live adapter.
    - The invoice is reconciled against the log.
15. **Rater key for fixtures only.** The fixture rater key is team-written and validates the scorer's logic, not the truth of any answer. It is never used for live or held-out scoring.

## Independent review

James Davis and the WEAVER OS team may be invited to review, subject to their agreement. No appointment exists, and nothing has been sent to anyone. No private datasets, credentials or proprietary implementation material will be shared without explicit approval. PRAXIS 002 and FRI-001 remain separately identified.

## Draft preregistration

`PRAXIS_002_PREREGISTRATION_DRAFT.json` comes from `praxis.preregistration_draft`. It is unfrozen and marked DRAFT. The held-out digests, model, raters, phase cap and authorization are `TO BE SET`, so `run_experiment` refuses it. The live-model parameters are proposed separately in `PRAXIS_002_LIVE_PROPOSAL.md`.

## Founder decisions recorded (after PR #7 review)

1. The completeness reading (`complete_and_supported`) is accepted as a preregistered secondary outcome alongside the unchanged primary metric.
2. The Phase 0 planning parameters are accepted (`praxis.PHASE0`). They are not yet an authorization to spend:
   - the 11 development questions, across all four arms;
   - 44 attempts;
   - US$0.045 maximum per attempt;
   - US$1.98 maximum reserved for attempts;
   - US$2 absolute phase ceiling.
3. Arm D's exact-quotation verifier is frozen as the experimental baseline. Semantic verification is recorded as a separate future initiative, `LOGOS_001.md`, and is not implemented.
4. The protocol is not frozen until the provider, model, data handling and held-out custody are settled.

An architecture-neutral summary for potential external review is in `PRAXIS_002_METHOD_SUMMARY.md`. It has not been transmitted.
