# R011 — Results

results.json sha256: a8937c358c259bf0aa547c26d48a866f8becfd4744823d1dd08a4924eb355a52

Pre-registration: research/experiments/R011/PREREG.md (committed before any run).
Verdicts: four primary tests on the defaults, metric M (Brier plus switch cost). Everything else exploratory.

## Primary verdicts (98.75% percentile bootstrap, 500 fresh seeds)

| Test | Mean | 98.75% CI | Rule | Supported |
|---|---:|---|---|---|
| P1_E0_PH_minus_A2 | +0.004642 | [+0.004300, +0.005012] | CI upper bound < 0 | no |
| P2_E1_PH_minus_bestsimple | +0.008185 | [+0.007668, +0.008711] | CI upper bound < 0.001 | no |
| P3_E2_PH_minus_A2 | +0.001131 | [+0.000706, +0.001575] | CI upper bound < 0 | no |
| P4_pooled_PH_minus_A4 | +0.003380 | [+0.003227, +0.003538] | CI upper bound < 0 | no |

## Mean metric M by environment (lower is better)

| Environment | H | R | F | C | A2 | A4 | PH | GLOBAL | ORACLE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E0_stationary | 0.211596 | 0.229429 | 0.216071 | 0.217108 | 0.212217 | 0.212643 | 0.216859 | 0.248035 | 0.206541 |
| E1_drift | 0.146103 | 0.103926 | 0.113459 | 0.106679 | 0.104058 | 0.104275 | 0.112111 | 0.245193 | 0.079935 |
| E2_abrupt | 0.235448 | 0.231446 | 0.224474 | 0.227855 | 0.224854 | 0.223104 | 0.225985 | 0.249343 | 0.205731 |
| E3_recurring | 0.236379 | 0.245838 | 0.234691 | 0.245350 | 0.234759 | 0.234220 | 0.235558 | 0.249283 | 0.206761 |
| E4_subtle | 0.211450 | 0.226154 | 0.213850 | 0.217975 | 0.211915 | 0.211904 | 0.214965 | 0.247744 | 0.203236 |
| E5_slow_drift | 0.198709 | 0.204537 | 0.195763 | 0.203761 | 0.197240 | 0.196118 | 0.197070 | 0.247810 | 0.182295 |

## Best simple strategy minus PHRONESIS (exploratory; negative = a simple strategy is better)

| Environment | mean | 98.75% CI |
|---|---:|---|
| E0_stationary | -0.005263 | [-0.005636, -0.004923] |
| E1_drift | -0.008185 | [-0.008711, -0.007668] |
| E2_abrupt | -0.001806 | [-0.002216, -0.001418] |
| E3_recurring | -0.001191 | [-0.001399, -0.000999] |
| E4_subtle | -0.003578 | [-0.003972, -0.003204] |
| E5_slow_drift | -0.001387 | [-0.001732, -0.001048] |

## PHRONESIS diagnostics (exploratory)

- E0_stationary: labels H 0.079, R 0.090, F 0.831, C 0.000; uncertain 0.976; PH switches 0.32; C switches 6.45; mean regret 0.005990; misclassified blocks 0.491
- E1_drift: labels H 0.001, R 0.157, F 0.841, C 0.000; uncertain 0.994; PH switches 0.17; C switches 5.00; mean regret 0.008685; misclassified blocks 0.563
- E2_abrupt: labels H 0.036, R 0.106, F 0.858, C 0.000; uncertain 0.937; PH switches 0.39; C switches 5.94; mean regret 0.005212; misclassified blocks 0.371
- E3_recurring: labels H 0.205, R 0.054, F 0.741, C 0.000; uncertain 0.938; PH switches 0.62; C switches 12.70; mean regret 0.005026; misclassified blocks 0.366
- E4_subtle: labels H 0.063, R 0.098, F 0.838, C 0.000; uncertain 0.981; PH switches 0.31; C switches 8.28; mean regret 0.005137; misclassified blocks 0.406
- E5_slow_drift: labels H 0.057, R 0.110, F 0.833, C 0.000; uncertain 0.990; PH switches 0.28; C switches 10.52; mean regret 0.003310; misclassified blocks 0.248

## Switch-cost sensitivity (exploratory; PH minus A2, mean)

| c_sw | E0_stationary | E1_drift | E2_abrupt | E3_recurring | E4_subtle | E5_slow_drift |
|---|---:|---:|---:|---:|---:|---:|
| 0.0 | +0.004553 | +0.008006 | +0.001021 | +0.000627 | +0.002964 | -0.000248 |
| 0.5 | +0.004642 | +0.008053 | +0.001131 | +0.000798 | +0.003050 | -0.000170 |
| 2.0 | +0.004910 | +0.008193 | +0.001459 | +0.001312 | +0.003308 | +0.000061 |

Pairwise differences are in pairwise.md (exploratory, bound to results.json by hash).

## Determinism

Hashes: a8937c358c259bf0aa547c26d48a866f8becfd4744823d1dd08a4924eb355a52 and a8937c358c259bf0aa547c26d48a866f8becfd4744823d1dd08a4924eb355a52; match: True.

## Limits

Synthetic worlds only; one change type per environment (E4 and E5 are added dynamics); Bernoulli outcomes; no side information. Mixtures are not charged a switching cost, which favours them. The switching cost is a modelling choice. These results do not support any claim about practical wisdom, intelligence, consciousness or real systems.
