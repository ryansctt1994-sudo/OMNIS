# Findings: APO-F01, APO-F04, APO-F08

**CANDIDATE_UNRATIFIED · METAPHYSICALLY OPEN.** These are results about formal models. They are offered for human review and
ratification. They are not theological conclusions, and nothing here is proposed for the corpus.

Result identifiers (F01.1 …) match `run.log` and `RESULTS.json`.

## 1. Assumptions (the formal frame)

Every result depends on these choices. Changing them can change the results; F08 shows how far.

- **S1 · One creature, discrete opportunities.** Time is t = 0, 1, 2, …. At each step one of three things happens:
  **A** an opportunity is offered and accepted (reconciliation), **R** an opportunity is offered and refused, **N** nothing
  is offered (or the creature is already reconciled).
- **S2 · Histories.** A history is an infinite word over {A, R, N}. Reconciliation is permanent once it occurs, so
  after an A only N follows.
- **S3 · Admissibility.** A model fixes which histories are *admissible*, i.e. consistent with everything the model holds
  (divine action, creaturely nature, any further constraint). It is modelled as a set of histories: either all paths of a
  finite transition system, possibly with a fairness constraint, or a probability space.
- **S4 · Universal opportunity (UO).** Three strengths are tested. **UO₁:** at least one offer. **UO∞:** infinitely many
  offers. **UO□:** an offer at every step.
- **S5 · Universal acceptance (UA).** The creature eventually accepts: F A. With many creatures, every creature does.
- **S6 · Local alternatives (LA).** At every admissible stage before reconciliation, both accepting and refusing the next
  opportunity are admissible continuations. This is the formal stand-in for "the creature's freedom is real at every
  stage". It is an assumption, and a contestable one: it is one reading of libertarian freedom among several.
- **S7 · Limit closure.** A history is admissible whenever each of its finite stages is admissibly reachable. In the
  Alpern–Schneider vocabulary, the admissible set is a *safety* property. The paths of any finite transition system satisfy
  this. A fairness constraint ("eventually accepts"), which is a *liveness* property, does not.

**Reading of the handoff's positions.** A3 is read as "all will be reconciled" and A5 as "permanent refusal remains
possible", each in two versions: *actual* (what happens) and *necessary* (what every admissible history does). This
reading is mine and needs confirmation against the handoff's own wording of A1–A5. The results below do not depend on
it, except F04.8 and F04.9.

## 2. APO-F01 · Does universal opportunity entail universal acceptance?

**Answer: no, not without a further premise. Every premise that closes the gap has a cost, and the cost is stated
for each.**

| ID | Kind | Result |
| --- | --- | --- |
| F01.1 | EXACT-MODEL | UO₁, UO∞ and UO□ each fail to entail UA. Countermodel: R^ω, an offer at every step and every offer refused. One countermodel suffices. |
| F01.2 | EXACT-MODEL | UO□ is also consistent with UA (model A^ω), so the question is not closed in the other direction either. |
| F01.3 | EXACT-MODEL | **Bridge 1, irresistibility** (every offer is accepted). UA follows, but LA fails at the first stage. |
| F01.4 | EXACT-MODEL | **Bridge 2, a liveness constraint** (only histories that eventually accept are admissible). UA follows *and* LA holds. The constraint is an extra premise, not derived from opportunity. F04 shows what it costs. |
| F01.5 | PROOF | **Bridge 3, a deadline** (acceptance forced by opportunity T+1). UA follows, and LA fails at the last stage before the deadline. Instances checked: T = 0..12. |
| F01.6 | EXACT-ARITH | A positive acceptance chance at **every** offer does not give UA, even almost surely. With independent chances p_t = 1/(t+2)², P(never accept) = **exactly 1/2**. |
| F01.7 | PROOF | With a constant chance p > 0, P(UA) = 1, but R^ω remains a possible outcome (probability 0): *almost surely* ≠ *surely*. |
| F01.8 | PROOF | For independent chances 0 < p_t < 1: P(UA) = 1 **iff** Σ p_t = ∞. |
| F01.9 | PROOF | Many creatures: if each accepts with probability 1, all countably many do with probability 1. If each accepts independently with probability q < 1, all n do with probability qⁿ → 0. |

**Proofs.**

- *F01.5 (deadline).* Let the stage after T refusals be s_T. At s_T the only admissible continuation is A. So refusing
  is not an admissible option at s_T, and LA fails there. More generally, by backward induction, any model in which
  every admissible history accepts by a bounded time has a last unreconciled stage, and at that stage refusal is not
  admissible. ∎
- *F01.6 (exact 1/2).* ∏_{t=0}^{n-1}(1 − 1/(t+2)²) = ∏_{k=2}^{n+1} (k−1)(k+1)/k² = [1/(n+1)]·[(n+2)/2] = (n+2)/(2(n+1)).
  This telescopes, and the limit is 1/2. The code checks the closed form in exact rationals for
  n ∈ {1, 10, 100, 1000, 10000}. ∎
- *F01.8.* This is the standard criterion: for 0 ≤ p_t < 1, ∏(1 − p_t) = 0 iff Σ p_t = ∞ (take logarithms and use
  −log(1−x) ≥ x, and −log(1−x) ≤ 2x for small x). ∎
- *F01.9.* If each of countably many events has probability 0, so does their union (countable subadditivity). This
  needs no independence. Under independence, P(all n) = qⁿ. ∎

## 3. APO-F04 · Can an infinite sequence of refusals remain admissible?

**Answer: it depends on exactly one structural assumption. Under local alternatives, permanent refusal is admissible
iff the admissible set is limit-closed (with a refusal option at the outset). Models that exclude permanent refusal
while keeping local alternatives must use a non-closed (liveness) constraint. That constraint is an additional
premise, and it is the premise that does the work.**

| ID | Kind | Result |
| --- | --- | --- |
| F04.1 | EXACT-MODEL | In the open model, permanent refusal (R^ω) is admissible. |
| F04.2 | PROOF + BOUNDED | **Closure theorem.** LA + limit closure + a refusal option at the start ⇒ R^ω admissible. Bounded check: all 2,854 qualifying structures with ≤ 3 unreconciled states; no counterexample. |
| F04.3 | EXACT-MODEL | Without closure, LA is consistent with excluding R^ω. In the liveness model, refusing is admissible at every stage, yet R^ω is not admissible. |
| F04.4 | PROOF | In that model, every finite refusal sequence Rⁿ is admissible: Rⁿ·A·N^ω witnesses it. |
| F04.5 | BOUNDED | Among all structures with ≤ 2 unreconciled states whose start has some admissible history: LA + guaranteed reconciliation + a refusal option occurs in 32 structures with a fairness constraint and in 0 without. |
| F04.6 | PROOF | Under a deadline, R^ω is not admissible, but LA fails (F01.5). |
| F04.7 | PROOF | Probabilistic models: R^ω is an admissible outcome, of probability 0 when Σp = ∞ and of positive probability when Σp < ∞ (1/2 in F01.6). |
| F04.8 | EXACT-MODEL | A3 read as *actual* is consistent with A5. S5 model: the actual world is R·A·N^ω; an accessible world is R^ω. |
| F04.9 | PROOF | A3 read as *necessary* is inconsistent with A5, since G R entails ¬F A. |

**Proof of F04.2.** Let H be the admissible set, limit-closed, satisfying LA, with R admissible at the first stage. By
induction on n, the prefix Rⁿ is admissibly reachable for every n. The base case is given. For the step: Rⁿ contains
no A, so by LA, Rⁿ·R is admissibly reachable. Every finite prefix of R^ω is therefore admissibly reachable, and by
limit closure R^ω ∈ H. The set of paths of a finite (indeed finitely branching) transition system is limit-closed by
König's lemma, so the theorem covers every model of that kind. ∎

**What F04.3 means.** "Refusal is possible at every stage" and "permanent refusal is possible" are different claims.
The first can hold while the second fails, but only if admissibility is constrained by a condition about the infinite
future: "the history eventually accepts" excludes R^ω although it excludes no finite stage. Whether such a constraint
is a coherent account of freedom, and what could ground it (divine foreknowledge, providence, a teleology of the
will, or something else), is the metaphysical question. The formal result only locates it.

## 4. APO-F08 · Which conclusions change when the semantics change?

Six claims, compared under the semantics below. "n/a" means the claim is not expressible there.

| Claim | |
| --- | --- |
| C1 | Universal opportunity entails universal acceptance |
| C2 | Local alternatives at every stage are consistent with guaranteed reconciliation |
| C3 | Given local alternatives, permanent refusal is admissible |
| C4 | "All will reconcile" is consistent with "permanent refusal is possible" |
| C5 | Reconciliation with probability 1 excludes every refusal history |
| C6 | Before the outcome, "the creature will be reconciled" has a determinate truth value |

| Semantics | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| Linear time, arbitrary admissible sets | false | true | assumption-dependent (closure) | true | n/a | n/a |
| Branching time, all paths (CTL) | false | **false** | **true** | true | n/a | n/a |
| Branching time with a fairness constraint | false | **true** | **false** | **false** | n/a | n/a |
| Finite traces (bounded horizon) | false | **false** | true | true | n/a | n/a |
| Probabilistic (independent chances) | false | true | true | true | **false** | n/a |
| Alethic modal, A3 as *actual* | false | n/a | n/a | **true** | n/a | n/a |
| Alethic modal, A3 as *necessary* | false | n/a | n/a | **false** | n/a | n/a |
| Future contingents, Peircean | n/a | n/a | n/a | n/a | n/a | true (in the open model the sentence is false) |
| Future contingents, Ockhamist | n/a | n/a | n/a | n/a | n/a | assumption-dependent (only relative to a chosen history) |
| Future contingents, supervaluation | n/a | n/a | n/a | n/a | n/a | false (indeterminate in the open model; determinately true in the fair model) |

| ID | Kind | Result |
| --- | --- | --- |
| F08.1 | BOUNDED + PROOF | On finite traces, LA and guaranteed reconciliation are inconsistent. Checked over every non-empty admissible set H ⊆ {A,R}ⁿ, n = 1..4. *Proof:* under LA, Rᵏ extends by R for every k < n, so Rⁿ ∈ H, and Rⁿ contains no A. ∎ |
| F08.2 | EXACT-MODEL | "The creature will be reconciled", evaluated at the start of the open model, is false (Peircean), indeterminate (supervaluation), or true on some histories and false on another (Ockhamist). |
| F08.3 | EXACT-MODEL | In the fair model, the same sentence is determinately true. |
| F08.4 | DEFINITIONAL | Claims whose status changes: **C2, C3, C4, C6**. Stable wherever expressible: **C1 false**, **C5 false**. |

**Summary of F08.**

- **C1 is robust.** No semantics compared here makes opportunity alone entail acceptance.
- **C5 is robust where expressible.** Probability 1 never excludes refusal histories.
- **C2, C3 and C4 track one choice: whether admissibility may contain a liveness constraint.** C2 and C3 change
  together, in opposite directions: wherever local alternatives are consistent with guaranteed reconciliation,
  permanent refusal is excluded, and vice versa.
- **C6 depends only on the semantics of the future tense.**

## 5. What these results do and do not show

- They show that **universal reconciliation does not follow from universal opportunity** in any semantics tested. An
  argument for it needs an additional premise: irresistibility, a deadline, a liveness constraint on admissible
  histories, or a divergent probability series read as certainty. Each premise has a precise cost (F01.3–F01.7).
- They show that **"freedom at every stage" and "permanent refusal possible" separate only through a non-closed
  constraint** (F04.2–F04.5). This gives a sharp target for any argument in either direction.
- They do **not** show which premise is true, whether LA is the right formalization of freedom, or anything about
  persons, divine action or the eschaton. The question remains **metaphysically open**.
- **Bounded vs general.** F04.2 and F08.1 are proved in general; their bounded checks are corroboration only. F04.5 is
  bounded only: its general counterpart is the contrapositive of F04.2 for limit-closed sets. That contrapositive is
  proved; the claim that *only* fairness-style constraints achieve it is not proved beyond "non-closed".
- **Evaluator trust.** The exact-model results rest on `eval_lasso`. `selftest.py` checks it against a naive evaluator
  (49 formulas, all lassos with |u|, |v| ≤ 3: 76,440 agreements). This is a bounded check of the kernel.
- **Simplifications.** One creature at a time (except F01.9); discrete time; acceptance is final; no
  partial or graded acceptance; no agent other than the creature in the model; independence in the probabilistic models.
  A model with graded acceptance, relapse after acceptance, or correlated chances could change F01.6–F01.9 and F04.7.

## 6. Next steps in the user's order (not done here)

3. Examine the Sijuwade article (DOI 10.1007/s11841-025-01103-8) from the complete published text. 4. Then F03.
5. Manuscript recovery. 6. Review these findings before any corpus change.
