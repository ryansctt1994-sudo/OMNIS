# MATHESIS MAGNA: Sapientia notes

Six short theorems, one proof on paper and one exact count. The theorems in the table are in `Sapientia.lean` and pass Lean 4.15.0 without `sorry`; none uses the axiom of choice. All are elementary. I make no claim that any is new.

| Name in Lean | Statement |
|---|---|
| `symmetry_persists_forever` | If a rule commutes with a symmetry and the state has that symmetry, so does every later state |
| `closed_ear` | An agent that updates only when its estimate says attending is worthwhile, and whose estimate says no, is changed by no evidence |
| `closed_company` | The same for any group: if no member finds attending worthwhile, and views change only when someone does, nothing changes |
| `lead_survives` | If one answer leads by k, no k or fewer further ±1 signals put the other ahead |
| `two_usable_groupings`, `one_group_fails`, `groupings_disagree` | A case with three situations and two actions has two different simplest adequate groupings |
| `zero_stays_zero` | A weight of zero stays zero under multiplication by any evidence |

## No fixed foresight is enough (paper proof)

**Setting.** Two answers, equally likely at first. Each signal is right with probability q, where 1/2 < q < 1, and costs c > 0. A wrong final answer costs 1. An *m-step planner* buys another signal only if some plan using at most m more signals has a lower expected total cost than answering now.

**Claim.** For every m ≥ 1 there is a number e(m) > 0, not depending on c, such that the m-step planner's expected loss is at least e(m) for every c > 0. The best policy's expected loss tends to 0 as c → 0.

**Proof.** Write r = q/(1 − q) > 1. When one answer leads by k, the chance that it is wrong is 1/(1 + r^k).

*The planner.* Suppose the lead is m. By `lead_survives`, after any m or fewer further signals the leading answer is still at least tied, so answering with it is still optimal. Such signals therefore never improve the decision, and they cost something. So the planner stops at lead m, if it has not stopped before. The lead changes by one at a time, so it never exceeds m. Hence whenever it answers, its chance of being wrong is at least 1/(1 + r^m) = e(m).

*The best policy.* It does at least as well as "stop at lead k", for any k. That rule has error 1/(1 + r^k). Its expected number of signals is at most k/(2q − 1), because the lead drifts towards the truth by 2q − 1 a step and ends at no more than k. Take k to be the whole number just above log(1/c)/log r. The error is then at most c and the cost at most c·k/(2q − 1), and both tend to 0. ∎

**Numbers** for q = 0.7 and a one-step planner (exact formula, `tools/mathesis_groupings.py`):

| Cost per signal | Best lead | Best loss | One-step planner's loss | Ratio |
|---:|---:|---:|---:|---:|
| 0.01 | 4 | 0.1261 | 0.3100 | 2.5 |
| 0.001 | 7 | 0.0201 | 0.3010 | 15 |
| 0.0001 | 10 | 0.0027 | 0.3001 | 111 |
| 0.00001 | 12 | 0.0003 | 0.3000 | 887 |

**Related work.** That small amounts of information can be worthless when larger amounts are not is known from Radner and Stiglitz. Frazier and Powell (2010) treat paradoxes of this kind in learning. I found these by search and did not read them in full, so this claim may well be in the literature.

## How often is the simplest grouping for action not unique?

A *problem* gives each situation a non-empty set of best actions. A grouping is *adequate* if each group has an action that is best throughout. We counted all problems exactly.

| Situations | Actions | Problems | Simplest adequate grouping not unique |
|---:|---:|---:|---:|
| 2 | 2 | 9 | 0% |
| 3 | 2 | 27 | 22.2% |
| 3 | 3 | 343 | 28.0% |
| 4 | 2 | 81 | 44.4% |
| 4 | 3 | 2,401 | 53.0% |
| 5 | 3 | 16,807 | 70.7% |

Every problem is weighted equally, including those with many ties. If each situation had exactly one best action, the simplest grouping would always be unique: group by that action. **All the ambiguity comes from situations in which more than one action is best.**

**Conjecture.** With the number of actions fixed at two or more, the share of non-unique problems tends to 1 as situations are added.

*Why I expect it.* For two actions it can be proved at once. A problem is non-unique exactly when some situation needs *a*, some needs *b*, and some allows both. As situations are added, the chance that one of the three is missing tends to 0. For n situations the share is 1 − 3(2/3)^n + 3(1/3)^n, which gives 22.2% and 44.4% for n = 3 and 4, as counted. With more actions the same idea should work, but I have not written it out.

## What these do not show

They are about rules, signals and groupings. *Liber Mathesis* says what step has to be added before any of them bears on a life.
