# PRAXIS 002: preliminary protocol for live-model research evaluation (design only)

Status: **protocol design, not run.** No model has been connected and no experiment executed. This document refines the proposal at the end of PRAXIS 001 into a protocol that can be frozen and preregistered.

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
