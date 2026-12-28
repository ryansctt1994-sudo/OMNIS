#!/usr/bin/env python3
"""Return Lab: the Architecture of Return as checkable models (Consolidation 004, track C).

Two parts, kept apart as the lanes require:

1. Branching-time checks on small transition systems. A tiny CTL checker (EF, AG, AF,
   with optional strong fairness on edges) evaluates the house properties:
     Infinite Table      AG EF home    return is never closed off
     Arrival guaranteed  AF home       every path eventually reaches home
     Final rest          AF AG home    every path eventually stays home for good
   on the APO models (open, irresistible, deadline, fair) and on one new model the
   APO package leaves out: RELAPSE, where a creature may leave after returning, as
   the house's Empty Loom ("the right to stop, refuse, withdraw") requires.

2. Exact probabilities (fractions) for return and rest: the chance that one stay at
   the table is permanent when departure chances q_s fade with time at the table.

    python3 mythos/tools/return_lab.py           # write kb/sources/return_lab.json
    python3 mythos/tools/return_lab.py --check   # exit 1 if stale

Facts about models, not about persons, freedom or God.
"""
import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kb" / "sources" / "return_lab.json"


# ---------------------------------------------------------------- CTL checker
class System:
    """Finite transition system. edges: {state: [(label, next_state), ...]}."""

    def __init__(self, name, edges, init, home, fair=()):
        self.name, self.edges, self.init, self.home = name, edges, init, set(home)
        self.states = set(edges)
        self.fair = list(fair)  # strong fairness: (state, label) taken infinitely often if state visited infinitely often
        for s, outs in edges.items():
            assert outs, f"{name}: deadlock at {s}"

    def succ(self, s):
        return {t for _, t in self.edges[s]}


def EF(m, p):
    reach = set(p)
    changed = True
    while changed:
        changed = False
        for s in m.states - reach:
            if m.succ(s) & reach:
                reach.add(s)
                changed = True
    return reach


def AG(m, p):
    return m.states - EF(m, m.states - set(p))


def _sccs(nodes, succ):
    index, low, stack, on, out, i = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = i[0]
        i[0] += 1
        stack.append(v)
        on.add(v)
        for w in succ(v):
            if w not in nodes:
                continue
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = set()
            while True:
                w = stack.pop()
                on.discard(w)
                comp.add(w)
                if w == v:
                    break
            out.append(comp)

    for v in sorted(nodes):
        if v not in index:
            visit(v)
    return out


def EG_fair(m, p):
    """States with a fair infinite path staying inside p forever (Emerson-Lei for strong fairness)."""
    p = set(p)

    def good_core(nodes):
        # nontrivial SCCs of `nodes` in which every strong-fairness edge that is enabled is also kept
        result = set()
        for comp in _sccs(nodes, m.succ):
            v = next(iter(comp))
            if len(comp) == 1 and v not in m.succ(v):
                continue
            bad = {s for (s, lab) in m.fair if s in comp
                   and not any(l == lab and t in comp for l, t in m.edges[s])}
            if bad:
                result |= good_core(comp - bad)
            else:
                result |= comp
        return result

    core = good_core(p)
    # states in p that can reach the core while staying in p
    reach = set(core)
    changed = True
    while changed:
        changed = False
        for s in p - reach:
            if m.succ(s) & reach:
                reach.add(s)
                changed = True
    return reach


def AF(m, p):
    """AF p under the system's fairness: no fair path avoids p forever."""
    return m.states - EG_fair(m, m.states - set(p))


def check(m):
    home = m.home
    table = AG(m, EF(m, home))
    arrive = AF(m, home)
    rest = AF(m, AG(m, home))
    i = m.init
    return {"infinite_table_AG_EF_home": i in table,
            "arrival_AF_home": i in arrive,
            "final_rest_AF_AG_home": i in rest,
            "refusal_open_at_every_unreconciled_state": all(
                any(l == "R" for l, _ in m.edges[s]) for s in m.states - home),
            "departure_open_at_every_home_state": all(any(l == "D" for l, _ in m.edges[s]) for s in home)}


def models(deadline=3):
    U, H = "U", "H"
    out = [
        System("open", {U: [("R", U), ("A", H)], H: [("N", H)]}, U, [H]),
        System("irresistible", {U: [("A", H)], H: [("N", H)]}, U, [H]),
        System("deadline", {**{f"U{k}": [("R", f"U{k+1}"), ("A", H)] for k in range(deadline)},
                            f"U{deadline}": [("A", H)], H: [("N", H)]}, "U0", [H]),
        System("fair", {U: [("R", U), ("A", H)], H: [("N", H)]}, U, [H], fair=[(U, "A")]),
        # RELAPSE: the Empty Loom applies after return too. T = at the table.
        System("relapse", {U: [("R", U), ("A", "T")], "T": [("S", "T"), ("D", U)]}, U, ["T"]),
        System("relapse_fair_return", {U: [("R", U), ("A", "T")], "T": [("S", "T"), ("D", U)]}, U, ["T"],
               fair=[(U, "A")]),
        System("relapse_fair_both", {U: [("R", U), ("A", "T")], "T": [("S", "T"), ("D", U)]}, U, ["T"],
               fair=[(U, "A"), ("T", "D")]),
    ]
    return out


# ---------------------------------------------------------------- probability
def stay_forever(q, n):
    """Partial product prod_{s<n} (1 - q(s)): chance a stay survives n steps at the table."""
    v = Fraction(1)
    for s in range(n):
        v *= 1 - q(s)
    return v


SCHEDULES = {
    "q_s = 1/(s+2)^2 (fading, summable)": (lambda s: Fraction(1, (s + 2) ** 2), "(n+2)/(2(n+1)) -> 1/2"),
    "q_s = 1/(s+2) (fading, not summable)": (lambda s: Fraction(1, s + 2), "1/(n+1) -> 0"),
    "q_s = 1/10 (constant)": (lambda s: Fraction(1, 10), "(9/10)^n -> 0"),
    "q_s = 0 (confirmed rest)": (lambda s: Fraction(0), "1"),
}


def eventual_rest(c):
    """Return chance p > 0 at every unreconciled step (so each refusal run ends almost surely); each stay is
    permanent with probability c. Stays are independent tries, so P(some stay is permanent) = 1 if c > 0, and
    the number of departures before final rest is geometric with mean (1 - c) / c."""
    return {"P_final_rest": 1 if c > 0 else 0, "mean_departures_before_rest": str((1 - c) / c) if c > 0 else None}


def probability_part(n=200):
    rows = []
    for name, (q, closed) in SCHEDULES.items():
        v = stay_forever(q, n)
        rows.append({"schedule": name, "P_stay_survives_n": f"{v.numerator}/{v.denominator}" if v.denominator < 10**6 else float(v),
                     "n": n, "closed_form": closed, "float": round(float(v), 6)})
    # exact identity checks for the two telescoping schedules, n = 1..200
    ok_half = all(stay_forever(SCHEDULES["q_s = 1/(s+2)^2 (fading, summable)"][0], k) == Fraction(k + 2, 2 * (k + 1))
                  for k in range(1, 201))
    ok_zero = all(stay_forever(SCHEDULES["q_s = 1/(s+2) (fading, not summable)"][0], k) == Fraction(1, k + 1)
                  for k in range(1, 201))
    return {"stays": rows, "identity_half_checked_n_1_200": ok_half, "identity_zero_checked_n_1_200": ok_zero,
            "rest_when_each_stay_is_permanent_with_c_1_2": eventual_rest(Fraction(1, 2)),
            "rest_when_c_0": eventual_rest(Fraction(0))}


def empty_throne_policy():
    """12-06 Codex: P = A and S and F and not R and not V and E; 'exactly one of 64 combinations permits action';
    'removing any conjunct admits an additional combination'."""
    lits = [(0, True), (1, True), (2, True), (3, False), (4, False), (5, True)]  # A, S, F, not R, not V, E
    def permits(bits, drop=None):
        return all(bits[i] == want for k, (i, want) in enumerate(lits) if k != drop)
    full = sum(permits(b) for b in product([False, True], repeat=6))
    dropped = [sum(permits(b, d) for b in product([False, True], repeat=6)) for d in range(6)]
    return {"permitting_combinations": full, "of": 64, "after_dropping_each_conjunct": dropped}


def build():
    return {
        "meta": {"built_by": "tools/return_lab.py",
                 "lane": "evidence for the computed facts about these models; the mapping to house symbols is interpretation",
                 "properties": {"infinite_table": "AG EF home", "arrival": "AF home (under the model's strong fairness, if any)",
                                "final_rest": "AF AG home"}},
        "models": {m.name: check(m) for m in models()},
        "probability": probability_part(),
        "empty_throne_policy": empty_throne_policy(),
    }


def render():
    return json.dumps(build(), indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    new = render()
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == new
        print("return lab", "up to date" if ok else "STALE")
        sys.exit(0 if ok else 1)
    OUT.write_text(new, encoding="utf-8")
    d = json.loads(new)
    for k, v in d["models"].items():
        print(f"{k:22s}", {a.split('_')[0] + '_' + a.split('_')[1]: b for a, b in v.items()})
    print(json.dumps(d["probability"], indent=1)[:900])
    print(d["empty_throne_policy"])
