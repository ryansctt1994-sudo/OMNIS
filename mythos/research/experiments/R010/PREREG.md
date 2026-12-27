# R010 — Adaptive memory selection: pre-registration

Date: 27 December 2026. Committed before any code for R010 was written or run.
Standing: pre-registered protocol. Any change after this commit must be an addendum committed before the run that uses it.
Motivation: R009R (research/experiments/R009R). R009R found that, under drift at σ = 0.15, a fixed equal mix of slow and fast memory beat the slow memory alone, but a fast memory alone beat the mix. The gain came from the fast component. R009R tested one fixed mix weight and no adaptive weighting. R009R used these findings as motivation only. R010 does not assume that adaptive memory will succeed.

Scope: a bounded synthetic experiment. It tests five ways of choosing between historical and recent memory, in four environments. It makes no claim about existence, consciousness, freedom or dignity, and it does not reproduce any historical R009 figure.

## 1. The task

- K = 20 concepts. At each step t = 0 … T−1 (T = 2000) one concept c_t is presented, drawn uniformly.
- Each concept k has a latent logit θ_k(t). Its outcome probability is p_k(t) = sigmoid(θ_k(t)).
- The outcome y_t ∈ {0, 1} is Bernoulli(p_{c_t}(t)).
- Before y_t is revealed, each predictor issues a forecast q_t ∈ [0, 1] for the presented concept.
- Loss at step t: Brier, (q_t − y_t)².
- Scored steps: t ∈ [200, 2000). The first 200 steps are burn-in and are not scored.
- Seeds: S = 500 independent worlds per environment.

## 2. Environments

Let θ_k(0) ~ N(0, 1), drawn independently for each seed and concept.

| Id | Name | Dynamics |
|---|---|---|
| E0 | stationary | θ_k(t) = θ_k(0) for all t. |
| E1 | gradual drift | θ_k(t) = θ_k(t−1) + ε, ε ~ N(0, 0.15²), independent per concept and step. (Same drift scale as R009R's primary condition.) |
| E2 | abrupt change | θ_k(t) = θ_k(0) for t < 1000. At t = 1000 every θ_k is replaced by a fresh N(0, 1) draw, once. |
| E3 | recurring | Two regimes, A and B, with θ^A_k, θ^B_k ~ N(0, 1) drawn once each. The regime is A when ⌊t/250⌋ is even, B when odd. θ_k(t) equals the current regime's value. Regimes alternate every 250 steps. |

## 3. Predictors

Each predictor sees only the history of outcomes. All predictors in one environment and seed see the same concept sequence and the same outcome draws (common random numbers), so paired comparisons are valid.

Per-concept state: n_k (observations), s_k (sum of outcomes), r_k (recent average, initialised 0.5).

1. **HISTORICAL** (slow, count-based; the R009R "original" memory). q = (s_k + 0.5) / (n_k + 1). Update n_k, s_k.
2. **RECENT** (fast, exponentially weighted; the R009R "recent" memory). q = r_k. Update r_k ← r_k + 0.2 (y − r_k). Initial r_k = 0.5.
3. **FIXED_DUAL** (fixed equal mix; the R009R "dual" memory with w = 0.5). q = 0.5·HISTORICAL + 0.5·RECENT.
4. **ADAPTIVE** (online weighting between the two experts). Two experts, H (HISTORICAL) and R (RECENT). Global discounted losses L̃_H, L̃_R, initialised 0. After each step, with discount γ = 0.99:
   - L̃_H ← γ·L̃_H + loss_H,t ; L̃_R ← γ·L̃_R + loss_R,t, where loss_H,t and loss_R,t are the Brier losses of the two experts' forecasts for the presented concept at step t.
   - Weight on H: w_H = exp(−η·L̃_H) / (exp(−η·L̃_H) + exp(−η·L̃_R)), with η = 2.
   - Forecast: q = w_H·q_H + (1 − w_H)·q_R.
   The weight is computed before y_t is revealed, from losses up to t−1.
5. **CHANGEPOINT** (change-sensitive selection). A one-sided CUSUM on the difference g_t = loss_H,t − loss_R,t, computed on every step (including burn-in):
   - S_t = max(0, S_{t−1} + g_t − δ), with δ = 0.01, S_{−1} = 0.
   - Alarm when S_t > λ, with λ = 1.0. On alarm, S is reset to 0 and a recent window of W = 100 steps opens.
   - Forecast: q = RECENT during an open window (the window covers steps t+1 … t+W after the alarm at t), otherwise q = HISTORICAL.
   - The CUSUM uses the forecasts before y_t is revealed, so the alarm at step t can affect the forecast from step t+1 on.
   - No additional reset of HISTORICAL is made. The two experts keep their own state.

Reference predictors, not competitors:

6. **GLOBAL**: a single pooled count across all concepts, q = (Σs + 0.5)/(Σn + 1).
7. **ORACLE**: q = p_{c_t}(t), the true probability. Lower bound on the loss attainable by any forecaster.

## 4. Pre-registered hypotheses

Four primary tests, one per environment, with directional predictions. The primary quantity for each is the mean over seeds of a per-seed difference of scored-step mean losses.

- **H1 (simpler wins when stationary).** In E0, the per-seed mean of (ADAPTIVE − HISTORICAL) is greater than 0, and its 98.75% bootstrap CI lower bound is greater than 0. Interpretation: HISTORICAL beats ADAPTIVE.
- **H2 (change-point detection helps after an abrupt change).** In E2, the per-seed mean of (CHANGEPOINT − HISTORICAL) is less than 0, and its 98.75% CI upper bound is less than 0.
- **H3 (adaptive weighting beats a fixed mix under drift).** In E1, the per-seed mean of (ADAPTIVE − FIXED_DUAL) is less than 0, and its 98.75% CI upper bound is less than 0.
- **H4 (non-inferiority under recurrence).** In E3, the per-seed difference d_s = ADAPTIVE_s − min(HISTORICAL_s, RECENT_s) has a 98.75% CI upper bound below 0.005. The minimum is taken per seed, so the comparison is against the best simple predictor in hindsight for that world. This is conservative for ADAPTIVE. Interpretation: ADAPTIVE stays within 0.005 of the best simple predictor.

The 98.75% level is a Bonferroni correction for four primary tests at α = 0.05 (two-sided, 0.0125 per test).

**Bootstrap.** Percentile bootstrap over seeds, 10,000 resamples, generator `default_rng([20261227, 998])`.

## 5. Predictions and what would count against them

- H1 is expected: under stationarity, a slow count is the right estimator, and a mixture that puts weight on the fast memory pays for noise. H1 fails if ADAPTIVE is as good as or better than HISTORICAL in E0.
- H2 is expected: after the change, HISTORICAL carries stale counts for all concepts until they are overwritten. H2 fails if the detector is too slow or its false alarms cost more than the detection gains.
- H3 is plausible but not certain: under drift, RECENT was the best single predictor in R009R, and an adaptive weight should move toward it. H3 fails if the Hedge weights lag the drift enough to be no better than the fixed mix.
- H4 is open: in the recurring world, neither simple memory fits both regimes. HISTORICAL averages the two regimes; RECENT lags each switch. H4 fails if ADAPTIVE is more than 0.005 worse than the best simple predictor.

A **negative result** is any environment in which a simpler predictor (HISTORICAL or RECENT) beats ADAPTIVE or CHANGEPOINT by a CI-supported margin. Such results are reported as findings, not as failures of the protocol.

## 6. Exploratory analyses (reported, not used for verdicts)

- Sensitivity of ADAPTIVE to η ∈ {0.5, 2, 8}.
- Sensitivity of CHANGEPOINT to W ∈ {50, 100, 200}, δ ∈ {0.005, 0.01, 0.02}, λ ∈ {0.5, 1, 2}.
- For CHANGEPOINT in E0: the number of alarms per world (false alarms), and their scored-step cost.
- For CHANGEPOINT in E2: the delay from t = 1000 to the first alarm.
- Drift scale σ ∈ {0.05, 0.15} in E1 (σ = 0.15 is the primary).
- Full pairwise differences among the seven predictors in each environment, and the rank order of the five predictors.
- Where the best predictor is a simple one (HISTORICAL or RECENT), and where ADAPTIVE or CHANGEPOINT is best.

## 7. Computational cost (reported, not a verdict)

- Analytic operation count per step and state size per concept, for each predictor (counted from the formulas above).
- Wall-clock time of each predictor's run on the machine used. This is informational only: it depends on the machine, and the vectorised implementation is the same for all predictors.

## 8. Reproducibility

- Generator per environment: `default_rng([20261227, 200 + e])`, e the environment index 0–3.
- Draw order within an environment, each step t: (i) at t = 1000 for E2, a fresh (S, K) normal draw; (ii) for E1 and t ≥ 1, a fresh (S, K) normal drift draw; (iii) the presented-concept draw, `integers(0, K, S)`; (iv) the uniform draw, `random(S)`, with y = u < p.
- Initialisation before t = 0: θ(0) as (S, K) normal draws. For E3, θ^A then θ^B.
- The determinism check runs the full computation twice and compares the results hash.
- The results file records a sha256 receipt of results.json.

## 9. Limits

- Synthetic worlds only. The results do not transfer to any other environment without a new pre-registration.
- One change type per environment. There is no mixture of change types.
- Outcomes are Bernoulli and the logits follow the stated dynamics. Real environments may have other structure.
- The predictors see no side information. Real memory systems often do.
- ORACLE is a reference, not a method.
- Results support or fail the stated hypotheses only. They do not support general claims about memory, learning or intelligence.
