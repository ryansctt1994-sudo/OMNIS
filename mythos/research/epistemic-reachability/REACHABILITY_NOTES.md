# Epistemic reachability: when does a mind keep access to what could correct it?

28 December 2026 · CANDIDATE research. Theorems are proved here; those marked **Lean** are also machine-checked in `research/mathesis-magna/Reachability.lean` or `Tradeoff.lean` (core Lean 4, no libraries). Formulas are checked by `tools/reachability_theory.py` and `tools/reachability_tradeoff.py`. Experiments are in `REPORT_R017_R021.md`.

**The question.** Someone stops listening to a source. If the source becomes good, will they find out? Should they want to?

## 0. What was known

Little of the setting is new, and the credits matter.

- People and learners avoid what once hurt them and so never discover that it improved: the *hot stove effect* (Denrell and March, 2001), called *incomplete learning* in the bandit literature.
- A source that switches between good and bad unseen is a two-state (Gilbert–Elliott) channel. Liu and Zhao give the optimal index policy for choosing among many of them. Theorem 2's threshold is probably a special case of such results; I derived it separately and have not checked their paper line by line.
- That *less* communication can protect a community from settling too early is Zollman's (2007) result. Rosenstock, Bruner and O'Connor showed that it holds only in part of the parameter space. That a few people trying unproven options benefits everyone who follows is Sgroi's (2002) "guinea pigs".
- That protection against one comparison must be paid for against another is a known theme in online learning: Even-Dar, Kearns, Mansour and Wortman (2008) show that for a class of standard algorithms the product of regret to the best and regret to the average is of order n. Theorem 6 is a simple relative. Theorem 7 belongs to the family of bounds by betting a growing stake; Kapralov and Panigrahy's "Prediction strategies without loss" is, as I remember it, the nearest result, and I have not opened it.

I read abstracts, summaries and search extracts of these, not the full papers. What I have not found elsewhere is the exact constant in Theorem 6, the exact ladder in Theorem 7, and the two put side by side as a statement about forgiveness. Not finding is weak evidence of novelty.

## 1. Permanent closure

**Theorem 1 (closed drift; Lean `closed_path`, `cycle_bound`).** A finite-state mind hears nothing while its state is closed, and its state then moves only by its own drift. It reopens *if and only if* that drift leads from where it is to an open state. If it has N states it reopens within N steps or never.

So doubt that comes "of itself" is a property of the closed mind's own wiring. What the world does meanwhile makes no difference at all.

**Theorem 1′ (fading attention).** Let a closed mind check in round t with chance ε_t < 1, independently.

- It stays closed for ever with positive probability *if and only if* Σε_t is finite. (The chance is ∏(1−ε_t), which is positive exactly when the sum converges.)
- If ε_t = c/t, it checks again with certainty, but the average wait is finite *only if* c > 1.

Example: with ε_t = 1/(t+1)², half of all minds never check again. With 1/(t+1), all of them do, and the average wait is infinite. **Certain return and timely return are different properties**, and a mind whose curiosity fades can have the first without the second.

**Theorem 1″ (groups; Lean `no_path_no_recovery`).** A closed group that attends to no one, and has no attending member, never changes. A group recovers only along a path of listening that starts at someone who still attends.

*Copies are not listeners.* If N listeners copy one another with probability ρ and otherwise check independently with chance ε, all miss with probability ρ(1−ε) + (1−ρ)(1−ε)^N. However large N is, this never falls below ρ(1−ε). With ε = 0.1 and ρ = 0.1, a hundred listeners still miss 9% of the time; a hundred independent ones miss about 0.003%.

## 2. When silence is wise

A source turns good at rate λ and bad at rate μ. A good source is worth g per unit of time while used. A check costs c, and h more if the source is bad. ν is the rate at which use ends (μ plus the rate of false alarms). π_G = λ/(λ+μ), π_B = 1−π_G. A closed mind checks at rate ε.

> V(ε) = ε·[gπ_G − cπ_Gν − (c+h)π_B(ε+ν)] / (ε+ν)

**Theorem 2.**

1. *Threshold.* Some rate of checking beats silence if and only if **π_G·g/ν > c + hπ_B**: the chance that it is good, times what it is worth while it lasts, exceeds the cost of asking. Without false alarms, if this fails, *no policy of any timing* beats silence. (After "it is bad", belief that it is good climbs back toward π_G and never passes it, so each single check has nonpositive expected gain. Sums of nonpositive gains are nonpositive: Lean `silence`.)
2. *Too open.* Above ε_max = (gπ_G − cπ_Gν)/((c+h)π_B) − ν, listening is **worse than never listening**.
3. *Best rate.* ε* = ν(√(1+ε_max/ν) − 1).

Eight simulations agree with the formula (all within 2.3 standard errors). In 3,000 random cases the best rate was never beaten on a grid.

So there is an amount of openness that is right, and two ways of missing it. This is the exact sense in which "more open" is not "better".

## 3. How long does recovery take?

**Theorem 3 (noisy checks, bounded memory).** The mind reopens when its count of good minus bad reports, never allowed below zero, reaches m. Checks come with chance ε and are truthful with chance q. With r = (1−q)/q, the mean time to reopen after a real recovery is, for q ≠ ½,

> (1/ε)·[ m/(2q−1) − r(1−r^m)/((1−r)(2q−1)) ],  and for q = ½ it is m(m+1)/ε.

Linear in m when reports are better than chance, quadratic at chance, and **exponential when they are worse than chance**. Asking a corrupted messenger more carefully does not merely fail to help. It delays recovery out of reach: at ε = 0.1, moving m from 3 to 24 takes the mean from 58 to 581 rounds when q = 0.7, and from 206 to about 2.5 million when q = 0.4.

**Theorem 4 (unbounded memory).** If the count has no floor, a source that was bad for time B must be good for a time proportional to B before it is believed. If moreover q < ½, the count reaches m at all only with probability (q/(1−q))^m. A perfect memory of old wrongs is a slow clock. A floor under distrust is what makes recovery time independent of how long the bad years lasted.

## 4. The price of forgiveness

A deceiver can use a mind's readiness to return.

**Theorem 5 (the ledger).** Suppose reopening requires 3·2^⌊D/4⌋ right answers net, where D is the net harm the source has done so far, and closing follows R019's detector. Then against *any* source, for all n, D ≤ 4·log₂(n/3 + 1) + 4.

*Proof.* The detector closes when 2w−r reaches 8 or 9, counting wrong w and right r since the count was last zero. In that stretch w−r ≤ w and w−r ≤ 9−w, so w−r ≤ 4; earlier stretches have r ≥ 2w and lower D. So one open period raises D by at most 4. For each j ≥ 0 with max D > 4(j+1), look at the period in which D first exceeds 4(j+1). It began with D ≥ 4j+1, hence needed at least 3·2^j checks to begin. No period can do this for two values of j, since that needs a rise of 5. If k values occur, n ≥ 3(2^k−1), and max D ≤ 4(k+1). ∎

An exact search over all sources gives 27 at n = 300 and 39 at n = 3,000 (bound 43.9).

**Theorem 6 (no free forgiveness; Lean `no_free_forgiveness`).** Let trust be all or nothing. Suppose that from *any* past, at most M right answers in a row win the mind back. Then a deceiver who is right when not relied on and wrong when relied on harms it at least ⌊n/(M+1)⌋ times in n rounds. No deterministic rule does better, and "act only after M right answers in a row" achieves it exactly.

*Proof.* While the mind is closed the deceiver is right every time, so within M rounds it opens, and the next answer is a betrayal. For the upper bound: under that rule each harm uses up M+1 rounds. ∎ (Also confirmed by exact minimisation over all rules for n ≤ 40, M ≤ 8, and by brute force over full histories for n ≤ 10.)

So **harm × (waiting time + 1) ≥ about n**. A mind that can always be won back quickly can be harmed without limit, and a mind whose harm is limited must sometimes be very slow to return. The ledger of Theorem 5 pays in full: its harm is logarithmic and its longest wait is of order n.

**Theorem 7 (trust by degrees).** Let the stake be any number from 0 to 1. Suppose that from any past, at most M right answers in a row bring the stake to 1. Then the worst-case loss per round is, exactly,

> **1/(2^(M+1) − 1)** instead of 1/(M+1),

and the best stakes after r right answers in a row are (2^(r+1) − 1)/(2^(M+1) − 1): each new stake is about twice the last.

*Proof.* Let c = 1/(2^(M+1)−1). A deceiver who waits r rounds and then betrays gains p_r − (p_0+…+p_{r−1}) in r+1 rounds. If this were below c(r+1) for every r, then by induction p_r < (2^(r+1)−1)c for all r, and so p_M < 1, a contradiction. So some betrayal always earns c per round. With the stated stakes *every* betrayal earns exactly c per round, and an unfinished courtship earns the deceiver less. ∎

**Theorem 8 (the purse).** Give a source a purse of 1. Stake half the purse, at most 1. Its right answers fill the purse and its wrong ones empty it; bank whatever exceeds 2; and in round t top the purse up to 1/(t(t+1)) if it is lower. Then, against any source whatever:

- the total loss never exceeds **2**, for all time (nothing is lost beyond the first 1 and the top-ups, which sum to less than 1);
- from any past, full trust returns after at most about **log₁.₅(2n(n+1))** right answers in a row: 43 at n = 4,000.

Compare all-or-nothing trust at n = 4,000: 43 rounds to return would allow 90 betrayals, and at most two betrayals would require waits of a thousand rounds or more. Changing the *form* of trust does what no choice of threshold can.

The assumptions carry real weight. Stakes must be divisible. Small stakes must be answered by the same source that answers large ones; a deceiver who behaves well at small stakes is allowed for, and is what the theorem beats. A right answer must be worth as much as a wrong one costs; if a right one gains g and a wrong one costs h, the purse grows by 1+g/2h each time and return is slower. And some stakes cannot be halved. One cannot marry someone by a sixteenth.

**Theorem 9 (what it costs to be fair to a friend).** Let a friend be right with chance q > ½, independently each time, and write r = (1−q)/q. Call a rule *K-safe* if, whatever the source does, the running total never falls more than K below its best point so far. Then for every K-safe rule the long-run shortfall per round, compared with full trust, is at least

> (2q−1)·A/(1+A), where A = r^K·(1−r)/ln(1/r).

And the rule "stake half the credit, at most 1; keep up to K of credit" has a shortfall of order r^K when q > 0.631; for smaller q the share staked at low credit must be less than half.

*So each further unit of loss one is willing to bear from a friend who turns divides by about q/(1−q) the injustice done to a friend who merely errs.*

*Proof of the bound.* Let W be K minus the present fall. K-safety forces the stake s ≤ min(1, W), since the next answer may be wrong; and W moves to min(K, W+s) or W−s. Watch φ(W) = r^W, which lies between 0 and 1. Put g(s) = 1 − q r^s − (1−q) r^(−s). This is concave with g(0) = g(1) = 0, and its slope at 1 is −(2q−1) ln(1/r), so 0 ≤ g(s) ≤ (2q−1) ln(1/r)·(1−s). In one round φ changes on average by −r^W g(s), plus what is gained when W is cut off at K. If O is the amount cut off, that gain is q·r^K(1 − r^O) on average, and at least q·r^K(1−r)·O because 1−r^O is concave in O. Both φ and W stay bounded, so over a long run their average changes vanish. From W: (2q−1)·E[s] = q·E[O]. From φ: E[r^W g(s)] is the average gain, so (2q−1) ln(1/r)·E[1−s] ≥ r^K(1−r)(2q−1)·E[s]. With ρ = (2q−1)E[1−s] this says ρ ≥ A·((2q−1) − ρ). ∎

*For the rule (outline).* At low credit, half-staking makes the logarithm of the credit grow on average exactly when q ln 1.5 > (1−q) ln 2, that is q > 0.631, so each visit below 2 is short on average. From the top, the chance of falling below 2 before returning to the top is of order r^K, by the same φ. The time below 2, which is all the shortfall there is, is therefore of order r^K.

*Exact values.* Dynamic programming on a grid of sixteenths, with credit never below one sixteenth, gives the least possible shortfall per round. (The small floor is a gift the theorem does not allow, so the comparison is approximate.)

| friend right | K | least shortfall | r^K | this rule | proved floor |
|---|---|---|---|---|---|
| 70% | 2 | 0.148 | 0.184 | 0.191 | 0.044 |
| 70% | 4 | 0.0376 | 0.0337 | 0.0565 | 0.0089 |
| 70% | 8 | 0.00138 | 0.00114 | 0.00214 | 0.00031 |
| 90% | 2 | 0.0312 | 0.0123 | 0.0741 | 0.0040 |
| 90% | 4 | 0.000401 | 0.000152 | 0.00102 | 0.00005 |

**Corollary (Lean `never_more_than_the_credit`).** Under any stakes that never exceed the credit left, from any moment on a source can cost at most the credit it then has. The total loss of the purse of Theorem 8, at most 2, does not depend on K: the extra credit is money that the source itself brought in.

This answers the second open question of the first draft of these notes, and overturns my guess there of "a √n law". Such laws concern a competition with the best of several experts. Here one of the two alternatives is certain (do nothing), and that makes a loss that is bounded for ever and a shortfall as small as one likes compatible. The method, an exponential function that is nearly constant under a fair game, is the standard treatment of the gambler's ruin.

## 5. What remains open

- **Conjecture (costly checks).** The theorems of section 4 take learning as free. With a cost c per check, I expect silence to be forced again when the threshold in Theorem 2 fails, for *every* form of trust, and the purse to need a rate of checking near ε*.
- **An unknown friend.** The best share to stake at low credit depends on q. Is there one rule within a constant factor of best for every q > ½?
- **Slow forgiveness.** Credit does not shorten the wait for a source long bad (R022, U5), and a source that changes every few hundred rounds is still served better by all-or-nothing trust. What is the exact trade between shortfall under change and safety against deceit?
- **Groups with purses.** If members share one purse for a source, copies cannot inflate it. If each has their own, they can. Untested.
