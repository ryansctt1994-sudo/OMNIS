"""Independent cross-check of the exact lasso evaluator against a naive evaluator on the unrolled word.
For u·v^ω, positions i ≥ |u| repeat with period |v|, so every temporal operator is decided within |u| + |v| positions
of any start (the naive evaluator unrolls far enough for nested formulas). Run: python3 -I selftest.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from itertools import product
from apo.core import atom, Not, And, Or, X, Ev, Al, U, eval_lasso, lassos

def naive(phi, u, v, i=0):
    L, P = len(u), len(v)
    def at(j): return u[j] if j < L else v[(j - L) % P]
    def norm(j): return j if j < L else L + (j - L) % P
    H = L + P                       # every distinct position is within norm(i) .. norm(i)+H
    op = phi.op
    if op == "true": return True
    if op == "atom": return at(i) == phi.args[0]
    if op == "not": return not naive(phi.args[0], u, v, i)
    if op == "and": return all(naive(g, u, v, i) for g in phi.args)
    if op == "or": return any(naive(g, u, v, i) for g in phi.args)
    if op == "X": return naive(phi.args[0], u, v, norm(i + 1))
    if op == "F": return any(naive(phi.args[0], u, v, norm(i + k)) for k in range(H))
    if op == "G": return all(naive(phi.args[0], u, v, norm(i + k)) for k in range(H))
    if op == "U":
        for k in range(H):
            if naive(phi.args[1], u, v, norm(i + k)): return True
            if not naive(phi.args[0], u, v, norm(i + k)): return False
        return False
    raise ValueError(op)

A, R, N = atom("A"), atom("R"), atom("N")
base = [A, R, N]
forms = list(base)
for f in base:
    forms += [Not(f), X(f), Ev(f), Al(f)]
for f, g in product(base, repeat=2):
    forms += [U(f, g), And(f, Ev(g)), Or(Al(f), Ev(g))]
forms += [Al(Ev(Or(A, R))), Ev(Al(R)), Al(Ev(A)), Ev(Al(Not(R))), U(Not(A), And(R, X(A))), Al(Or(Not(R), Ev(A))), X(X(Ev(Al(N))))]
n = 0
for u, v in lassos(3, 3):
    for f in forms:
        assert eval_lasso(f, u, v) == naive(f, u, v), (f, u, v)
        n += 1
print(f"selftest: {len(forms)} formulas × all lassos |u| ≤ 3, |v| ≤ 3 over {{A,R,N}} = {n} evaluations agree")
