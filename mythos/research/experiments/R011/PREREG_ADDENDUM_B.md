# R011 — Pre-registration addendum B: recalibrated PHRONESIS thresholds (R011B)

Date: 27 December 2026. Committed before the extended dev-seed grid is run and before any R011B run.
Standing: this addendum defines a new, separate confirmatory experiment (R011B). It does not change the R011 protocol, R011 settings, or R011 verdicts. R011 is reported as it stands.

## 1. Why an addendum is needed

R011 (research/experiments/R011/PREREG.md; results.md) failed all four primary tests on its committed defaults: m = 0.02, k = 10, u = 0.01, γ_p = 0.98, c_sw = 0.5.

The R011 diagnostics show the cause. In the stationary world the selector stayed in its fallback strategy (FIXED_MIX) on 83% of scored steps and was "uncertain" (gap below u) on 98% of steps. The defaults set the confidence gate u and the hysteresis margin m above the scale of the loss differences these worlds produce. For scale, R010 (research/experiments/R010/pairwise.md) gives the stationary differences: HISTORICAL beats FIXED_DUAL by 0.0045, and ADAPTIVE beats HISTORICAL by only 0.0006. With m = 0.02, the selector could not move from the mixture to HISTORICAL, and with u = 0.01 it was almost never allowed to.

So the R011 result shows that these defaults fail, not that context-sensitive selection fails. The R011 defaults were set by reasoning, not by checking the loss scale. This addendum fixes that, with a rule the data cannot change after the fact.

## 2. Changes

**(a) Extended dev-seed grid (exploratory).** Dev seeds BASE_DEV = 20261228, 300 worlds per environment, all six environments of R011 §2.

- m ∈ {0.0005, 0.001, 0.0025, 0.005, 0.01}
- u ∈ {0.0005, 0.001, 0.0025, 0.005}
- k ∈ {5, 10, 20}
- γ_p = 0.98 and c_sw = 0.5 fixed, as in R011.

That is 60 settings. The R011 v1 grid (m ∈ {0.01, 0.02, 0.04}, u ∈ {0.005, 0.01, 0.02}; 27 settings) is kept in research/experiments/R011/dev_grid.md. It lies entirely above the observed loss scale.

**(b) Selection rule (pre-specified).** Choose the setting with the lowest mean over the six environments of (PHRONESIS − A2) on metric M, computed on the dev seeds. Ties go to the lexicographically smallest (m, k, u). The chosen setting is written to dev_selected_B.json before any R011B run.

**(c) R011B confirmatory run.** Fresh seeds BASE_B = 20270201, 500 worlds per environment, never used by R009, R010, R011 or the dev grid. The selected setting only. The four primary tests P1–P4 are identical to R011 §4 (same metric M, same CI level 98.75%, same rules, same bootstrap generator family with BASE_B in place of BASE_CONF). The predictions in R011 §4 are restated before the run:
- E0: PH beats A2 (P1).
- E1: PH is within 0.001 of min(H, R) (P2).
- E2: PH beats A2 (P3).
- P4 is open.

**(d) Status of the result.** R011B is a separate experiment. Its verdict is reported whatever it is. It does not overwrite R011. If R011B passes, the claim is about the selected setting on new seeds in these six environments. It does not show that the setting is best overall, because only the selected setting carries confirmatory status.

## 3. What this addendum does not change

- The R011 protocol, settings, hypotheses, metric and tests.
- The R011 verdicts (all four unsupported).
- The R011 switching-cost model (c_sw = 0.5) and the fact that mixtures are not charged a switching cost.

## 4. Limits

- The dev seeds chose the setting. R011B tests it on new seeds, but only that one setting.
- Six synthetic environments. The thresholds are in Brier units and are tied to these worlds' loss scale, so they do not transfer to other loss scales without re-calibration.
