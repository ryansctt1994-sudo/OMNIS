# R010 — Adaptive memory selection: report

Date: 27 December 2026. Standing: pre-registered synthetic experiment. Results are CANDIDATE_UNRATIFIED evidence about the stated synthetic environments only.

Pre-registration: `PREREG.md`, committed in `e1ade5f` before any R010 code existed. The script was committed in `d02aa63` before it was run. No file in the protocol was changed after the run.
Outputs: `results.json` (verdicts, per-seed means, sweeps), `results.md` (summary), `pairwise.md` (exploratory pairwise table, bound to results.json by hash), `timing.json` (informational).
Code: `tools/r010_adaptive_memory.py` (main), `tools/r010_pairwise.py` (exploratory table).
Receipt: results.json sha256 `d932065f7b6bd66cb7ee2eb272bfc4585b10519eeee97ebbdf9a274505eb9708`. The full computation was run twice in the same process with identical hashes.

## 1. Summary

- All four pre-registered hypotheses are supported, with the directions and CI rules fixed in advance (table 2.1).
- The result that matters most is in the sections the protocol did not pre-register. Under drift, a single recent memory beats adaptive weighting. In the abrupt-change world, a fixed 50/50 mix beats both adaptive methods. In the recurring world, adaptive weighting ties with the fixed mix, so the gain over the historical memory comes from mixing and not from adaptation.
- The simpler methods win in the stationary world, as H1 predicted. So adaptation costs something where nothing changes.
- The adaptive methods' advantages depend on settings. The advantage of adaptive weighting over the fixed mix under drift reverses at drift scale 0.05. In the abrupt-change world, adaptive weighting beats the fixed mix at η = 0.5, and does not at η = 2 (the pre-registered value) or η = 8.
- No single method was best across the four environments.

## 2. Pre-registered verdicts

### 2.1 Primary tests (98.75% percentile bootstrap, 10,000 resamples over 500 seeds)

| Test | Mean difference | 98.75% CI | Rule | Result |
|---|---:|---|---|---|
| H1 (E0 stationary): ADAPTIVE − HISTORICAL | +0.000606 | [+0.000587, +0.000626] | lower bound > 0 | supported: HISTORICAL beats ADAPTIVE |
| H2 (E2 abrupt): CHANGEPOINT − HISTORICAL | −0.008929 | [−0.009757, −0.008125] | upper bound < 0 | supported: CHANGEPOINT beats HISTORICAL |
| H3 (E1 drift): ADAPTIVE − FIXED_DUAL | −0.009503 | [−0.009836, −0.009175] | upper bound < 0 | supported: ADAPTIVE beats the fixed mix |
| H4 (E3 recurring): ADAPTIVE − min(HISTORICAL, RECENT) per seed | −0.001597 | [−0.001784, −0.001421] | upper bound < 0.005 | supported: non-inferior within the margin |

The 98.75% level is a Bonferroni split of α = 0.05 over four tests. H4 compares against the per-seed best of the two simple memories chosen in hindsight. That comparator is the stronger baseline, so passing it is the harder result. H4 does not compare against FIXED_DUAL. Section 3.3 shows that FIXED_DUAL matches ADAPTIVE in this environment.

### 2.2 Mean Brier loss (lower is better; scored steps t ≥ 200; 500 worlds)

| Environment | HISTORICAL | RECENT | FIXED_DUAL | ADAPTIVE | CHANGEPOINT | GLOBAL | ORACLE |
|---|---:|---:|---:|---:|---:|---:|---:|
| E0 stationary | 0.211468 | 0.229270 | 0.215931 | 0.212074 | 0.215051 | 0.248178 | 0.206396 |
| E1 drift | 0.146865 | 0.104321 | 0.113958 | 0.104455 | 0.105609 | 0.244173 | 0.080359 |
| E2 abrupt | 0.235684 | 0.232006 | 0.224929 | 0.225379 | 0.226756 | 0.249404 | 0.206442 |
| E3 recurring | 0.235969 | 0.245519 | 0.234360 | 0.234361 | 0.241198 | 0.249344 | 0.206337 |

ORACLE is the true probability and is a reference lower bound, not a method. GLOBAL (one pooled count) is worst in every environment, as expected.

## 3. Where simpler methods win (not pre-registered unless stated)

Each line gives the mean difference and its 98.75% CI from `pairwise.md`. Negative means the first-named predictor has lower loss.

### 3.1 Stationary (E0)

- HISTORICAL beats ADAPTIVE by 0.000606 [0.000587, 0.000626]. This is H1, pre-registered and supported. The adaptive method's weight on RECENT averages 0.096 over the scored steps (mean w_H = 0.904), and that weight costs loss when nothing changes.
- HISTORICAL beats CHANGEPOINT by 0.003584 [0.003346, 0.003830]. Its alarms average 3.96 per world, and the recent window covers 15% of scored steps. Those false alarms are the cost.
- HISTORICAL beats FIXED_DUAL by 0.004463. The fixed mix is worse than the simple slow memory when nothing changes.

### 3.2 Drift (E1)

- RECENT beats ADAPTIVE by 0.000135 [0.000123, 0.000147]. The adaptive weight averages 0.038 on HISTORICAL, so ADAPTIVE is effectively RECENT with a small overhead. The gap is small, but its CI excludes zero.
- RECENT beats CHANGEPOINT by 0.001288. CHANGEPOINT raised 67.6 alarms per world and was in recent mode for 91% of scored steps.
- ADAPTIVE beats CHANGEPOINT by 0.001153 in this world.
- RECENT beats FIXED_DUAL by 0.009637. This matches the direction R009R reported (recent beat the dual mix under drift). The two runs use different generators, so this is a directional agreement only, not a numerical replication.

### 3.3 Abrupt change (E2)

- CHANGEPOINT beats HISTORICAL (H2, supported): −0.008929.
- FIXED_DUAL beats ADAPTIVE by 0.000450 [0.000260, 0.000638].
- FIXED_DUAL beats CHANGEPOINT by 0.001826 [0.001527, 0.002134].
- So the fixed mix is the best non-oracle method in this world at the pre-registered settings. The adaptive methods improve on the simple memories but not on the fixed mix.
- The CHANGEPOINT detector raised at least one alarm after the change in 500 of 500 worlds, with a median delay of 48.5 steps. It raised 35.6 alarms per world in total. Not all of them can be credited to the change (the alarm count was not split by cause), so the detection figures do not show that every alarm was a correct detection. The switching costs are one plausible reason the fixed mix stays ahead; this was not tested separately.

### 3.4 Recurring (E3)

- FIXED_DUAL ties ADAPTIVE: difference −0.000001 [−0.000149, +0.000151]. The fixed 50/50 mix matches adaptive weighting here. The gain of ADAPTIVE over HISTORICAL (0.001608, H4-type comparison) is therefore reproduced by mixing, not by adapting the weights.
- The ranking line in `results.md` lists FIXED_DUAL before ADAPTIVE. That order comes from a difference of 10⁻⁶ and should be read as a tie.
- HISTORICAL beats CHANGEPOINT by 0.005229. CHANGEPOINT raised 16.9 alarms per world. The likely cause is its switching to recent memory when a regime changes, but that mechanism was not tested separately.
- RECENT is the worst simple memory here (0.245519). It lags each regime switch.

### 3.5 Summary of simple-method wins

| Environment | Simplest method that is best among non-oracle methods (CI-supported) | Adaptive method position |
|---|---|---|
| E0 stationary | HISTORICAL | ADAPTIVE loses to HISTORICAL (pre-registered H1) |
| E1 drift | RECENT | ADAPTIVE loses to RECENT by 0.000135 |
| E2 abrupt | FIXED_DUAL | ADAPTIVE loses to FIXED_DUAL by 0.000450 |
| E3 recurring | ADAPTIVE and FIXED_DUAL tied | ADAPTIVE ties with FIXED_DUAL |

## 4. Sensitivity (exploratory; not used for verdicts)

Every sweep uses the same worlds as the primary run. The sweeps were chosen after the primary run, so none of them can count as confirmation. A confirmatory test of any setting would need a new pre-registration on new seeds.

### 4.1 Hedge learning rate η (ADAPTIVE)

| η | E0: A − H | E1: A − H | E2: A − H | E3: A − H | E0: A − FD | E1: A − FD | E2: A − FD | E3: A − FD |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | +0.00196 | −0.04183 | −0.01173 | −0.00251 | −0.00250 | −0.00892 | −0.00097 | −0.00090 |
| 2 (primary) | +0.00061 | −0.04241 | −0.01031 | −0.00161 | −0.00386 | −0.00950 | +0.00045 | +0.00000 |
| 8 | +0.00059 | −0.04244 | −0.00919 | −0.00033 | −0.00388 | −0.00953 | +0.00156 | +0.00128 |

- H1's direction (ADAPTIVE worse than HISTORICAL in E0) holds at all three η.
- ADAPTIVE beats FIXED_DUAL in E1 at all η. In E2 and E3 the sign depends on η. At the primary η = 2, ADAPTIVE loses to the fixed mix in E2 and ties it in E3.

### 4.2 CHANGEPOINT parameters

| Setting | E0: CP − H | E2: CP − H | E0 alarms/world | E2 alarms/world |
|---|---:|---:|---:|---:|
| δ = 0.005 | +0.00485 | −0.00850 | 5.67 | 39.66 |
| δ = 0.01 (primary) | +0.00358 | −0.00893 | 3.96 | 35.64 |
| δ = 0.02 | +0.00180 | −0.00930 | 1.79 | 29.03 |
| λ = 0.5 | +0.01318 | −0.00579 | 26.27 | 99.66 |
| λ = 1.0 (primary) | +0.00358 | −0.00893 | 3.96 | 35.64 |
| λ = 2.0 | +0.00020 | −0.00833 | 0.20 | 12.04 |
| W = 50 | +0.00211 | −0.00867 | 3.96 | 35.64 |
| W = 100 (primary) | +0.00358 | −0.00893 | 3.96 | 35.64 |
| W = 200 | +0.00595 | −0.00831 | 3.96 | 35.64 |

- A larger threshold λ = 2 almost removes CHANGEPOINT's stationary cost (+0.0002) while keeping most of its abrupt-change gain (−0.0083). That is a useful lead, but λ was selected by looking at both environments on the same worlds, so it is an exploratory finding, not a tuned result.

### 4.3 Drift scale in E1

At σ = 0.05 (primary σ = 0.15):
- ADAPTIVE − FIXED_DUAL = **+0.001759**. Under slower drift, adaptive weighting is worse than the fixed mix. The H3 advantage does not hold at this scale.
- RECENT − HISTORICAL = −0.006224, and CHANGEPOINT − HISTORICAL = −0.006002. Under slow drift the recent memory still beats the historical one.

Only one alternative scale was tested. The H3 result is therefore established at σ = 0.15 only, and its sign reverses at σ = 0.05.

## 5. Computational cost

Analytic counts (not measured) of arithmetic operations per scored step per seed, from the update formulas in PREREG §3, excluding indexing and random draws. Each count assumes a separate implementation of each predictor:

| Predictor | State per world (numbers) | Approx. arithmetic ops per step |
|---|---:|---:|
| HISTORICAL | 2K = 40 | 7 |
| RECENT | K = 20 | 5 |
| FIXED_DUAL | 3K = 60 | 15 (HISTORICAL + RECENT + mix) |
| ADAPTIVE | 3K + 2 = 62 | about 29 (both experts, the sigmoid weight, two discounted losses, the mix) |
| CHANGEPOINT | 3K + 2 = 62 | about 20 (both experts, the CUSUM and the window counter) |
| GLOBAL | 2 | 7 |

- ADAPTIVE costs about four times HISTORICAL per step and needs three times its state. It buys a mixture that, in these worlds, did not beat the fixed mix in E2 and E3.
- In the code all predictors share one loop, so per-predictor wall-clock time was not measured. The whole computation (all seven predictors, four environments, 500 seeds, 2,000 steps) took 6.39 s on the container (`timing.json`, machine-dependent, not used for any verdict).

## 6. Deviations and honest notes

1. **The pairwise table.** PREREG §6 lists full pairwise differences. The main script does not produce them, so they were added by `tools/r010_pairwise.py`, a separate script that reads the same worlds and checks that its recomputed means match results.json to six decimal places. The main script, its output and the verdicts are unchanged by this. The pairwise table does not affect any verdict.
2. **Sweep and analysis choices.** Sections 3 and 4 are post hoc. They are labelled as such and are not used for verdicts.
3. **Ties.** Two tied pairs (E3 FIXED_DUAL vs ADAPTIVE) appear in `results.md` as ordered rankings. Read them as ties.
4. **Analytic cost counts** are approximate and labelled as such.
5. **The determinism check** reruns the full computation in the same process. It does not test cross-machine floating-point reproducibility.

## 7. Limits

- Synthetic worlds only. One change type per environment. Bernoulli outcomes. No side information. The concept count (K = 20) and horizon (T = 2,000) were chosen for this study.
- The drift in E1 is an unbounded random walk on logits. By the end of a world the logits have spread a great deal, so outcomes become close to deterministic, and that may favour recent memory. A bounded drift is a sensible follow-up.
- The CIs quantify sampling over world draws with the stated dynamics. They do not cover uncertainty about the dynamics themselves, which is why the sweeps matter.
- The H4 comparator is a per-seed hindsight minimum over two predictors. It does not include the fixed mix. Section 3.4 shows what the comparison leaves out.
- ORACLE is a reference only.
- These results support or fail the stated hypotheses in the stated worlds. They do not support any claim about memory, learning, intelligence, existence, freedom or dignity, and they do not reproduce any R009 figure.

## 8. What this changes in the research record

- The R009R motivation holds in direction: under drift, the recent memory beats the fixed dual mix. It does not carry over to the abrupt and recurring environments without qualification.
- The question "does adaptive memory selection help?" has a conditional answer in this design: it helps against the simple memories when the environment changes (E1, E2, E3), it costs a little when nothing changes (E0), and it does not beat a fixed mix in the abrupt and recurring worlds.
- A follow-up that would sharpen the answer: a bounded drift; a confirmatory test of λ = 2 for CHANGEPOINT on new seeds; and a pre-registered comparison of ADAPTIVE against the fixed mix across a range of drift scales and η values.

## 9. Revision record

| Revision | Date | What changed |
|---|---|---|
| 1 | 27 December 2026 | First report. Verdicts as pre-registered; pairwise table, sensitivity sweeps, cost counts; deviations and limits listed. |
