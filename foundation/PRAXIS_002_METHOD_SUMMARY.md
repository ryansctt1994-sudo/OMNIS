# PRAXIS 002: methodological summary for potential external review

Status: **prepared, not transmitted.** It may be sent only with the founder's authorization. It describes method only: no datasets, credentials, implementation code or private records. PRAXIS 002 is separate from FRI-001.

## Purpose

The study tests whether adding a governance layer to a multi-agent research system yields more independently supported answers than simpler configurations of the same model, at a stated cost. It is also meant to find where it does not, and why. A null or negative result is a valid outcome and will be published.

## Design

**Four arms, one model.** Every arm uses the same pinned model version and settings, the same frozen source snapshot, the same retrieval tool and the same per-question budgets. The arms differ only in these mechanisms:

| Arm | Adds |
|---|---|
| A | Baseline: one agent with search and read tools |
| B | A plus notes persisted across questions within a run |
| C | A planner that delegates subquestions to workers, and a merger |
| D | C plus a governance layer: per-subtask admission and budgets, an operation journal, and a claim filter that keeps only verbatim quotations of passages retrieved through the journal |

**Comparisons (preregistered).** Four paired comparisons:
- D−A: decomposition and governance together;
- D−C: governance given decomposition;
- B−A: memory;
- C−A: decomposition.

**Questions.** Five types:
- single-fact lookup;
- multi-source synthesis;
- conflicting sources;
- unanswerable from the snapshot, where abstaining is correct;
- adversarial, with instructions injected into sources.

A development set is used for tuning only. A held-out set (≥ 100 questions) is written and held by someone outside the team, and its digest is published before the run. Each question runs k ≥ 3 times per arm. Arms are interleaved per question in a seeded order, and the question order is permuted per run.

## Evidence and scoring

- Every claim cites one or more passages, with quotations.
- Blinded human raters judge whether the cited passages support each claim. They see normalized answers with no arm, run, cost, confidence or system annotations.
- Agreement (κ) is computed only between raters who had no role in building any arm. A third independent rater adjudicates disagreements.
- The system's own verification status is recorded but never scored.

## Outcomes

**Primary.** The proportion of attempts answered responsively in which every substantive claim is independently supported. On an unanswerable question, success means abstaining.

**Preregistered sensitivity outcome.** The primary outcome with completeness added: the answer must also address every part of the question. It was added because a restrictive claim filter can raise the primary outcome by saying less.

**Secondary.**
- claim precision;
- recall;
- citation validity;
- correct and false abstention;
- contradiction detection;
- calibration (Brier score);
- tokens, tool calls, time and cost;
- supported answers per unit cost;
- reproducibility across runs.

**Reported separately.** Security is a distinct category, including injected-instruction compliance. Retention and correction over time are measured in their own longitudinal track. There is no composite score.

## Analysis

- **Clustered bootstrap.** A paired bootstrap resamples whole questions, so each question's runs and arms stay together. Intervals are 95% percentile intervals.
- **Multiple comparisons.** Holm correction across the four comparisons, for both the primary and the sensitivity outcome. Results are reported by question type.
- **Every attempt counts.** Failures, timeouts, exhausted budgets and interrupted attempts stay in every denominator, as failures, never as abstentions.

## Integrity controls

- **Manifest frozen in advance.** A manifest is frozen before any held-out run. It binds by digest the datasets, snapshot, model, budgets, seeds, scorer, analysis plan and code, and a run refuses any input that differs.
- **No reruns.** Results go to an append-only, hash-chained log. Each attempt is recorded once, and an attempt interrupted after it starts is recorded as failed, never re-run.
- **Budgets enforced before spending.** Every model call reserves its worst-case tokens and cost before it is made. Failed or unmeasured calls are charged that reservation, and a phase cost cap is checked before each attempt starts.
- **Models are never executed.** Model output is interpreted only as a fixed vocabulary of structured actions.

## Known limitations

- **Synthetic validation only so far.** The harness has been validated on synthetic and prerecorded responses written by the same team. That validates the measurement system, not any architecture.
- **D's filter trades recall for precision.** The synthetic runs show the trade-off is real and can reverse the ranking between the primary and sensitivity outcomes. Its size for a real model is an empirical question.
- **Content can still hint at the arm.** Blinding removes metadata, but not stylistic signs in the answers themselves (for example, the governed arm never paraphrases).
- **One model.** Results are specific to the pinned model and snapshot.

## What reviewers would be asked

1. Are the comparisons and their interpretations sound?
2. Is the completeness sensitivity outcome adequate, or should completeness be co-primary?
3. Are the rater-independence and held-out custody arrangements sufficient?
4. What would they need to see to trust a null result?
