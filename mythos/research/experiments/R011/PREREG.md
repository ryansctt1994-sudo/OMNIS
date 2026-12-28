# R011 — PHRONESIS: context-sensitive strategy selection (pre-registration)

Date: 27 December 2026. Committed before any R011 code is written or run.
Standing: pre-registered protocol. Any change after this commit must be an addendum committed before the run that uses it. The dev-seed grid in §7 is exploratory and cannot change the confirmatory settings in §3.
Motivation: R010 (research/experiments/R010/REPORT.md). R010 found that the best simple predictor depended on the environment, and that a fixed 50/50 mixture was competitive under abrupt change and recurrence. R011 asks whether an explicit selector between simple strategies, with switching costs and uncertainty handling, can do better than a continuously weighted mixture of the same strategies.

Scope: a bounded synthetic experiment. It makes no claim about practical wisdom, intelligence, consciousness or any real system. The word "Phronesis" names the design question (choose a strategy for a circumstance), not a demonstrated property.

## 1. Task

As R010 §1: K = 20 concepts; T = 2,000 steps; at each step one concept c_t is presented uniformly; outcome y_t ~ Bernoulli(sigmoid(θ_{c_t}(t))); Brier loss (q − y)²; scored steps t ∈ [200, 2000).

## 2. Environments (six)

θ_k(0) ~ N(0, 1) unless stated.

| Id | Name | Dynamics |
|---|---|---|
| E0 | stationary | θ fixed. |
| E1 | gradual drift | θ(t) = θ(t−1) + N(0, 0.15²) per step (R010 primary drift). |
| E2 | abrupt change | At t = 1000, θ replaced by a fresh N(0, 1) draw. |
| E3 | recurring | Regimes A and B, each drawn once N(0, 1); regime A when ⌊t/250⌋ is even, B otherwise. |
| E4 | subtle change (new) | At t = 1000, θ ← θ + N(0, 0.5²) (a perturbation, not a redraw). |
| E5 | slow drift (new) | θ(t) = θ(t−1) + N(0, 0.03²) per step. |

Draw order each step t (fixed): (i) at t = 1000, E2 draws a fresh N(0,1) (S,K) array and E4 draws a N(0, 0.5²) (S,K) perturbation; (ii) for E1 (σ = 0.15) and E5 (σ = 0.03) and t ≥ 1, a drift draw; (iii) concept draw integers(0, K, S); (iv) uniform random(S); y = u < p. Initial draws: θ(0) as one (S,K) normal draw (E3: θ^A then θ^B).

Generators: `default_rng([BASE, 300 + env_index])`, with BASE = 20261228 for the dev seeds (§7) and BASE = 20270115 for the confirmatory seeds (§4). Neither base was used in R009R or R010.

## 3. Predictors

All predictors see only outcome history. Within one environment and seed they share the same worlds (common random numbers).

Per-concept state for simple memories: n_k, s_k (HISTORICAL), r_k (RECENT, initialised 0.5).

**Simple strategies (the selection pool):**
1. **H (HISTORICAL)**: q = (s_k + 0.5)/(n_k + 1).
2. **R (RECENT)**: q = r_k; update r_k ← r_k + 0.2(y − r_k).
3. **F (FIXED_MIX)**: q = 0.5·H + 0.5·R (no adaptation).
4. **C (CHANGEPOINT)**: R010 settings: one-sided CUSUM on g_t = loss_H,t − loss_R,t, δ = 0.01, λ = 1.0; on alarm, R is used for the next W = 100 steps, otherwise H. The active label is R inside a window and H outside.

**Reference and comparator predictors (no selection):**
5. **A2 (ADAPTIVE2)**: Hedge over {H, R}, η = 2, discount γ = 0.99 (identical to R010 ADAPTIVE).
6. **A4 (ADAPTIVE4, the larger mixture)**: Hedge over {H, R, F, C}, η = 2, γ = 0.99; forecast = Σ w_s q_s with w_s ∝ exp(−η L̃_s). This is the "continuously increasing complexity" comparator.
7. **GLOBAL**: one pooled count.
8. **ORACLE**: the true probability (reference lower bound).

**PHRONESIS (PH), the context-sensitive selector (new):**
- Pool P = {H, R, F, C}. Each step, every pool member's forecast and loss on the presented concept are computed.
- Per-member discounted mean loss: N_s ← γ_p N_s + loss_s,t; D ← γ_p D + 1; A_s = N_s / D, with γ_p = 0.98 (an effective window of about 50 steps). Before any update, A_s = 0.5.
- Active label a, initialised to F.
- After y_t is observed and the losses are updated: leader ℓ = argmin_s A_s (ties broken in the fixed order H, R, F, C); second = min over s ≠ ℓ; gap g = A_second − A_ℓ.
- **Confidence (uncertainty handling):** the lead is confident if g ≥ u, with u = 0.01 (Brier units).
- **Persistence:** streak = number of consecutive steps in which ℓ has been the leader; reset to 1 when the leader changes.
- **Switch rule (hysteresis and switching cost):** if confident, ℓ ≠ a, streak ≥ k, and A_ℓ ≤ A_a − m, then a ← ℓ and the switch count increases by 1. Defaults: m = 0.02 (Brier units), k = 10 steps.
- If not confident, the active label is unchanged (inertia under uncertainty).
- The forecast at step t+1 is the forecast of the active label a decided after step t.

**Switching cost.** A hard switch (a change of active label) is charged c_sw = 0.5 cost units per switch. Only PH and C are hard selectors, so only they are charged. Mixtures (A2, A4) are not charged, which favours them, and this is stated as a bias in the report.

**Primary metric.** M = mean scored Brier loss + c_sw × (switches over the world) / (T − BURN). For predictors with no switches, M equals the mean Brier loss. The raw Brier mean is reported alongside M.

## 4. Confirmatory test

- Seeds: 500 worlds per environment, BASE = 20270115. These seeds have not been used for any R009, R010 or R011 tuning.
- Settings: the defaults in §3 (γ_p = 0.98, m = 0.02, k = 10, u = 0.01, c_sw = 0.5). They are not chosen from the data.
- Bootstrap: percentile, over seeds, 10,000 resamples, generator `default_rng([20270115, 998])`. Level 98.75% (Bonferroni over four primary tests, α = 0.05 two-sided).

**Primary hypotheses (metric M):**

- **P1 (stationary: selection beats the adaptive mixture).** In E0, the per-seed mean of (PH − A2) has a 98.75% CI upper bound below 0.
- **P2 (drift: non-inferiority to the best simple memory).** In E1, per seed d_s = PH_s − min(H_s, R_s). The 98.75% CI upper bound is below 0.001.
- **P3 (abrupt change: selection beats the adaptive mixture).** In E2, the CI upper bound of (PH − A2) is below 0.
- **P4 (selection beats continuously increasing complexity, pooled).** Per seed d_s = (1/6) Σ_e (PH_e,s − A4_e,s) over the six environments. The CI upper bound is below 0.

**Predictions stated before the run (not tests):**
- E0: PH selects H most of the time, so PH should beat A2 (P1).
- E1: PH should stay close to R, within the P2 margin.
- E2: PH should select F or C and beat A2 (P3).
- E4 and E5: selection is expected to fail more often, because the change is subtle or the drift is slow. No verdict is attached.
- P4 is open. It is pooled, so it can fail if E4 or E5 are bad.

## 5. Failure conditions and what counts against PH

- A simple predictor beating PH by a CI-supported margin in any environment is reported as a simple-method win, whatever the primary result.
- A P-hypothesis failure is reported as a failure. The protocol does not reinterpret it as a success.
- If PH's advantage over A2 depends on c_sw, the report says so, with the c_sw sensitivity in §6.

## 6. Exploratory analyses (reported, not used for verdicts)

- Pairwise differences among all nine predictors in each environment, with CIs (as in R010 pairwise.md).
- **Switches** per world for PH and C, and their switch-cost share of M.
- **Uncertainty:** the fraction of scored steps in which the leader's gap was below u (inertia steps).
- **Active-label distribution** of PH in each environment.
- **Selection regret:** scored steps are split into blocks of 100. Block regret = the active label's mean loss in the block minus the minimum of H, R, F, C block means. The regret is averaged over blocks and worlds. A **misclassified block** is one with regret above 0.005.
- **Switching-cost sensitivity:** c_sw ∈ {0, 0.5, 2} for PH and C.
- **Environment misclassification:** the rate of misclassified blocks per environment.

## 7. Dev-seed grid (exploratory, BASE = 20261228, 300 worlds per environment)

Grid: m ∈ {0.01, 0.02, 0.04} × k ∈ {5, 10, 20} × u ∈ {0.005, 0.01, 0.02}, 27 settings, with c_sw = 0.5. Reported as a sensitivity table. The grid can suggest a setting for a later confirmatory run on new seeds. It cannot change §4.

## 8. Costs

Analytic, per scored step per seed, from the §3 formulas. Not measured per predictor:
- PH: four simple-strategy forecasts and losses, four discounted updates, a minimum over four, and the switch rule. About 40 arithmetic operations per step. State: H (2K numbers), R (K), C (K for the window's memory plus scalars), and the selector's four discounted sums, the denominator, the active label, the leader and the streak.
- A4: the same four forecasts plus four discounted losses and a softmax over four. About 30 operations.
- Wall-clock: the whole run is timed and reported in timing.json, informational only.

## 9. Reproducibility

- The determinism check runs the full computation twice in one process and compares result hashes.
- results.json carries a sha256 receipt in results.md; pairwise and sweep tables are bound to results.json by hash.

## 10. Limits

- Synthetic worlds only. One change type per environment (E4 and E5 are added dynamics, not mixtures of types). Bernoulli outcomes. No side information.
- The switching cost of 0.5 per switch is a modelling choice, not a measured cost.
- Selection among four strategies is not the same as general intelligence or practical wisdom.
- Results do not reproduce any historical R009 figure.
