"""APO research kernel: histories, temporal formulas, admissibility structures and exact probability.

Standard library only. Everything here is deterministic.

Vocabulary (one creature, discrete opportunities t = 0, 1, 2, ...):
  A  an opportunity is offered and accepted        (reconciliation occurs)
  R  an opportunity is offered and refused
  N  no opportunity at this step / nothing happens (used after reconciliation, or for steps without an offer)

A history is an infinite word over {A, R, N}. Ultimately periodic histories u·v^ω ("lassos") are represented exactly
by the pair (u, v); formulas are evaluated on them exactly, so a lasso countermodel is an exact infinite model, not a
bounded approximation.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from typing import Callable, Iterable

SIGMA = ("A", "R", "N")


# ---------------------------------------------------------------- linear temporal formulas on lassos (exact)
@dataclass(frozen=True)
class F:
    op: str
    args: tuple = ()

    def __repr__(self):
        if self.op == "atom":
            return self.args[0]
        if self.op in ("not", "X", "F", "G"):
            return f"{self.op}({self.args[0]!r})" if self.op != "not" else f"¬{self.args[0]!r}"
        if self.op in ("and", "or", "U"):
            sym = {"and": " ∧ ", "or": " ∨ ", "U": " U "}[self.op]
            return "(" + sym.join(map(repr, self.args)) + ")"
        if self.op == "true":
            return "⊤"
        raise ValueError(self.op)


def atom(a: str) -> F: return F("atom", (a,))
def Not(f): return F("not", (f,))
def And(*fs): return F("and", tuple(fs))
def Or(*fs): return F("or", tuple(fs))
def X(f): return F("X", (f,))
def Ev(f): return F("F", (f,))        # eventually
def Al(f): return F("G", (f,))        # always
def U(f, g): return F("U", (f, g))
TRUE = F("true")
OFFER = Or(atom("A"), atom("R"))


def eval_lasso(phi: F, u: tuple, v: tuple) -> bool:
    """Truth of phi at position 0 of the infinite word u·v^ω. Exact (fixpoints over the finite position graph)."""
    assert len(v) >= 1
    L = len(u) + len(v)
    letter = [*u, *v]
    succ = [i + 1 if i + 1 < L else len(u) for i in range(L)]

    def ev(f: F) -> list[bool]:
        if f.op == "true":
            return [True] * L
        if f.op == "atom":
            return [letter[i] == f.args[0] for i in range(L)]
        if f.op == "not":
            a = ev(f.args[0]); return [not x for x in a]
        if f.op == "and":
            parts = [ev(g) for g in f.args]; return [all(p[i] for p in parts) for i in range(L)]
        if f.op == "or":
            parts = [ev(g) for g in f.args]; return [any(p[i] for p in parts) for i in range(L)]
        if f.op == "X":
            a = ev(f.args[0]); return [a[succ[i]] for i in range(L)]
        if f.op in ("F", "G", "U"):
            if f.op == "F": lhs, rhs = [True] * L, ev(f.args[0])
            elif f.op == "G": return [not x for x in ev(Ev(Not(f.args[0])))]
            else: lhs, rhs = ev(f.args[0]), ev(f.args[1])
            res = rhs[:]                                     # least fixpoint of  rhs ∨ (lhs ∧ X res)
            changed = True
            while changed:
                changed = False
                for i in range(L):
                    if not res[i] and lhs[i] and res[succ[i]]:
                        res[i] = True; changed = True
            return res
        raise ValueError(f.op)

    return ev(phi)[0]


def lassos(max_prefix: int, max_loop: int, alphabet=SIGMA) -> Iterable[tuple[tuple, tuple]]:
    for lp in range(max_prefix + 1):
        for lv in range(1, max_loop + 1):
            for u in product(alphabet, repeat=lp):
                for v in product(alphabet, repeat=lv):
                    yield u, v


def find_lasso(phi: F, max_prefix=3, max_loop=3, alphabet=SIGMA):
    """Smallest lasso satisfying phi within the bounds, or None. A hit is an exact infinite model of phi."""
    for u, v in lassos(max_prefix, max_loop, alphabet):
        if eval_lasso(phi, u, v):
            return u, v
    return None


# ---------------------------------------------------------------- admissibility structures: finite Kripke + optional Büchi fairness
@dataclass
class Kripke:
    """A finite transition system. Each state carries the letter of the step it represents and whether the creature
    is already reconciled there. The admissible histories are the label sequences of infinite paths from `init`;
    if `fair` is given, only paths that visit a `fair` state infinitely often are admissible (a Büchi condition)."""
    name: str
    states: list[str]
    init: str
    edges: dict[str, list[str]]
    label: dict[str, str]
    reconciled: dict[str, bool]
    fair: set[str] | None = None
    note: str = ""

    def succ(self, s): return self.edges.get(s, [])

    # states from which an admissible (fair) infinite path starts, inside an allowed set of states
    def eg(self, allowed: set[str]) -> set[str]:
        """Fair EG over `allowed`: states with a fair infinite path staying in `allowed` (Emerson–Lei fixpoint)."""
        fairset = set(self.states) if self.fair is None else set(self.fair)
        Z = set(allowed)
        while True:
            # states in Z that can reach (within Z, in ≥1 step) a fair state in Z, from which Z continues
            target = Z & fairset
            reach = set()
            frontier = {s for s in Z if any(t in target for t in self.succ(s))}
            while frontier:
                reach |= frontier
                frontier = {s for s in Z - reach if any(t in reach for t in self.succ(s))}
            newZ = Z & reach
            if newZ == Z:
                return Z
            Z = newZ

    def reachable(self) -> set[str]:
        seen, todo = {self.init}, [self.init]
        while todo:
            s = todo.pop()
            for t in self.succ(s):
                if t not in seen: seen.add(t); todo.append(t)
        return seen

    def live(self) -> set[str]:
        return self.eg(set(self.states))

    # --- the properties the research questions are about
    def local_alternatives(self) -> tuple[bool, list[str]]:
        """LA: at every reachable, live, not-yet-reconciled state, both accepting and refusing at the next opportunity
        lead somewhere admissible (a live successor labelled A and one labelled R). Returns (holds, violating states)."""
        live, bad = self.live(), []
        for s in sorted(self.reachable() & live):
            if self.reconciled[s]:
                continue
            labs = {self.label[t] for t in self.succ(s) if t in live}
            if not {"A", "R"} <= labs:
                bad.append(s)
        return (not bad), bad

    def guaranteed_reconciliation(self) -> bool:
        """Every admissible history eventually reconciles: no fair path from init avoids reconciliation."""
        never = {s for s in self.states if not self.reconciled[s]}
        return self.init not in self.eg(never)

    def permanent_refusal_admissible(self) -> bool:
        """Some admissible history refuses at every opportunity forever (offers keep coming, never accepted)."""
        refusing = {s for s in self.states if not self.reconciled[s] and self.label[s] in ("R", "N")}
        # require infinitely many offers on that path: restrict fairness to refusal states
        sub = Kripke(self.name, self.states, self.init, self.edges, self.label, self.reconciled,
                     fair=({s for s in refusing if self.label[s] == "R"} & (set(self.fair) if self.fair is not None else set(self.states))))
        return self.init in sub.eg(refusing)

    def some_history_reconciles(self) -> bool:
        live = self.live()
        seen, todo = {self.init}, [self.init] if self.init in live else []
        while todo:
            s = todo.pop()
            if self.reconciled[s]:
                return True
            for t in self.succ(s):
                if t in live and t not in seen: seen.add(t); todo.append(t)
        return False


def base_structure(name: str, fair: bool, note: str = "") -> Kripke:
    """start → (A | R); after R the creature is offered again; after A it is reconciled and stays so."""
    return Kripke(
        name=name, states=["start", "r", "a", "done"], init="start",
        edges={"start": ["r", "a"], "r": ["r", "a"], "a": ["done"], "done": ["done"]},
        label={"start": "N", "r": "R", "a": "A", "done": "N"},
        reconciled={"start": False, "r": False, "a": True, "done": True},
        fair={"done"} if fair else None, note=note)


def irresistible() -> Kripke:
    return Kripke("irresistible offer", ["start", "a", "done"], "start",
                  {"start": ["a"], "a": ["done"], "done": ["done"]},
                  {"start": "N", "a": "A", "done": "N"}, {"start": False, "a": True, "done": True},
                  note="every offer is accepted")


def deadline(T: int) -> Kripke:
    """Refusal is possible at the first T opportunities; at opportunity T+1 only acceptance is admissible."""
    states = ["start"] + [f"r{i}" for i in range(1, T + 1)] + ["a", "done"]
    edges = {"start": ["r1", "a"] if T >= 1 else ["a"], "a": ["done"], "done": ["done"]}
    for i in range(1, T + 1):
        edges[f"r{i}"] = [f"r{i + 1}", "a"] if i < T else ["a"]
    label = {s: ("R" if s.startswith("r") else "A" if s == "a" else "N") for s in states}
    rec = {s: s in ("a", "done") for s in states}
    return Kripke(f"deadline after {T} refusals", states, "start", edges, label, rec, note=f"acceptance forced by opportunity {T + 1}")


def all_structures(n_unreconciled: int, with_fairness: bool):
    """Exhaustive family: `n` unreconciled states (labels R or N) plus one acceptance state `a` and an absorbing
    reconciled state `done`; every transition relation among the unreconciled states and into `a`, every start state.
    Used for bounded checks of general claims."""
    U_ = [f"u{i}" for i in range(n_unreconciled)]
    pairs = [(s, t) for s in U_ for t in U_ + ["a"]]
    for labs in product(("R", "N"), repeat=n_unreconciled):
        for mask in range(1 << len(pairs)):
            edges = {s: [] for s in U_}
            for k, (s, t) in enumerate(pairs):
                if mask >> k & 1:
                    edges[s].append(t)
            edges["a"] = ["done"]; edges["done"] = ["done"]
            label = dict(zip(U_, labs)); label.update({"a": "A", "done": "N"})
            rec = {s: False for s in U_}; rec.update({"a": True, "done": True})
            fairs = [None, {"done"}] if with_fairness else [None]
            for fair in fairs:
                yield Kripke("enumerated", U_ + ["a", "done"], "u0", edges, label, rec, fair=fair)


# ---------------------------------------------------------------- exact probability
def prob_never_accept_partial(p: Callable[[int], Fraction], n: int) -> Fraction:
    """P(refuse at opportunities 0..n-1) for independent acceptance chances p(t): the product of (1 − p(t))."""
    out = Fraction(1)
    for t in range(n):
        out *= 1 - p(t)
    return out
