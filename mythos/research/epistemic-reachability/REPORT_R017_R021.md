# Reachability experiments R017 to R021

28 December 2026 · simulations of simple agents, not studies of people. Predictions were committed before each evaluation (`PREREG*.md`), on seeds not used in development. 32 predictions: 30 supported, 2 failed. That high rate partly reflects how many followed from theory; the failures and the surprises are where the information is.

## R017 APERTURA: how often should a closed mind check?

Eighty random worlds, two loss units (lower is better).

| Rule | Loss |
|---|---|
| Never check | .4999 |
| One fixed rate for all worlds, tuned | .4595 |
| **Rate from Theorem 2, no tuning** | **.4471** |
| Best rate found by search in each world | .4473 |
| Always check | .5170 |

In 30 of the 80 worlds the theory says *do not listen at all*, and there silence won by .019. Always checking was worse than never checking.

## R018 CONCORDIA: groups of ten

One listener who reports honestly did what ten did (.3715 against .3741), and sharing the duty by turns did as well (.3704) with the burden on any one member falling from .020 to .014.

**Not predicted:** in a setting with many bad spells, *three independent listeners did worse than no listener* (.5125 against .4998), and worse than one (.4911). With a fixed threshold for reopening, more reports reach it sooner by accident. More ears need more patience. Three copies of one listener were worse still (.5812).

## R019 DISCERNMENT: checking is not obeying

Checking without acting beat acting on what one checks (.3726 against .3813), and beat always acting (.4683). Doubling the evidence after each betrayal held off a deceiver (.5051 against .5496) and also shut out a source that had truly recovered (.4544 against .3726). Forgetting old betrayals with time helped little (.4318) and was dropped.

## R020 NOESIS: six sources at once

The **ledger** (evidence needed grows with *net harm done*, not with the number of falls) had the lowest loss of eight rules: .2493, against .2566 for plain testing, .2641 for ε-greedy, .2774 for Thompson sampling with discounting and .4031 for a vote of all six. It matched plain testing with a recovering source and matched the strict rule against the deceiver.

The margins over plain testing and obeying are small (.007 and .006). Its constants were set by hand, and only one kind of deceiver was in the world.

## R021 Trust by degrees

All-or-nothing trust against a purse (Theorem 8). Mean total payoff over 4,000 rounds; higher is better. No tuning.

| Source | Always trust | Test | Ledger | Purse | Purse, quarter stakes |
|---|---|---|---|---|---|
| Right 90% | 3201 | 3199 | 3199 | 2904 | 3075 |
| Right 70% | 1605 | 1453 | 1453 | **746** | 1246 |
| Right 50% | −7 | −3 | −1 | 0 | 0 |
| Recovers | 790 | 1981 | 1984 | 1775 | 1850 |
| Turns bad | −839 | 1166 | 1166 | 1068 | 1128 |
| Switches | 5 | 1529 | 1528 | 1147 | 1042 |
| Its own worst betrayer | −4000 | **−2287** | −40 | **−0.9** | −0.8 |

- T1 (never loses more than 2): held; the lowest point in any run was −1.05.
- T2 (beats the ledger against worst betrayers): supported.
- **T3 and T4 failed.** I predicted that the purse would also win with a source that recovers and one that turns. It lost by 209 and 98. I had reasoned about how fast trust returns and forgotten how it behaves afterwards. A good source here still errs one time in ten, and each error halves the purse.
- T5 and T6 (timid with an honest but imperfect friend, less so with smaller steps): supported. With the 70% source the purse gave up **half** of what plain testing earned.

**What it shows.** Protection from deceivers can be made almost perfect, and it is not free. The deceiver does not pay. *The honest and fallible do*, because a purse cannot tell a mistake from a betrayal and answers both the same way.

## Limits

One kind of task, two-valued answers, hand-set detectors, invented sources. In R021 learning was free and betrayers followed fixed thresholds (the theorem covers all of them; the table does not). Nothing here measures human trust.
