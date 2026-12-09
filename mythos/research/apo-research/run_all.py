"""APO-F01, APO-F04, APO-F08: run every check, assert every reported result, write RESULTS.json.

Run:  python3 -I run_all.py            (standard library only; deterministic; a few seconds)

Every result carries a KIND:
  EXACT-MODEL    an exact (infinite) model or countermodel, evaluated exactly. Settles a satisfiability/validity claim.
  PROOF          a general result whose proof is given in FINDINGS.md; the code checks instances of it.
  BOUNDED        exhaustive verification over a stated finite family only. Not a general result by itself.
  EXACT-ARITH    exact rational arithmetic (fractions), plus a closed form proved in FINDINGS.md.
  DEFINITIONAL   true by the definition adopted; reported so the assumption doing the work is visible.
"""
import json, os, sys, platform
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # python3 -I does not add the script directory
from fractions import Fraction
from itertools import product
from apo.core import (atom, Not, And, Or, Ev, Al, X, U, OFFER, eval_lasso, find_lasso, Kripke, base_structure,
                      irresistible, deadline, all_structures, prob_never_accept_partial)

RESULTS = []


def result(rid, question, claim, kind, value, detail, scope=""):
    RESULTS.append({"id": rid, "question": question, "claim": claim, "kind": kind, "value": value, "detail": detail, "scope": scope})
    print(f"[{rid}] {kind:<12} {claim}\n      → {value}   {detail}" + (f"\n      scope: {scope}" if scope else ""))


A, R, N = atom("A"), atom("R"), atom("N")
UO_always = Al(OFFER)                 # an opportunity at every step
UO_inf = Al(Ev(OFFER))                # infinitely many opportunities
UO_once = Ev(OFFER)                   # at least one opportunity
UA = Ev(A)                            # the creature eventually accepts

OPEN = base_structure("open (all histories, no further constraint)", fair=False)
FAIR = base_structure("eventual-acceptance constraint (Büchi: reconciled infinitely often)", fair=True)
IRR = irresistible()


def kripke_row(K: Kripke):
    la, bad = K.local_alternatives()
    return {"structure": K.name, "local_alternatives": la, "violations": bad,
            "guaranteed_reconciliation": K.guaranteed_reconciliation(),
            "permanent_refusal_admissible": K.permanent_refusal_admissible(),
            "some_history_reconciles": K.some_history_reconciles()}


# ======================================================================= APO-F01
print("\n=== APO-F01 · Does universal opportunity entail universal acceptance? ===")
Q1 = "F01"
for name, uo in [("at least one opportunity", UO_once), ("infinitely many opportunities", UO_inf), ("an opportunity at every step", UO_always)]:
    cm = find_lasso(And(uo, Not(UA)))
    assert cm == ((), ("R",)), cm
    result(f"F01.1-{name.split()[0]}", Q1, f"'{name}' does not entail eventual acceptance (no bridging assumption)", "EXACT-MODEL",
           "entailment FAILS", f"countermodel u·v^ω = {''.join(cm[0]) or 'ε'}·({''.join(cm[1])})^ω, i.e. refusal at every opportunity")

# the minimal-semantics consistency of acceptance too (the question is open, not closed the other way)
m = find_lasso(And(UO_always, UA))
assert m is not None
result("F01.2", Q1, "universal opportunity is also consistent with acceptance", "EXACT-MODEL", "consistent",
       f"model {''.join(m[0]) or 'ε'}·({''.join(m[1])})^ω")

# bridging assumptions: what would make the entailment hold, and at what cost
rows = {k.name: kripke_row(k) for k in [OPEN, FAIR, IRR]}
assert rows[OPEN.name]["local_alternatives"] and not rows[OPEN.name]["guaranteed_reconciliation"]
assert rows[FAIR.name]["local_alternatives"] and rows[FAIR.name]["guaranteed_reconciliation"]
assert (not rows[IRR.name]["local_alternatives"]) and rows[IRR.name]["guaranteed_reconciliation"]
result("F01.3", Q1, "Bridge 1, irresistibility (every offer accepted): entailment holds, local alternatives fail", "EXACT-MODEL",
       "holds; LA violated", f"LA violations at {rows[IRR.name]['violations']}")
result("F01.4", Q1, "Bridge 2, an eventual-acceptance (liveness) constraint on admissible histories: entailment holds AND local alternatives hold",
       "EXACT-MODEL", "holds; LA holds", "the constraint is assumed, not derived from opportunity; see F04 and F08 for what it costs")
for T in range(0, 13):
    K = deadline(T); la, bad = K.local_alternatives()
    assert K.guaranteed_reconciliation() and not la and bad == [f"r{T}" if T else "start"], (T, bad)
result("F01.5", Q1, "Bridge 3, a deadline (acceptance forced by opportunity T+1): entailment holds, local alternatives fail at the last refusal state",
       "PROOF", "holds; LA violated", "proof: at the last state before the deadline refusing is not admissible (FINDINGS §F01)",
       scope="instances checked: T = 0..12")

# probability: independent acceptance chances
def p_const(q): return lambda t: q
def p_square(t): return Fraction(1, (t + 2) ** 2)
for n in (1, 10, 100, 1000, 10000):
    assert prob_never_accept_partial(p_square, n) == Fraction(n + 2, 2 * (n + 1)), n   # ∏_{k=2}^{n+1} (1−1/k²) = (n+2)/(2(n+1))
result("F01.6", Q1, "Universal opportunity with a positive acceptance chance at EVERY opportunity, p_t = 1/(t+2)², leaves permanent refusal with probability exactly 1/2",
       "EXACT-ARITH", "P(never accept) = 1/2", "partial products equal (n+2)/(2(n+1)) exactly; limit 1/2 (telescoping proof in FINDINGS)",
       scope="exact identity checked for n ∈ {1,10,100,1000,10000}; the limit is proved")
q = Fraction(1, 10)
vals = {n: float(prob_never_accept_partial(p_const(q), n)) for n in (10, 100, 1000)}
assert prob_never_accept_partial(p_const(q), 100) == Fraction(9, 10) ** 100
result("F01.7", Q1, "With a constant chance p > 0, eventual acceptance has probability 1, yet the all-refusal history remains a possible outcome (probability 0)",
       "PROOF", "probability one ≠ certainty", f"P(refuse first n) = (1−p)^n: {vals} for p = 1/10; R^ω is still in the outcome space")
result("F01.8", Q1, "General criterion (independent chances 0 < p_t < 1): P(eventual acceptance) = 1 iff Σ p_t = ∞", "PROOF",
       "criterion", "standard infinite-product result; F01.6 is a summable case, F01.7 a divergent one")
many = {n: str(Fraction(9, 10) ** n) for n in (1, 2, 10)}
result("F01.9", Q1, "Many creatures: if each reconciles with probability 1, all (countably many) do with probability 1; if each has probability q < 1 independently, all n do with probability qⁿ → 0",
       "PROOF", "universal acceptance is fragile under independence", f"q = 9/10: {many}")


# ======================================================================= APO-F04
print("\n=== APO-F04 · Can an infinite sequence of refusals remain admissible? ===")
Q4 = "F04"
result("F04.1", Q4, "Open model (no constraint beyond the choice structure): permanent refusal is admissible", "EXACT-MODEL",
       rows[OPEN.name]["permanent_refusal_admissible"], "R^ω is a path of the open structure")
assert rows[OPEN.name]["permanent_refusal_admissible"]

# the closure theorem, bounded check over every small finite structure without fairness
checked = 0
for K in all_structures(3, with_fairness=False):
    la, _ = K.local_alternatives()
    if la and K.init in K.live() and any(K.label[t] == "R" for t in K.succ(K.init)):
        checked += 1
        assert K.permanent_refusal_admissible(), ("closure theorem counterexample", K.edges, K.label)
result("F04.2", Q4, "Closure theorem: if admissible histories are limit-closed (every history all of whose finite stages are admissible is admissible) and refusal is a live option at every not-yet-reconciled stage, then permanent refusal is admissible",
       "PROOF", "holds", "proof by König's lemma / induction on prefixes (FINDINGS §F04); the paths of any finite transition system form a limit-closed set",
       scope=f"bounded check: all {checked} structures with ≤3 unreconciled states, R/N labels, any transitions, satisfying LA with an R option at the start: none is a counterexample")
assert checked > 0

assert rows[FAIR.name]["local_alternatives"] and not rows[FAIR.name]["permanent_refusal_admissible"]
result("F04.3", Q4, "Without limit-closure, local alternatives at every finite stage are consistent with excluding permanent refusal", "EXACT-MODEL",
       "permanent refusal NOT admissible; every finite refusal sequence IS admissible",
       "the eventual-acceptance (liveness) model: each prefix Rⁿ extends to Rⁿ·A·…, so refusing is open at every stage, but R^ω itself is excluded")
for n in range(0, 15):   # every finite refusal sequence remains admissible in the liveness model
    # prefix R^n reaches state r (n ≥ 1) or start (n = 0); both are live in FAIR
    s = "r" if n else "start"
    assert s in FAIR.live()
result("F04.4", Q4, "In that model every finite refusal sequence Rⁿ is admissible", "PROOF", "holds for all n",
       "proof: Rⁿ·A·N^ω is an admissible history for every n", scope="instances n = 0..14 checked")

# where the exclusion comes from: search every small structure WITH a Büchi constraint
found = [K for K in all_structures(2, with_fairness=True) if K.fair and K.init in K.live() and K.local_alternatives()[0] and K.guaranteed_reconciliation()
         and any(K.label[t] == "R" for t in K.succ(K.init))]
nofair = [K for K in all_structures(2, with_fairness=False) if K.init in K.live() and K.local_alternatives()[0] and K.guaranteed_reconciliation()
          and any(K.label[t] == "R" for t in K.succ(K.init))]
assert found and not nofair
result("F04.5", Q4, "LA + guaranteed reconciliation + a refusal option is achievable only with a non-closed (fairness/liveness) constraint", "BOUNDED",
       f"{len(found)} structures with a Büchi constraint; 0 without",
       "consistent with F04.2: among limit-closed structures it is impossible",
       scope="all structures with ≤2 unreconciled states, with and without the constraint, whose start state has at least one admissible history (vacuous structures excluded)")

for T in range(0, 13):
    assert not deadline(T).permanent_refusal_admissible()
result("F04.6", Q4, "Under a deadline, permanent refusal is not admissible, but then refusal is not open at the last stage", "PROOF",
       "not admissible; LA fails", "see F01.5", scope="T = 0..12")
result("F04.7", Q4, "Probabilistic models: the all-refusal history is an admissible outcome of probability 0 (Σp = ∞) or of positive probability (Σp < ∞)",
       "PROOF", "admissible in both", "F01.6 gives probability exactly 1/2; F01.7 probability 0")

# A1–A5: actual vs necessary, in an S5 model over histories
worlds = {"w_accept": ("R", "A"), "w_refuse": ("R",)}             # lassos: R·A·N^ω is written as prefix R,A then loop N
def holds(world, phi):
    pre = ("R", "A") if world == "w_accept" else ()
    loop = ("N",) if world == "w_accept" else ("R",)
    return eval_lasso(phi, pre, loop)
actual = "w_accept"
A3_actual = holds(actual, UA)
A5 = any(holds(w, Al(R)) for w in worlds)              # ◇ permanent refusal
box_A3 = all(holds(w, UA) for w in worlds)
assert A3_actual and A5 and not box_A3
# exhaustive over every S5 model built from the two history types: □A3 ∧ ◇(permanent refusal) never holds
inconsistent = True
for subset in [("w_accept",), ("w_refuse",), ("w_accept", "w_refuse")]:
    if all(holds(w, UA) for w in subset) and any(holds(w, Al(R)) for w in subset):
        inconsistent = False
assert inconsistent
result("F04.8", Q4, "A3 read as ACTUAL (the actual history reconciles) is consistent with A5 (permanent refusal possible)", "EXACT-MODEL",
       "consistent", "S5 model: actual world R·A·N^ω, accessible world R^ω")
result("F04.9", Q4, "A3 read as NECESSARY (every admissible history reconciles) is inconsistent with A5", "PROOF", "inconsistent",
       "□F A and ◇G R cannot both hold (G R entails ¬F A); checked over every S5 model built from the two history types")


# ======================================================================= APO-F08
print("\n=== APO-F08 · Which conclusions change when the semantics change? ===")
Q8 = "F08"
claims = {
    "C1": "Universal opportunity entails universal acceptance",
    "C2": "Local alternatives at every stage are consistent with guaranteed reconciliation",
    "C3": "Given local alternatives, permanent refusal is admissible",
    "C4": "'All will reconcile' (actual) is consistent with 'permanent refusal is possible'",
    "C5": "Reconciliation with probability 1 excludes every refusal history",
    "C6": "Before the outcome, 'the creature will be reconciled' has a determinate truth value",
}
# Each cell: (value, note). value ∈ {"true", "false", "indeterminate", "assumption-dependent", "n/a"}; "n/a" = not expressible.
T, Fa, IND, DEP, NA = "true", "false", "indeterminate", "assumption-dependent", "n/a"
table = {}

# bounded facts used below
assert not any(K.init in K.live() and K.local_alternatives()[0] and K.guaranteed_reconciliation() and any(K.label[t] == "R" for t in K.succ(K.init))
               for K in all_structures(2, with_fairness=False))

def finite_LA_and_UA(n):
    words = list(product(("A", "R"), repeat=n))
    for mask in range(1, 1 << len(words)):
        H = [words[i] for i in range(len(words)) if mask >> i & 1]
        prefs = {w[:k] for w in H for k in range(n + 1)}
        la = all((q + ("A",)) in prefs and (q + ("R",)) in prefs for q in prefs if len(q) < n and "A" not in q)
        if la and all("A" in w for w in H):
            return True
    return False
for n in range(1, 5):
    assert not finite_LA_and_UA(n)

paths_open = {"refuse forever": ((), ("R",)), "accept at once": (("A",), ("N",)), "refuse then accept": (("R", "A"), ("N",))}
paths_fair = {k: v for k, v in paths_open.items() if k != "refuse forever"}
def peirce(paths): return all(eval_lasso(UA, *q) for q in paths.values())
def superval(paths):
    vals = {eval_lasso(UA, *q) for q in paths.values()}
    return T if vals == {True} else Fa if vals == {False} else IND
ockham = {k: eval_lasso(UA, *q) for k, q in paths_open.items()}
assert peirce(paths_open) is False and superval(paths_open) == IND and peirce(paths_fair) is True and superval(paths_fair) == T
assert set(ockham.values()) == {True, False}

table["linear time, arbitrary admissible sets"] = {
    "C1": (Fa, "F01.1"), "C2": (T, "the eventual-acceptance set (F01.4)"), "C3": (DEP, "true iff the set is limit-closed (F04.2 vs F04.3)"),
    "C4": (T, "F04.8"), "C5": (NA, "no measure"), "C6": (NA, "one history at a time")}
table["branching time, all paths of a finite system (CTL)"] = {
    "C1": (Fa, "F01.1 (open structure)"), "C2": (Fa, "F04.2; bounded F04.5"), "C3": (T, "F04.2: path sets are limit-closed"),
    "C4": (T, "actual path vs another path"), "C5": (NA, ""), "C6": (NA, "")}
table["branching time with a fairness (liveness) constraint"] = {
    "C1": (Fa, "entailment needs the fairness premise itself (F01.4)"), "C2": (T, "F01.4"), "C3": (Fa, "F04.3"),
    "C4": (Fa, "permanent refusal is not possible there"), "C5": (NA, ""), "C6": (NA, "")}
table["finite traces (bounded horizon)"] = {
    "C1": (Fa, ""), "C2": (Fa, "F08.1; every horizon is a deadline"), "C3": (T, "refusal through the horizon"),
    "C4": (T, ""), "C5": (NA, ""), "C6": (NA, "")}
table["probabilistic (independent chances)"] = {
    "C1": (Fa, "probability 1 iff Σp = ∞ (F01.8), never certainty; 1/2 failure for p_t = 1/(t+2)² (F01.6)"),
    "C2": (T, "constant p: positive refusal chance at every stage, acceptance with probability 1"),
    "C3": (T, "R^ω is in the outcome space"), "C4": (T, ""), "C5": (Fa, "F01.7: probability 1 ≠ every history"), "C6": (NA, "")}
table["alethic modal, A3 read as actual"] = {
    "C1": (Fa, ""), "C2": (NA, ""), "C3": (NA, ""), "C4": (T, "F04.8"), "C5": (NA, ""), "C6": (NA, "")}
table["alethic modal, A3 read as necessary"] = {
    "C1": (Fa, ""), "C2": (NA, ""), "C3": (NA, ""), "C4": (Fa, "F04.9"), "C5": (NA, ""), "C6": (NA, "")}
table["future contingents: Peircean"] = {k: (NA, "") for k in ("C1", "C2", "C3", "C4", "C5")}
table["future contingents: Peircean"]["C6"] = (T, "determinate: 'will' quantifies over all branches; in the open model the sentence is false")
table["future contingents: Ockhamist"] = {k: (NA, "") for k in ("C1", "C2", "C3", "C4", "C5")}
table["future contingents: Ockhamist"]["C6"] = (DEP, "truth only relative to a chosen history: " + str(ockham))
table["future contingents: supervaluation"] = {k: (NA, "") for k in ("C1", "C2", "C3", "C4", "C5")}
table["future contingents: supervaluation"]["C6"] = (Fa, "the sentence is indeterminate in the open model; determinately true in the fair model")

result("F08.1", Q8, "On finite traces, local alternatives and guaranteed reconciliation are inconsistent", "BOUNDED",
       "inconsistent", "every horizon is a deadline (F01.5)",
       scope="every non-empty admissible set H ⊆ {A,R}ⁿ for n = 1..4; general proof in FINDINGS")
result("F08.2", Q8, "'The creature will be reconciled', evaluated at the start, in the open branching model", "EXACT-MODEL",
       f"Peircean {peirce(paths_open)}; supervaluation {superval(paths_open)}; Ockhamist {ockham}",
       "the same sentence is false, indeterminate, or history-relative depending on the semantics of 'will'")
result("F08.3", Q8, "The same sentence in the fair (eventual-acceptance) model", "EXACT-MODEL",
       f"Peircean {peirce(paths_fair)}; supervaluation {superval(paths_fair)}", "determinately true once the liveness constraint is assumed")

changes, stable = [], {}
for cid in claims:
    vals = {row[cid][0] for row in table.values() if row[cid][0] != NA}
    (changes.append(cid) if len(vals) > 1 else stable.__setitem__(cid, vals.pop()))
assert stable == {"C1": Fa, "C5": Fa}, stable
assert changes == ["C2", "C3", "C4", "C6"], changes
result("F08.4", Q8, "Claims whose status changes across the semantics compared", "DEFINITIONAL", changes,
       f"stable wherever expressible: {stable}. C1 fails in every semantics without a bridging premise; C5 is expressible only probabilistically")

out = {"package": "APO-F01/F04/F08 research package", "standing": "CANDIDATE_UNRATIFIED · METAPHYSICALLY OPEN · not part of the sacred corpus",
       "python": sys.version.split()[0], "claims": claims, "semantics_table": table, "results": RESULTS}
with open(os.path.join(HERE, "RESULTS.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
print(f"\n{len(RESULTS)} results, all assertions passed. Wrote RESULTS.json")
