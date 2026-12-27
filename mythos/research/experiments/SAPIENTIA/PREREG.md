# SAPIENTIA sequence R012 to R015: pre-registration

27 December 2026. Committed before any run on evaluation seeds. Synthetic worlds only. Script: `tools/sapientia_r012_r015.py`.

Seeds: development 20280101, evaluation 20280115. Every test is a paired mean difference over worlds with a percentile bootstrap (10,000 resamples) at 98.75% (Bonferroni over the four tests of each experiment). Lower loss is better throughout. "A < B" is supported when the upper bound of A − B is below 0. "A noninferior to B (m)" is supported when the upper bound is below m.

## R012 DISCERNMENT: when is more information worth its cost?

A binary state is guessed after buying signals that are right with probability q, at 0.01 each; a wrong guess costs 1. The truth is then revealed. 2,000 rounds, 400 worlds. Policies sample until one answer leads by k.

Environments: FIXED (q = 0.7) and VARYING (q redrawn every 50 rounds from 0.5, 0.6, 0.7, 0.8, 0.9).

Policies: FIX (one k, chosen on development seeds per environment); MYOPIC (buys a signal only if that one signal pays for itself, q known); ADAPT (estimates q from revealed truths, uses the cost-minimising k); PROBE (ADAPT, plus one signal bought every 10th round when it would otherwise buy none); ORACLE (knows q).

- D1: VARYING, ADAPT < FIX. D2: FIXED, ADAPT noninferior to FIX (0.002). D3: FIXED, FIX < MYOPIC. D4: VARYING, PROBE < ADAPT.

## R013 NOESIS: does seeking discriminating evidence help?

A hidden rule on 5 yes/no inputs. NARROW hypotheses: 243 single conjunctions. WIDE: rules made of two conjunctions joined by "or". 16 queries, answers wrong 5% of the time. Loss: share of the 32 inputs finally predicted wrongly. 300 worlds per truth type.

Query choice: RANDOM; POSITIVE (ask where the leading hypothesis says yes); DISCRIM (ask where hypotheses are most evenly split). Hypothesis space: NARROW; GROW (switch to narrow plus wide once wide's evidence is 3 times narrow's); MIX (both from the start, prior 0.9 and 0.1).

- N1: truth narrow, DISCRIM-NARROW < POSITIVE-NARROW. N2: truth wide, RANDOM-NARROW < DISCRIM-NARROW (discrimination misleads when the truth is not among the hypotheses). N3: truth wide, DISCRIM-GROW < DISCRIM-NARROW. N4: truth narrow, DISCRIM-GROW noninferior to DISCRIM-NARROW (0.01).

## R014 METANOIA: revise the settings or the representation?

Predict a yes/no outcome from 6 binary features. The agent's representation uses features 0 and 1. 2,000 steps; a change at 1,000; Brier loss is scored after it. 400 worlds. Worlds: SAME (no change); PARAM (same features, new probabilities); STRUCT (a third feature becomes relevant).

Agents (all with counts discounted by 0.99): RETUNE (features 0 and 1 only); REVISE (moves to a representation with one added feature when its discounted log score leads by 3); MIX (weights all five representations by discounted score); RICH (all six features).

- M1: STRUCT, REVISE < RETUNE. M2: SAME, REVISE noninferior to RETUNE (0.001). M3: PARAM, REVISE noninferior to RETUNE (0.001). M4: STRUCT, MIX < REVISE.

## R015 SAPIENTIA: deciding under competing goals

Choose one of 8 options scored on 3 goals plus a harm. Estimates have noise of standard deviation 0.2 to 2 that differs by option and is known. Goal weights are random and known. True harm above 1 costs 3. Loss: shortfall from the best option. 20,000 decisions. Worlds: NORMAL values and HEAVY (Student t, 2 degrees of freedom, scaled by 0.5).

Policies: NAIVE (trust the estimates); CAUTIOUS (shrink estimates towards 0 by reliability and charge expected harm, assuming NORMAL in both worlds); MAXIMIN (best worst goal, on shrunk estimates, same harm charge); FIRST (first option whose shrunk total is above 0.5 with expected harm charge below 0.5, else CAUTIOUS).

- S1: NORMAL, CAUTIOUS < NAIVE. S2: HEAVY, CAUTIOUS < NAIVE. S3: NORMAL, CAUTIOUS < MAXIMIN. S4: NORMAL, FIRST noninferior to CAUTIOUS (0.1).

## Expectations

I expect D1 to D4, N1, N3, M1, M4, S1 and S3 to hold. N2, N4, M2, M3, S2 and S4 are genuinely uncertain. S1 and S3 are near-certain by construction and serve mainly as checks. Failures are reported as failures.

## Note added before the evaluation run

The script was exercised once on development seeds with a quarter of the worlds, to check it and to choose FIX (k = 4 for FIXED, 3 for VARYING; `dev.json`). That run already pointed against D1, D2, N2 and (narrowly) M3. No hypothesis, margin or setting was changed because of it.
