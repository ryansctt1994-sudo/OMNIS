#!/usr/bin/env python3
"""How much must one be ready to lose, to be fair to an imperfect friend? Exact numbers for Theorem 9.

State: credit W in [0,K]. Stake s <= min(1,W). Right (chance q): W -> min(K, W+s). Wrong: W -> W-s.
Any rule whose fall from its own best point never exceeds K is of this form (the stake can never exceed the credit left).
Shortfall per round: (2q-1)(1-s), what full trust would have earned and this rule did not.
"""
import json, sys
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "research/epistemic-reachability"
G = 16                              # grid: stakes and credit in sixteenths; credit never falls below 1/16 (a tiny gift)


def moves(K):
    n = K * G
    w = np.arange(n + 1)[:, None]
    s = np.arange(G + 1)[None, :]
    ok = (s <= w) & (w > 0)
    ok[0, 0] = True
    return w, s, ok, np.minimum(n, w + s), np.maximum(1, w - s)


def best_rate(q, K, sweeps=60000, tol=1e-10):
    """Least long-run shortfall per round on the grid (relative value iteration; brackets the value)."""
    w, s, ok, up, dn = moves(K)
    cost = np.where(ok, (2 * q - 1) * (1 - s / G), np.inf)
    h = np.zeros(K * G + 1)
    for _ in range(sweeps):
        new = (cost + q * h[up] + (1 - q) * h[dn]).min(1)
        d = (new - h)[1:]
        if d.max() - d.min() < tol:
            break
        h = new - new[-1]
    return float(d.min()), float(d.max())


def rule_rate(q, K, share=.5, n=2000000, seed=1):
    """The simple rule: stake half the credit, at most 1. Simulated."""
    rng = np.random.default_rng([seed, K, int(100 * q)])
    R = 2000; w = np.full(R, float(K)); tot = 0.
    for u in rng.random((n // R, R)):
        s = np.minimum(1, share * w); tot += (1 - s).sum()
        w = np.maximum(1 / G, np.where(u < q, np.minimum(K, w + s), w - s))
    return (2 * q - 1) * tot / n


def lower(q, K):
    """Theorem 9: no rule whose fall never exceeds K has a smaller long-run shortfall against a friend right with chance q."""
    r = (1 - q) / q
    A = r ** K * (1 - r) / np.log(1 / r)
    return float((2 * q - 1) * A / (1 + A))


def main():
    rows = []
    for q in (.7, .9):
        for K in (1, 2, 3, 4, 6, 8) if q == .7 else (1, 2, 3, 4):
            lo, hi = best_rate(q, K)
            rows.append({"q": q, "K": K, "best": hi, "gap": hi - lo, "half_rule": rule_rate(q, K), "proved_lower": lower(q, K),
                         "gambler": ((1 - q) / q) ** K})
            print({k: float(f"{v:.3g}") for k, v in rows[-1].items()})
            assert lower(q, K) <= hi + 1e-9 and hi <= rows[-1]["half_rule"] + 2e-3
    if "--check" not in sys.argv:
        (OUT / "credit.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
