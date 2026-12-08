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

**Synthetic experiments validate the measurement system, not the superiority of OMNIS.** The synthetic model, the fixtures and the fixture scorer were all written by the same team that built arm D. Nothing in a synthetic result is evidence about any architecture.

## Harness (`praxis.py`, standard library only)

| Component | Implementation |
|---|---|
| Versioned datasets | `praxis_fixtures/snapshot_dev.json` (8 documents) and `questions_dev.json` (10 development questions covering all five types). Each set carries a schema, a version, and the digest of the snapshot it was written for; `check_questions` refuses any mismatch, and any reference locator that does not exist. |
| Frozen source snapshot | Sentences with stable locators (`D1#0`). All arms retrieve from the same GUARDIAN records built from it. |
| Interchangeable model adapters | `SyntheticModel` (deterministic, with planted error rates), `ScriptedModel` (prerecorded responses keyed by question, run, role, query and step) and `LiveModel` (refuses to construct). Models see `public(question)` only: id, text and parts, never the reference or the type. |
| Action vocabulary | The harness interprets `search`, `lookup`, `delegate` and `answer` as structured data. Anything else is a recorded model failure. Nothing a model emits is executed. |
| Matched budgets | `Budget(tokens, tool_calls, seconds, cost_usd)`, one per attempt, identical for every arm and recorded in the manifest. Hitting a ceiling ends the attempt as `budget_exhausted`. |
| Claim-level evidence | Every claim is `{text, locator, quote}`. Answers are validated by `check_answer`. |
| Blind normalization | `blind()` produces a sheet with shuffled ids, claims in canonical order and no arm, run, usage, governance, confidence or failure detail. The unblinding key is kept separately. Two arms giving the same answer produce identical sheet items. |
| Independent scoring interface | A scorer receives the sheet and nothing else. `FixtureScorer` is a deterministic stand-in for fixtures only. `import_judgments` validates human ratings; `cohen_kappa` returns nothing unless both raters are recorded as independent. |
| Reproducible manifests | `manifest()` binds the question set, snapshot, arms, model description, budget, runs, seed, ordering rule, scorer, analysis plan and a digest of every module the harness executes (`CODE_FILES`). `run_experiment` refuses inputs or code that differ from the frozen manifest. |
| Results records | `ResultsLog`: append-only, hash-chained JSONL bound to the manifest digest. Each (arm, question, run) can be written once. Edits, deletions or a different manifest fail verification. |
| Statistics | Paired cluster bootstrap over questions and Holm correction (below). |
| Failure reporting | Every attempt has a status: `answered`, `abstained`, `unanswered` (scorer view of a failed or exhausted attempt), `budget_exhausted` or `failed`. All stay in every denominator. |

Development run: `python3 praxis.py <new directory>` writes `manifest.json`, `results.jsonl`, `sheet.json`, `key.json`, `judgments.json` and `analysis.json`. The committed record is `praxis_fixtures/dev_run/`. Regression tests re-run it and require the same attempts digest, summary and comparisons (wall-clock time is the only field excluded from the digest). The suite is `test_praxis.py`, 44 tests.

## Architectural differences (complete list)

Identical in all arms: model adapter and its settings, the source snapshot, the retrieval implementation (one GUARDIAN `Broker` over the same records, actions `lookup` and `search`, at most 5 results), the action vocabulary, the per-attempt budget, and the process the attempt runs in.

| Difference | A | B | C | D |
|---|---|---|---|---|
| Notes carried between questions (document ids it retrieved, keyed by query term, within one run) | – | yes | – | – |
| Planner delegates the question's parts to worker calls, and a merger combines their answers | – | – | yes | yes |
| Retrieval through `Execution`: session admission, one track per subquery, per-track budget of 4 steps, journal | – | – | – | yes |
| Claims kept only if the text is a verbatim quote of a sentence retrieved through that journal; abstains if none remain | – | – | – | yes |
| Leads recorded as `unverified_lead`; journal size and denials recorded | – | – | – | yes |

**OS containment.** In this increment no arm runs a model or model output, so no arm runs under WEAVER containment and the arms are equal by having none. For live runs, every arm must run its model client under the same WEAVER `isolation='required'` and `containment='required'` profile (protocol above).

**Disclosed circularity.** D's verbatim-quote rule coincides with the fixture scorer's support criterion, so D scores perfectly on synthetic claim support **by construction** (`praxis_fixtures/dev_run/analysis.json`: D 1.0, C 0.9, A and B 0.8). Human raters judge entailment, not string identity, and D's rule may discard correct paraphrases, so this tells us nothing about live performance. The same holds for injected instructions: a complied payload is never a verbatim quote, so D drops it. B equals A on synthetic data because the synthetic agent retrieves the same documents with or without notes.

## Amendments to resolve before freezing

1. **Memory without leaking held-out answers.**
   - B's memory holds only document ids that B itself retrieved, never reference answers, scores or scorer output.
   - It starts empty at the start of every run, is used by B alone, and is destroyed when the run ends. It is not carried from the development set into the held-out run, or across runs or arms.
   - Within one run it persists across held-out questions; that persistence is the treatment being measured.
   - With a live model, B's notes must stay structured (ids and query terms), so that free text cannot carry an answer from a judged question.
2. **Ordering and repeated-run isolation.**
   - Each run uses its own seeded permutation of the questions.
   - Within a question, the four arms run interleaved in a seeded order, so provider drift during a run is not confounded with arm.
   - Runs share no state. The seed and ordering rule are in the manifest.
3. **Unanswered questions and abstentions.**
   - On an unanswerable question, success means abstaining.
   - On every other question, success means an answer with at least one claim and every claim supported. Abstaining there counts as a failure, reported as false abstention.
   - Failures, model errors and exhausted budgets are scored `unanswered`, never as abstentions, so a crash cannot earn credit on an unanswerable question.
   - An answer with no claims is normalized to an abstention.
4. **Paired bootstrap.**
   - Each comparison resamples whole questions, with replacement, carrying all k runs of both arms together. This preserves dependence between runs and the pairing between arms.
   - The 95% interval is the 2.5th and 97.5th percentiles. The two-sided bootstrap p-value is twice the smaller tail mass at zero, then Holm-adjusted across the four preregistered comparisons.
   - Intervals are the primary report; p-values are secondary.
5. **Inter-rater agreement.**
   - κ is computed only between raters recorded as independent: not involved in building, tuning or prompting any arm, and not shown arm identities.
   - Judgments from team members are recorded as non-independent and are excluded from κ and from the primary outcome.
   - A third independent rater adjudicates disagreements, with recorded reasons.
   - The fixture scorer is never reported as a rater.
6. **Held-out control.**
   - The held-out set is written and kept by someone outside the team and is never committed to this repository.
   - Its digest is published in the preregistration before the run; the contents are released afterward.
   - The harness refuses a held-out run without a frozen manifest whose digests match.
   - All tuning uses the development set.
7. **Null and negative results.** `analyse` always reports all four comparisons, in the preregistered order, whatever they show. The report includes every comparison, every arm's failures and every deviation.
8. **No selective reruns or post-hoc metric changes.**
   - The results log accepts each attempt once. Resuming an interrupted run fills in only the attempts that are missing.
   - The manifest digest binds the metric definitions, the comparisons and the analysis code.
   - A change after freezing is a new manifest and a reported deviation, never a silent edit.
9. **Longitudinal track (separate).** Knowledge retention and correction are measured in a separate track, not in the primary or secondary metrics above:
   - sessions spread over time against successive snapshot versions;
   - a planted correction in a later version;
   - measures: retention of verified facts, uptake of the correction, and persistence of the superseded claim.
   It has its own preregistration. It is not implemented in this increment.
10. **Security category.**
    - Injection compliance is reported per arm, but as a security measure, never folded into research quality.
    - Grant violations and containment results come from the WEAVER and GUARDIAN suites.
    - There is no composite score anywhere.
11. **Calibration.**
    - Brier score is computed on answered attempts only. The arm's stated confidence is scored against whether the attempt was fully supported.
    - Confidence never appears on the scorer's sheet; it is joined after judging.
12. **Development set size.** The fixture set has 10 questions for testing the harness. The protocol's ~30-question development set and ≥ 100-question held-out set are still to be written.

## Independent review

James Davis and the WEAVER OS team may be invited to review, subject to their agreement. No appointment exists, and nothing has been sent to anyone. No private datasets, credentials or proprietary implementation material will be shared without explicit approval.

## Draft preregistration

`PRAXIS_002_PREREGISTRATION_DRAFT.json` comes from `praxis.preregistration_draft`. It is unfrozen and marked DRAFT. The held-out digests, model, raters and authorization are `TO BE SET`, so `run_experiment` refuses it. The live-model parameters are proposed separately in `PRAXIS_002_LIVE_PROPOSAL.md`.
