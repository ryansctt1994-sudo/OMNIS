# R017 to R019: predictions fixed before evaluation

Development seed 20290110 was used to repair the learner and to choose `dev.json`. Evaluation uses 20290120, and tuning of the per-world best rate in A2 uses 20290130. Loss is the share of wrong answers plus the cost of asking; blind guessing costs 0.5. Each test is a difference in loss with a 98.75% bootstrap interval, supported if the upper end is below the margin (0 unless stated).

**The learner.** While *open* it asks every round and acts on the answer. Wrong answers count 2, right ones −1, and at 8 it closes. While *closed* it guesses, and with probability ε a round it checks the source without acting on it. Right counts 1, wrong −2, and at 3 it reopens. Scores never go below 0.

**R017 APERTURA** (80 random worlds). THEORY sets ε from the exact formula in `reachability_theory.py`, given each world's parameters, with no tuning.

- A1: THEORY beats the single best ε found in development (0.1).
- A2: THEORY is within 0.005 of the best ε chosen separately for each world.
- A3: where THEORY says never ask, never asking beats ε = 0.1.
- A4: THEORY beats checking every round.

**R018 CONCORDIA** (groups of ten).

- C1: one steady listener beats none.
- C2: one steady listener beats ten.
- C3: taking turns does as well as one permanent listener (margin 0.005).
- C4: where trusting a bad source does harm, three independent listeners beat three who pass on the same signal.
- C5: there, counting the three copies as one beats counting them as three.
- C6: where a source is rarely good and asking is dear, no steady listener beats one.

**R019 DISCERNMENT** (ε = 0.1). RECOVERS alternates between good and harmful. EXPLOITER tells the truth until trusted and then lies. OBEY acts on its checks, TEST does not, SCAR doubles the evidence it needs after each closure, and FADE halves it again after each 100 rounds of open use.

- E1: against RECOVERS, TEST beats OBEY.
- E2: against EXPLOITER, never asking beats TEST.
- E3: against EXPLOITER, SCAR beats TEST.
- E4: against RECOVERS, TEST beats SCAR (the price of a long memory).
- E5: against RECOVERS, FADE beats SCAR.
- E6: against EXPLOITER, FADE is as good as SCAR (margin 0.001).

A1, A4, C1 to C3, C6 and E1 to E6 had the predicted sign in development. C4 and C5 were given a new setting after development showed almost no effect in the first one, and that setting has not been run.
