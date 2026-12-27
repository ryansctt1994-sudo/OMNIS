# R009R — Report

Protocol: PREREG.md (committed before the run; addendum committed before the run).
Code: tools/r009r_recurring_concept.py. Outputs: results.json, results.md (sha256 receipt in results.md).
Run: 27 December 2026. Result label: LOCALLY_REPRODUCED (the run is deterministic; no independent reproduction yet).
Historical R009 numbers: not reproduced. Those figures remain REPORTED only.

## Primary result (pre-registered)

Condition 0, drift σ = 0.15, 500 seeds, 1800 scored steps per seed:

| predictor | mean Brier loss |
|---|---:|
| ORIGINAL (slow count estimate) | 0.146017 |
| RECENT (fast EWMA, reference) | 0.103232 |
| DUAL (equal mix of the two) | 0.112963 |
| GLOBAL (pooled baseline) | 0.244442 |
| ORACLE (true probability, reference only) | 0.079448 |

- DUAL − ORIGINAL = −0.033054, 95% paired bootstrap CI [−0.033670, −0.032446]. DUAL was lower on all 500 seeds.
- H1 success criteria (CI upper bound below 0, and mean at most −0.005): **met**.

## Control (pre-registered), σ = 0

- DUAL − ORIGINAL = +0.004516, CI [+0.004410, +0.004622]. ORIGINAL is better on all seeds.
- H2 (the slow estimator is at least as good when nothing drifts): **supported**.

## Exploratory sweep (not used for the verdict)

| condition | DUAL − ORIGINAL (mean) | 95% CI | seeds DUAL better |
|---|---:|---|---:|
| σ 0.02 | +0.000633 | [+0.000476, +0.000789] | 0.314 |
| σ 0.05 | −0.010459 | [−0.010776, −0.010153] | 1.000 |
| σ 0.15, w 0.25 | −0.040955 | [−0.041757, −0.040128] | 1.000 |
| σ 0.15, w 0.75 | −0.019404 | [−0.019765, −0.019045] | 1.000 |

## What this shows, and what it does not

1. The proposed mechanism works in the sense pre-registered: under drift, a fast-timescale component added to a slow estimate lowers Brier loss against the slow estimate alone, and the effect reverses under stationarity. The direction matches the historical claim that dual memory beats original memory. The size is this simulation's, not the historical one.
2. **Negative finding.** In the primary condition, RECENT alone (0.103) beats DUAL (0.113). The gain over ORIGINAL comes from the fast component. The equal mix is not the best predictor here. This was not a pre-registered comparison, so it is reported as an observation, not a verdict. Any claim that "dual" is the best memory would be wrong on this evidence.
3. **The effect depends on drift.** At σ = 0.02 there is no benefit (dual is slightly worse). At σ = 0.05 DUAL beats ORIGINAL, and it is the best of the three there (RECENT 0.179, DUAL 0.175, ORIGINAL 0.186). The sign flips with drift, so "dual memory is better" is a claim about drifting environments, not a general one.
4. The weight sweep at σ = 0.15 shows that more weight on the fast component (w = 0.25) gives a larger gain over ORIGINAL, closer to RECENT. This again points at the fast component, not at the mixture, as the source of the gain.
5. The oracle gap is large (0.113 against 0.079 for DUAL under drift). Much of the remaining loss is irreducible given the drift and the noise; a better predictor is not guaranteed by this result.
6. The environment is synthetic and fixed: uniform recurrence, a Gaussian random walk on logits, and no adversarial or structured change. Results do not transfer to other environments without a new pre-registration.

## Evidence labels

- Historical R009 (dual memory 0.08668 etc.): REPORTED. Not recovered, not reproduced.
- R009R H1 and H2 results: LOCALLY_REPRODUCED, deterministic, pre-registered. Not independently reproduced.
- Mechanism claim (fast component drives the gain under drift): PROPOSED from the sweep. Needs a test that varies the fast component alone.

## Name clarity

Three different experiments carry the label "R009" in this workspace and should not be confused:
- the historical MAGNA R009 recurring-concept experiment (not located);
- AURORA R009, epistemic independence and audit allocation (Drive, Campaign 003; its own manifest checks pass; its own report marks 0 independent reproductions);
- BASA R009, predictive query selection (Drive; its own receipts report a Brier improvement in a synthetic setting, under a frozen protocol).

This report is a fourth, separate experiment, labelled R009R.
