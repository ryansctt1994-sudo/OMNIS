# R010 — Results

results.json sha256: d932065f7b6bd66cb7ee2eb272bfc4585b10519eeee97ebbdf9a274505eb9708

Pre-registration: research/experiments/R010/PREREG.md (committed before any run).
Verdicts use the pre-registered quantities only (PREREG §4). Everything else is exploratory.

## Primary verdicts (98.75% percentile bootstrap, 10,000 resamples over 500 seeds)

| Test | Mean difference | 98.75% CI | Rule | Supported |
|---|---:|---|---|---|
| H1_E0_ADAPTIVE_minus_HISTORICAL | +0.000606 | [+0.000587, +0.000626] | CI lower bound > 0 | yes |
| H2_E2_CHANGEPOINT_minus_HISTORICAL | -0.008929 | [-0.009757, -0.008125] | CI upper bound < 0 | yes |
| H3_E1_ADAPTIVE_minus_FIXED_DUAL | -0.009503 | [-0.009836, -0.009175] | CI upper bound < 0 | yes |
| H4_E3_ADAPTIVE_minus_best_simple | -0.001597 | [-0.001784, -0.001421] | CI upper bound < 0.005 | yes |

## Mean Brier loss by environment (lower is better; scored steps t >= 200)

| Environment | HISTORICAL | RECENT | FIXED_DUAL | ADAPTIVE | CHANGEPOINT | GLOBAL | ORACLE |
|---|---:|---:|---:|---:|---:|---:|---:|
| E0_stationary | 0.211468 | 0.229270 | 0.215931 | 0.212074 | 0.215051 | 0.248178 | 0.206396 |
| E1_drift | 0.146865 | 0.104321 | 0.113958 | 0.104455 | 0.105609 | 0.244173 | 0.080359 |
| E2_abrupt | 0.235684 | 0.232006 | 0.224929 | 0.225379 | 0.226756 | 0.249404 | 0.206442 |
| E3_recurring | 0.235969 | 0.245519 | 0.234360 | 0.234361 | 0.241198 | 0.249344 | 0.206337 |

## Ranking (best first)

- E0_stationary: ORACLE < HISTORICAL < ADAPTIVE < CHANGEPOINT < FIXED_DUAL < RECENT < GLOBAL
- E1_drift: ORACLE < RECENT < ADAPTIVE < CHANGEPOINT < FIXED_DUAL < HISTORICAL < GLOBAL
- E2_abrupt: ORACLE < FIXED_DUAL < ADAPTIVE < CHANGEPOINT < RECENT < HISTORICAL < GLOBAL
- E3_recurring: ORACLE < FIXED_DUAL < ADAPTIVE < HISTORICAL < CHANGEPOINT < RECENT < GLOBAL

## Where a simpler predictor beats an adaptive one (reported, no verdict)

Positive mean = the simple predictor (best of HISTORICAL and RECENT, per seed) has higher loss.

| Environment | best simple − ADAPTIVE | 98.75% CI | best simple − CHANGEPOINT | 98.75% CI |
|---|---:|---|---:|---|
| E0_stationary | -0.000606 | [-0.000626, -0.000587] | -0.003584 | [-0.003830, -0.003346] |
| E1_drift | -0.000135 | [-0.000147, -0.000123] | -0.001288 | [-0.001381, -0.001202] |
| E2_abrupt | +0.005247 | [+0.005050, +0.005441] | +0.003871 | [+0.003552, +0.004186] |
| E3_recurring | +0.001597 | [+0.001421, +0.001784] | -0.005240 | [-0.005522, -0.004951] |

## Diagnostics

- E0_stationary: mean wH (scored) 0.904; recent-window fraction (scored) 0.154; alarms per world 3.96
- E1_drift: mean wH (scored) 0.038; recent-window fraction (scored) 0.914; alarms per world 67.64
- E2_abrupt: mean wH (scored) 0.516; recent-window fraction (scored) 0.557; alarms per world 35.64
- E3_recurring: mean wH (scored) 0.735; recent-window fraction (scored) 0.516; alarms per world 16.93
- E2 detection delay: 500 of 500 worlds alarmed after t = 1000; median delay 48.5 steps

## Exploratory sweeps (reported, not used for verdicts)

Full tables are in results.json under `sweeps`.

- eta_ADAPTIVE
- changepoint_window
- changepoint_delta
- changepoint_lam
- drift_sigma_0.05

## Determinism

The full computation was run twice; results hashes: d932065f7b6bd66cb7ee2eb272bfc4585b10519eeee97ebbdf9a274505eb9708 and d932065f7b6bd66cb7ee2eb272bfc4585b10519eeee97ebbdf9a274505eb9708; match: True.

## Limits

Synthetic worlds only; one change type per environment; Bernoulli outcomes; no side information; ORACLE is a reference. These results do not support general claims about memory, learning, existence, freedom or dignity, and they do not reproduce any historical R009 figure.
