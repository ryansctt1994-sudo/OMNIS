# R011B — Results (recalibrated PHRONESIS, fresh seeds)

results.json sha256: 272da8286e832fe3ca1abc7b97ec11b5666f77a801382f92c99c0248da7d8908

Setting (selected on dev seeds, addendum B): m = 0.01, k = 20, u = 0.0005; gamma_p = 0.98; c_sw = 0.5.
Pre-registration: research/experiments/R011/PREREG.md and PREREG_ADDENDUM_B.md (committed before the run).

## Primary verdicts (98.75% percentile bootstrap, 500 fresh seeds, base 20270201)

| Test | Mean | 98.75% CI | Rule | Supported |
|---|---:|---|---|---|
| P1_E0_PH_minus_A2 | +0.003562 | [+0.003158, +0.003981] | CI upper bound < 0 | no |
| P2_E1_PH_minus_bestsimple | +0.001892 | [+0.001581, +0.002217] | CI upper bound < 0.001 | no |
| P3_E2_PH_minus_A2 | +0.001580 | [+0.001265, +0.001926] | CI upper bound < 0 | no |
| P4_pooled_PH_minus_A4 | +0.002960 | [+0.002833, +0.003084] | CI upper bound < 0 | no |

## Mean metric M by environment

| Environment | H | R | F | C | A2 | A4 | PH | GLOBAL | ORACLE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E0_stationary | 0.211239 | 0.229259 | 0.215852 | 0.216405 | 0.211846 | 0.212286 | 0.215408 | 0.247995 | 0.206194 |
| E1_drift | 0.146628 | 0.103991 | 0.113665 | 0.106672 | 0.104130 | 0.104349 | 0.105884 | 0.244967 | 0.079888 |
| E2_abrupt | 0.235542 | 0.232281 | 0.225070 | 0.228467 | 0.225570 | 0.223780 | 0.227150 | 0.249320 | 0.206597 |
| E3_recurring | 0.236300 | 0.245951 | 0.234739 | 0.245311 | 0.234780 | 0.234250 | 0.238536 | 0.249315 | 0.206802 |
| E4_subtle | 0.210571 | 0.225419 | 0.213105 | 0.216771 | 0.211051 | 0.211068 | 0.214200 | 0.248094 | 0.202612 |
| E5_slow_drift | 0.199675 | 0.205515 | 0.196712 | 0.204560 | 0.198205 | 0.197062 | 0.199377 | 0.247552 | 0.183104 |

## Diagnostics (exploratory)

- E0_stationary: labels H 0.523, R 0.137, F 0.281, C 0.060; uncertain 0.576; PH switches 2.59; misclassified blocks 0.309
- E1_drift: labels H 0.002, R 0.836, F 0.154, C 0.009; uncertain 0.672; PH switches 1.72; misclassified blocks 0.142
- E2_abrupt: labels H 0.176, R 0.190, F 0.579, C 0.054; uncertain 0.444; PH switches 3.44; misclassified blocks 0.339
- E3_recurring: labels H 0.479, R 0.124, F 0.370, C 0.027; uncertain 0.178; PH switches 8.44; misclassified blocks 0.445
- E4_subtle: labels H 0.436, R 0.115, F 0.380, C 0.069; uncertain 0.464; PH switches 3.72; misclassified blocks 0.329
- E5_slow_drift: labels H 0.221, R 0.130, F 0.613, C 0.036; uncertain 0.298; PH switches 3.89; misclassified blocks 0.295

Pairwise differences: pairwise.md (exploratory).

## Determinism

Hashes 272da8286e832fe3ca1abc7b97ec11b5666f77a801382f92c99c0248da7d8908 and 272da8286e832fe3ca1abc7b97ec11b5666f77a801382f92c99c0248da7d8908; match: True.

## Limits

One selected setting on new seeds. The dev seeds chose it. Synthetic worlds; Bernoulli outcomes; no side information; mixtures not charged a switching cost. No claim about practical wisdom, intelligence, consciousness or real systems.
