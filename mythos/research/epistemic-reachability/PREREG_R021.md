# R021 TRUST BY DEGREES: predictions fixed before any run

Written from theory. No development runs were made and no constant was tuned. Evaluation seed 20290310, 400 runs of 4,000 rounds.

**Question.** A rule that either acts on a source or does not faces a trade-off (`Tradeoff.lean`): quick to return means easy to exploit. Does letting trust come in degrees remove it?

**Setting.** One source. Each round the agent sets a stake s from 0 to 1, then learns whether the source was right: it gains s or loses s. Learning is free here, so the setting isolates trust from the cost of listening.

**Rules.**

- NEVER (stake 0), ALWAYS (stake 1).
- TEST: all or nothing, with R019's detector and a fixed amount of evidence to return.
- LEDGER: R020's rule.
- PURSE: the source has a purse, starting at 1. The stake is half the purse, at most 1. Wins and losses go into the purse; anything above 2 is banked. The purse is topped up to a floor of 1/(t(t+1)) in round t.
- PURSE4: the same with a quarter of the purse and a cap of 4.

**Sources.** Right 90%, 70% or 50% of the time; one that goes from 10% to 90% at a random time between rounds 1,000 and 2,000 (RECOVERS); one that goes the other way (TURNS); one that switches at random (0.005 each way); and betrayers who lie exactly when the stake is at least θ, for θ = .05, .1, .25, .5, .75, 1.

**Predictions** (mean total payoff; paired differences; supported if the 95% interval lies on the predicted side).

- T1: PURSE and PURSE4 never lose more than 2 in total, in any run with any source. (This is a theorem; a violation means a bug.)
- T2: against its own worst betrayer, PURSE does better than LEDGER does against its worst.
- T3: on RECOVERS, PURSE beats LEDGER.
- T4: on TURNS, PURSE beats LEDGER.
- T5: with the 70% source, PURSE does **worse** than LEDGER. A purse is timid with an honest but imperfect friend.
- T6: with the 70% source, PURSE4 beats PURSE.
