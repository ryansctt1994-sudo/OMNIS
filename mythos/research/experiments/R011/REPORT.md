# R011 — PHRONESIS: context-sensitive strategy selection (report)

Date: 27 December 2026. Standing: pre-registered synthetic experiments; negative results. CANDIDATE_UNRATIFIED. Synthetic worlds only.

Protocols and commits:
- R011 (v1): `PREREG.md` committed in `c839317`; script in `f4e9d74`, before the run. The run used the committed defaults.
- R011B (addendum B): `PREREG_ADDENDUM_B.md` and the corrected v1 dev-grid header committed in `8739a26`; the R011B script committed in `34942db`; both before the extended dev grid and the R011B run.
- Receipts: R011 `results.json` sha256 `a8937c358c259bf0aa547c26d48a866f8becfd4744823d1dd08a4924eb355a52`; R011B `results.json` sha256 `272da8286e832fe3ca1abc7b97ec11b5666f77a801382f92c99c0248da7d8908`. Both runs were repeated in the same process with identical hashes.
- Post-run script change (R011): only the dev-grid header text in `tools/r011_phronesis.py` changed after the confirmatory run. The confirmatory computations did not change.

## 1. Summary

- **All four primary tests failed in R011 and in R011B.** The selector did not beat the two-expert mixture (P1, P3), was not within the drift margin of the best simple memory (P2), and did not beat the four-expert mixture pooled over environments (P4). Every failing test failed in the same direction: PHRONESIS had higher loss.
- **Switching cost is not the main cause.** Changing the switching cost from 0 to 2 barely moves the gap to the mixture (R011 switch-cost table, stationary: +0.0046 at c = 0, +0.0049 at c = 2).
- **The selector's forecasts are worse, because its choices are noisy.** In the stationary world, R011B's selector used HISTORICAL 52% of steps, FIXED_MIX 28%, RECENT 14% and CHANGE-POINT 6%, and changed strategy about 2.6 times per world. RECENT is a poor strategy in that world.
- **The first calibration was wrong.** The R011 defaults put the confidence gate and the hysteresis margin above the loss differences these worlds produce, so the selector mostly stayed in its fallback. The R011B recalibration fixed that (the selector now moves) but did not make it better than the mixture.
- **No setting in either grid beat the mixture on dev seeds.** All 27 settings of the v1 grid and all 60 settings of the extended grid had a positive mean (PH − A2). The best setting in each grid was still worse by about 0.0023.

So, in these six synthetic environments, a discrete selector among four simple strategies, with the hysteresis, persistence, uncertainty gate and switching cost specified here, did not outperform a continuously weighted mixture or the fixed mix. The question the directive raises (whether selection can beat increasing complexity) is not answered in the positive by these runs. The negative result is specific to this design, which is stated below.

## 2. Pre-registered verdicts

### 2.1 R011 (committed defaults: γ_p = 0.98, m = 0.02, k = 10, u = 0.01, c_sw = 0.5; seeds 20270115)

| Test | Mean (M) | 98.75% CI | Result |
|---|---:|---|---|
| P1 E0: PH − A2 | +0.004642 | [+0.004300, +0.005012] | not supported |
| P2 E1: PH − min(H, R) | +0.008185 | [+0.007668, +0.008711] | not supported |
| P3 E2: PH − A2 | +0.001131 | [+0.000706, +0.001575] | not supported |
| P4 pooled: PH − A4 | +0.003380 | [+0.003227, +0.003538] | not supported |

### 2.2 R011B (selected on dev seeds: m = 0.01, k = 20, u = 0.0005; seeds 20270201)

| Test | Mean (M) | 98.75% CI | Result |
|---|---:|---|---|
| P1 E0: PH − A2 | +0.003562 | [+0.003158, +0.003981] | not supported |
| P2 E1: PH − min(H, R) | +0.001892 | [+0.001581, +0.002217] | not supported |
| P3 E2: PH − A2 | +0.001580 | [+0.001265, +0.001926] | not supported |
| P4 pooled: PH − A4 | +0.002960 | [+0.002833, +0.003084] | not supported |

R011B's setting carries confirmatory status only for itself. It does not show that any other setting is good or bad.

## 3. Where the simpler methods stand (exploratory)

Mean metric M by environment, R011B (same pattern in R011):

| Environment | PH | A2 | A4 | H | R | F | C |
|---|---:|---:|---:|---:|---:|---:|---:|
| E0 stationary | 0.2154 | 0.2118 | 0.2123 | **0.2112** | 0.2293 | 0.2159 | 0.2164 |
| E1 drift | 0.1059 | 0.1041 | 0.1043 | 0.1466 | **0.1040** | 0.1137 | 0.1067 |
| E2 abrupt | 0.2271 | 0.2256 | 0.2238 | 0.2355 | 0.2323 | **0.2251** | 0.2285 |
| E3 recurring | 0.2385 | 0.2348 | 0.2343 | 0.2363 | 0.2460 | **0.2347** | 0.2453 |
| E4 subtle | 0.2142 | 0.2111 | 0.2111 | **0.2106** | 0.2254 | 0.2131 | 0.2168 |
| E5 slow drift | 0.1994 | 0.1982 | 0.1971 | 0.1997 | 0.2055 | **0.1967** | 0.2046 |

Bold marks the best simple or fixed predictor in that environment. In every environment, a simple or mixture predictor has lower mean loss than PHRONESIS. For both R011 and R011B, in every environment, the pairwise table (`R011/pairwise.md`, `R011/B/pairwise.md`) calls the best non-oracle predictor as lower-loss than PHRONESIS with a 98.75% CI that excludes zero.

## 4. Diagnostics (R011B; R011 is similar)

| Environment | Label use H / R / F / C | Uncertain steps | PH switches per world | Misclassified blocks | Mean regret |
|---|---|---:|---:|---:|---:|
| E0 stationary | 0.52 / 0.14 / 0.28 / 0.06 | 0.58 | 2.6 | 0.31 | 0.004 |
| E1 drift | 0.00 / 0.84 / 0.15 / 0.01 | 0.67 | 1.7 | 0.14 | 0.002 |
| E2 abrupt | 0.18 / 0.19 / 0.58 / 0.05 | 0.44 | 3.4 | 0.34 | 0.005 |
| E3 recurring | 0.48 / 0.12 / 0.37 / 0.03 | 0.18 | 8.4 | 0.45 | 0.006 |
| E4 subtle | 0.44 / 0.12 / 0.38 / 0.07 | 0.46 | 3.7 | 0.33 | 0.004 |
| E5 slow drift | 0.22 / 0.13 / 0.61 / 0.04 | 0.30 | 3.9 | 0.30 | 0.004 |

Reading the table:
- **Flapping.** Even in the stationary world, the selector changes strategy about 2.6 times per world, and it places 14% of steps on RECENT, which is poor there.
- **Misclassification.** A 100-step block is counted as misclassified when the active strategy's block loss is more than 0.005 above the hindsight-best simple strategy in that block. This happened in 14–45% of blocks across environments in R011B, and in 25–56% in R011 v1.
- **Gate.** In R011 the gate was closed on 98% of steps. In R011B it was closed on 18–67% of steps, so the recalibration opened it. The remaining failure is in the estimates, not in the gate.

## 5. Why it fails (diagnosis, not a proof)

1. **The estimates are plausibly too noisy at this window (hypothesis, not measured).** The selector ranks strategies by a discounted mean over about 50 steps (γ_p = 0.98). In the stationary world H beats F by about 0.0045 Brier. I did not compute the standard error of a 50-step discounted difference; a direct measurement would test this.
2. **Hysteresis and the gate work only in a narrow band.** The R011 defaults (m = 0.02, u = 0.01) are too large for these gaps, so the selector stays put. Smaller values let it flap. The dev grid found no setting in between that beats the mixture.
3. **Switching cost is not the driver.** With c_sw ∈ {0, 0.5, 2}, the gap to the mixture barely moves.
4. **The mixtures do better because they average.** A2 and A4 never commit to one strategy, so their noise averages out. A hard selector pays for every wrong commitment in full.

These are diagnoses from these runs. They are not tested alternatives. The window length γ_p was held at 0.98 throughout. It is the natural next axis, and it is untested.

## 6. Limits and what would change the conclusion

- Six synthetic environments, Bernoulli outcomes, no side information, one selector design. A different selector (longer windows, shrinkage toward the mixture, or a regret-bounded switch rule) could behave differently. None was tested here.
- The switching cost (0.5 per switch) is a modelling choice. Mixtures are not charged a switching cost, which favours them. The switch-cost table shows this does not change the conclusion.
- The dev seeds chose the R011B setting. R011B tests only that setting, on new seeds, and it failed.
- A test of a different window length (γ_p) would need its own pre-registration and new seeds. Exploring it on the dev seeds first is reasonable and would be exploratory.

## 7. What this does and does not show

- It does show that this specific context-sensitive selector, in these synthetic worlds, does not beat the simpler mixture or the fixed mix on mean loss, under the two calibrations tested.
- It does not show that selection between simple strategies can never beat increasing complexity. It also does not show that the adaptive mixtures are generally superior, which the R010 results already qualified.
- It does not support any claim that the system has practical wisdom, judgement or intelligence. The "phronesis" name refers to the design question (choose a strategy for a circumstance), and this experiment answers only the narrow question above.
- It does not reproduce or refute any R009 figure.

## 8. Revision record

| Revision | Date | What changed |
|---|---|---|
| 1 | 27 December 2026 | R011 (v1) and R011B reports. Both confirmatory runs failed all four primary tests. Diagnoses and limits recorded. |
