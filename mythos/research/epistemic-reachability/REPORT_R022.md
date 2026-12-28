# R022: the purse that remembers good service

R021 ended in a failure worth having. Trust by degrees protected perfectly against every deceiver, and treated an honest friend who is often mistaken very badly: with a friend right 70% of the time it earned 746 where a cruder rule earned 1,453. Two of my predictions had missed this.

**Why.** The purse was capped at 2 units. A few slips in a row emptied it, however long the good service before them. The rule remembered the last few rounds and called that caution.

**The mathematics** (Theorem 9) says how much this must cost any rule. If one will accept a fall of at most K from a friend who turns, then being fair to one who merely errs costs at least about ((1−q)/q)^K per round. It is exponential in K, so a *little* more willingness to be hurt buys a great deal of fairness. It costs nothing against a stranger, since only credit that the source has earned is at risk.

**The test.** Predictions were fixed in `PREREG_R022.md`. All five were supported.

| World | Full trust | TEST | LEDGER | Purse (cap 2) | CREDIT-8 |
|---|---:|---:|---:|---:|---:|
| Friend right 70% | 1,599 | 1,446 | 1,446 | 739 | **1,584** |
| Friend right 90% | 3,206 | 3,203 | 3,203 | 2,910 | 3,204 |
| Good, then turns bad | −817 | 1,179 | 1,179 | 1,080 | **1,184** |
| Bad, then recovers | 808 | 1,991 | **1,993** | 1,782 | 1,964 |
| Changes every ~200 rounds | −47 | **1,503** | 1,502 | 1,121 | 1,197 |
| Worst deceiver tried | −4,000 | −2,287 | −40 | −0.9 | −0.9 |

Averages over 400 runs of 4,000 rounds. The lowest running total of any credit rule, in any run, was −1.05.

**Limits.** The last two ordinary worlds are not won. Where people truly change often, a rule that starts again from pennies is slow each time, and simple all-or-nothing trust does better, at the price of being ruined by a deceiver. The friend here errs at random and independently; real friends have bad months. A right answer was assumed to be worth exactly what a wrong one costs.

**Tally for R017 to R022:** 37 predictions fixed in advance, 35 supported, 2 failed. The two failures led to the theorem.
