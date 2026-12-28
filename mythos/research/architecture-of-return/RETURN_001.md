# The Architecture of Return — 001

**Date:** 2026-12-10 · **Consolidation 004, track C** · **Status:** unratified (W0)
**Computation:** `tools/return_lab.py` → `kb/sources/return_lab.json` (rebuilt and checked by the test suite).
**Builds on:** the APO package (`research/apo-research/`, reproduced byte-identical in CONS-003) and CONS-003 §3.1–3.2.

The mandate asked for the Architecture of Return, with the mathematics kept apart from the theology.
This document is laid out in four lanes so they cannot leak into each other.

---

## 1. Tradition: what was hoped

- **Apokatastasis**, "the restoration of all things": the word is in Acts 3:21. Origen gave it its
  speculative form (the end like the beginning). Gregory of Nyssa held a version of it. The
  anathemas associated with the council of 553 condemned Origenist restoration, and whether the
  council itself adopted them is debated. (KB node `apokatastasis`, tradition lane, V1.)
- **The house canon** ends its nine movements with the **Open Table**: "voluntary homecoming rather
  than conquest" (Master Codex 6 Dec, §3). The four symbols (R1, Prologue) include:
  - **Infinite Table:** "The possibility of belonging survives disagreement … not a guarantee of
    access or an obligation to reconcile."
  - **Empty Throne:** no model, leader or mechanism becomes sovereign by naming itself so.
  - **Empty Loom:** "The right to stop, refuse, withdraw or abandon the framework."
  - **Right of Departure** (with Empty Throne and Exogenous Anchor): anyone may refuse or leave.

## 2. Evidence: what the models show

These are facts about stated models. They are computed, not cited, and are regenerated on every
test run.

### 2.1 Branching time: seven models, three properties

Properties: **Infinite Table** = AG EF home (from every reachable state, home remains reachable).
**Arrival** = AF home (every path, or every fair path, reaches home). **Final rest** = AF AG home
(every path eventually stays home for good).

| Model | Refusal open everywhere | Departure after return | Infinite Table | Arrival | Final rest |
|---|---|---|---|---|---|
| open (APO) | yes | no | ✔ | ✘ | ✘ |
| irresistible (APO bridge 1) | no | no | ✔ | ✔ | ✔ |
| deadline (APO bridge 3) | no | no | ✔ | ✔ | ✔ |
| fair: strong fairness on accepting (APO bridge 2) | yes | no | ✔ | ✔ | ✔ |
| **relapse** (new) | yes | yes | ✔ | ✘ | ✘ |
| **relapse + fair return** (new) | yes | yes | ✔ | ✔ | ✘ |
| **relapse + fair return and fair departure** (new) | yes | yes | ✔ | ✔ | ✘ |

The first four rows reproduce APO F01.1, F01.3–F01.5 and F04.3 with an independent checker. Only
fairness keeps refusal open at every stage *and* gives arrival.

The last three rows are new. **The APO package assumes acceptance is final** (its S2: "after an A
only N follows"). The house's own Empty Loom denies that, because withdrawal is a right *after*
return too. Once departure is allowed:

- fairness still brings the creature home (arrival ✔), and brings it home infinitely often;
- **no fairness on these edges gives final rest.** More strongly: if departure is open at every home
  state, no state satisfies AG home, so AF AG home fails on every model of that kind. *In branching
  time, an always-open door and a guaranteed final rest cannot both hold.*

### 2.2 Probability: rest without closing the door

Let a creature at the table leave at its s-th step there with chance q_s, independently.

| Departure schedule | Chance a stay survives n steps (exact) | Limit |
|---|---|---|
| q_s = 1/(s+2)² (fading, summable) | (n+2)/(2(n+1)), checked n = 1…200 | **1/2** |
| q_s = 1/(s+2) (fading, not summable) | 1/(n+1), checked n = 1…200 | 0 |
| q_s = 1/10 (constant) | (9/10)ⁿ | 0 |
| q_s = 0 (confirmed) | 1 | 1 |

The criterion is APO's F01.8 turned around: **a stay is permanent with positive probability iff
Σ q_s < ∞.** If, in addition, the creature returns with probability one each time it leaves, the
stays are independent tries, and

- with c = ∏(1 − q_s) > 0, **final rest has probability 1**. The number of departures before
  final rest is geometric with mean (1 − c)/c, which is **1** for the 1/(s+2)² schedule;
- with c = 0 (any non-summable schedule, a constant one included), **final rest has probability 0**,
  although the creature is home infinitely often.

Throughout, q_s > 0: the door is never closed. Probability can join "the door is always open" to
"rest is almost sure", which branching time cannot. It still cannot make rest *sure*: the history
that leaves every time remains possible, with probability 0 (APO F01.7 again).

The same telescoping product that gives APO's chance of **never accepting** (exactly 1/2 for
p_t = 1/(t+2)²) gives here the chance that **one stay is final** (exactly 1/2 for q_s = 1/(s+2)²).
Refusal and rest are dual problems with one criterion.

### 2.3 A side check
The 6 Dec Codex says its Empty Throne reference policy P = A ∧ S ∧ F ∧ ¬R ∧ ¬V ∧ E permits action
in exactly one of 64 combinations, and that removing any conjunct admits one more. Computed: 1
of 64, and 2 after dropping each of the six conjuncts. **Confirmed.** As the Codex says, this is the
behaviour of a toy policy, not evidence about protected-effect enforcement.

## 3. Interpretation: what the house symbols commit to

The mapping is an interpretation (the KB edge lane is `interpretation`); the computations are not.

| House symbol | Formal reading | Consequence |
|---|---|---|
| Infinite Table | AG EF home | Holds in every model above. It is the one property every reading keeps. |
| Right of Departure (before return) | refusal open at every stage (APO's LA) | Rules out irresistibility and deadlines as ways to guarantee arrival |
| Empty Throne | nothing may make itself the sovereign that forces acceptance | Rules out irresistibility again, from the authority side |
| Empty Loom (after return) | departure open at every home state | Rules out *guaranteed* final rest in any branching model (§2.1) |

**The trilemma of return.** Take the house's commitments together: an always-open table, refusal
open before return, withdrawal open after it. They cannot be held together with *"all will
certainly arrive and remain"*. The house must choose what kind of hope it holds:

1. **Hope as fairness.** Add a fairness premise (a liveness constraint) as an explicit article,
   not as something derived. It guarantees arrival, even infinitely repeated arrival, but **not
   rest**, so long as leaving stays open.
2. **Hope as probability one.** Read return and rest as almost sure, under stated chances
   (returns sum to infinity; departures fade summably). That is consistent with every house
   symbol, and it is not certainty.
3. **Hope left open.** Assert only AG EF home. This is R1's "a table that remains open": the
   offer stands forever, and nothing is promised about who sits or stays.

R1 already chose (3) in words. These models show that (3) is the strongest position that needs
no extra premise. (1) and (2) each need one premise, and each premise has a stated cost.

## 4. Speculation: what the extra premises might mean

This lane is speculation; nothing here is claimed as established.

- **Fairness as grace.** Strong fairness says that an offer made infinitely often is taken
  infinitely often. Read theologically, it is the formal shape of a love that cannot *finally*
  be refused, though it can be refused at any given moment. It is a premise about the whole
  history, not a constraint at any single step. That may be why it is the one bridge that keeps
  freedom at every finite stage.
- **Fading departure as confirmation.** A summable departure schedule (the pull to leave weakening
  the longer one stays) resembles the patristic and scholastic idea of the blessed being
  *confirmed* in the good. Pushed to q = 0, it is Augustine's *non posse peccare*. Gregory of
  Nyssa's *epektasis*, endless progress into God, suggests a different model again: not a fixed
  table but an unbounded path that is always moving inward. That model has not been built here.
- **Relapse as realism.** Most return narratives end at the homecoming. The relapse model says
  the house's own ethic requires telling what happens after it.

## 5. Open

- Model **epektasis**: an infinite-state system in which "home" is a direction rather than a state.
  The finite checker here cannot express it.
- **Correlated chances** (APO's own listed simplification). Independent tries drive §2.2; a
  creature whose departures make return less likely needs a Markov model with memory.
- **Many creatures and the communal table.** If each creature reaches final rest with probability 1
  (§2.2, c > 0), then so does every member of any countable company (APO F01.9: a countable union
  of null events is null). But a table that must be full *at one moment* is different. If each
  creature's present stay is final with chance c < 1, all n of them are final together with
  chance cⁿ, which falls to 0 as the company grows. Whether the hope is "each will rest" or
  "all are seated at once" changes the answer, and is not yet modelled.
- Confirm the reading of A3/A5 in the APO handoff (FINDINGS §1). F04.8 and F04.9 depend on it.
