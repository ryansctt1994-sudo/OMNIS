# R009R — Dual-timescale memory for recurring concepts (pre-registration)

Date committed: 27 December 2026, before any run of the experiment code.
Status: PROPOSED protocol. Evidence label for results: to be assigned after the run.

## Purpose and honest scope

The steward's supplied overview reports an R009 "recurring concept" experiment with Brier losses for "original memory", "recent memory" and "dual memory". No trace, code, or specification for that run survives in this workspace or in the Drive folders searched on 27 December 2026. The historical numbers are therefore NOT reproduced here, and nothing below claims to be the historical R009.

This experiment tests the same underlying hypothesis under a fresh, explicit operationalisation: that combining a fast and a slow estimate of a recurring quantity gives better probability forecasts than a slow estimate alone, when the quantity drifts. The "original", "recent" and "dual" labels are used only as names for the three predictors defined below. The definitions here are RECONSTRUCTED from the descriptor words, not recovered.

## Environment

- K = 20 recurring concepts. Each concept c has a latent logit θ_c(t).
- Drift: θ_c(t+1) = θ_c(t) + σ · z, with z ~ N(0,1) drawn independently per concept and step. Stationary control: σ = 0.
- At each step t, one concept c_t is drawn uniformly from the K concepts. (Recurring: the same concepts return.)
- Outcome y_t ~ Bernoulli(sigmoid(θ_{c_t}(t))).
- Horizon T = 2000 steps. Burn-in of 200 steps is excluded from scoring.
- Seeds: 500 independent replicate environments per condition. Base seed 20261227; each condition uses its own generator derived from the base seed and the condition index.

## Predictors (fixed before running)

Each predictor forecasts y_t from information available before y_t is revealed (predict, then update).

- ORIGINAL (slow): per-concept count estimate p = (k + 0.5) / (n + 1), where k is the number of past successes for that concept and n the number of past observations of it.
- RECENT (fast): per-concept exponentially weighted mean, α = 0.2, initial value 0.5, updated after each observation of that concept.
- DUAL (two-timescale): equal-weight mean of ORIGINAL and RECENT, weight 0.5 fixed. No fitting.
- GLOBAL (baseline): pooled count across all concepts, with the same prior form.
- ORACLE (reference only, not a competitor): sigmoid(θ_{c_t}(t)) using the true latent value. Not achievable by any predictor.

Scoring: Brier loss (p − y)² for each scored observation. Each seed's score is the mean Brier loss over its scored observations.

## Primary hypothesis and test

- H1 (primary, drift σ = 0.15): mean Brier loss of DUAL is lower than that of ORIGINAL.
- Test: paired difference d_s = Brier(DUAL) − Brier(ORIGINAL) for each seed s. Report the mean of d_s and its 95% paired bootstrap CI (10,000 resamples over seeds).
- Success for H1 requires BOTH: the 95% CI upper bound below 0, AND the mean difference at most −0.005 (the minimum practical effect, chosen before running).

## Control hypothesis (stationary, σ = 0)

- H2: with no drift, ORIGINAL is at least as good as DUAL, because the slow estimator is unbiased for a stationary quantity and the fast one only adds variance.
- Test: the same paired difference and CI. H2 is supported if the mean of d_s is ≥ 0.
- H2 is a prediction about direction. It is not a success criterion for DUAL.

## Exploratory (not used for the verdict)

- Drift σ ∈ {0.02, 0.05} to map the transition between stationary and drifting conditions.
- Dual weight w ∈ {0.25, 0.75} in place of 0.5.
- RECENT and GLOBAL compared with ORIGINAL and DUAL, reported in full.

All exploratory results are labelled EXPLORATORY in the report.

## Negative and null outcomes

Reported in full, whichever way they fall. If H1 fails, the report says so. If DUAL is worse under drift, that is reported as a negative finding. No parameter is changed after the run. A change would be a new pre-registration, not a revision of this one.

## What the result cannot show

- It does not establish a mechanism of any historical R009 system.
- It does not test general intelligence, consciousness, or the wider Sophia–Logos claims.
- A positive result is for this environment and these predictors only.
- Canon ratification and any claim beyond this artifact remain the steward's decisions.

## Addendum, committed before the first run (27 December 2026)

Details the protocol above did not fix, now fixed before any run:

1. Initial latent values: θ_c(0) ~ N(0, 1), independently for each concept and seed.
2. Order of draws within a step t: (a) drift, θ(t) ← θ(t−1) + σ·z for all concepts (skipped when σ = 0); (b) concept draw c_t uniform over K; (c) outcome y_t ~ Bernoulli(sigmoid(θ_{c_t}(t))). Predictors read their state before (c) is revealed, then update.
3. Generator: numpy default_rng seeded with [20261227, condition_index]. Condition indices: 0 = σ 0.15 (primary), 1 = σ 0 (control), 2 = σ 0.02, 3 = σ 0.05, 4 = σ 0.15 with w 0.25, 5 = σ 0.15 with w 0.75.
4. Scored steps: t ≥ 200 out of 2000, so 1800 per seed.
5. Bootstrap: 10,000 resamples over seeds with replacement, generator seeded with [20261227, 999]. Intervals are the 2.5th and 97.5th percentiles.
6. ORACLE score is the Brier loss of sigmoid(θ_{c_t}(t)) against y_t. It is reported only as a reference.
