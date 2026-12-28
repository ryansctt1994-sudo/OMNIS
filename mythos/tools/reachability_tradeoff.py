#!/usr/bin/env python3
"""Exact results on recovery: the harm/recovery trade-off, fading attention, noisy probes, correlated listeners.

Proofs are in research/epistemic-reachability/REACHABILITY_NOTES.md; the trade-off is also in
research/mathesis-magna/Tradeoff.lean. This script checks them by enumeration and arithmetic.
"""
import json, math, sys
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "research/epistemic-reachability/tradeoff.json"


# 1. Trade-off. Each round the agent decides (from the past) whether to act on the source, then learns
# whether the answer was right. Acting on a wrong answer costs 1, on a right one gains 1.
# "Recovers within M": after M right answers in a row, whatever came before, the agent acts.
def best_rule_value(n, M):
    """Least worst-case net harm at round n over all deterministic rules that recover within M."""
    @lru_cache(None)
    def v(t, run):            # rounds left, right answers in a row so far (capped at M)
        if t == 0:
            return 0
        act = max(1 + v(t - 1, 0), -1 + v(t - 1, min(M, run + 1)))
        if run >= M:
            return act        # the rule has no choice
        return min(act, max(v(t - 1, 0), v(t - 1, min(M, run + 1))))
    return v(n, 0)


def brute(n, M):
    """The same value with no state compression: every history is its own decision point."""
    def v(h):
        if len(h) == n:
            return 0
        act = max(1 + v(h + (0,)), -1 + v(h + (1,)))
        if len(h) >= M and all(h[len(h) - M:]):
            return act
        return min(act, max(v(h + (0,)), v(h + (1,))))
    return v(())


# 2. Fading attention: a closed mind checks in round t with chance e_t (independently).
def never_checked(e, T):
    p = 1.0
    for t in range(1, T + 1):
        p *= 1 - e(t)
    return p


# 3. Noisy checks: closed until the running count (right minus wrong, never below 0) reaches m.
def reopen_time(m, q, eps):
    """Expected rounds from 0 to m; each round a check happens with chance eps and says 'good' with chance q."""
    d = F(1, 1)
    total, d = F(0), F(1) / q          # d = expected checks from k to k+1; floor at 0
    for k in range(m):
        total += d
        d = F(1) / q + (1 - q) / q * d
    return total / eps


def main():
    grid = [(n, M) for n in range(0, 41) for M in range(0, 9)]
    formula_ok = all(best_rule_value(n, M) == n // (M + 1) for n, M in grid)
    brute_ok = all(brute(n, M) == n // (M + 1) for n in range(0, 11) for M in range(0, 5))
    fade = {}
    for name, e in {"1/(2t)": lambda t: .5 / t, "1/(t+1)": lambda t: 1 / (t + 1), "2/(t+2)": lambda t: 2 / (t + 2), "1/(t+1)^2": lambda t: 1 / (t + 1) ** 2}.items():
        row, p, s = {}, 1.0, 0.0
        for t in range(1, 10 ** 6 + 1):
            s += p                      # sum of P(not yet checked) = expected waiting time so far
            p *= 1 - e(t)
            if t in (10 ** 2, 10 ** 4, 10 ** 6):
                row[t] = {"never_checked": p, "mean_wait_up_to": s}
        fade[name] = row
    noisy = {f"q={q}": {m: float(reopen_time(m, F(q), F(1, 10))) for m in (3, 6, 12, 24)} for q in ("9/10", "7/10", "6/10", "1/2", "4/10")}
    # closed form for q != 1/2: m/(2q-1) - (r - r^(m+1))/((1-r)(2q-1)), r = (1-q)/q
    cf = all(abs(float(reopen_time(m, F(q), F(1))) - (m / (2 * float(F(q)) - 1) - (lambda r: r * (1 - r ** m) / ((1 - r) * (2 * float(F(q)) - 1)))((1 - float(F(q))) / float(F(q))))) < 1e-6 * max(1, float(reopen_time(m, F(q), F(1))))
             for q in ("9/10", "7/10", "6/10", "4/10") for m in range(1, 25))
    corr = {rho: {N: rho * .9 + (1 - rho) * .9 ** N for N in (1, 3, 10, 100)} for rho in (0, .1, .3)}
    res = {"tradeoff_formula_floor_n_over_M_plus_1": formula_ok, "cases": len(grid), "brute_force_agrees": brute_ok,
           "example_n_1000": {M: 1000 // (M + 1) for M in (0, 3, 9, 30, 99)}, "fading": fade,
           "noisy_mean_rounds_to_reopen_eps_0.1": noisy, "noisy_closed_form_ok": cf, "miss_chance_correlated": corr}
    if "--check" not in sys.argv:
        OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
