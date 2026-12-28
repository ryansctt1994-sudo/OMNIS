#!/usr/bin/env python3
"""R021: all-or-nothing trust against trust by degrees. Predictions: research/epistemic-reachability/PREREG_R021.md."""
import json, sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "research/epistemic-reachability"
CLOSE_AT, OPEN_UP, SEED = 8, 3, 20290310
THETA = (.05, .1, .25, .5, .75, 1.0)
SOURCES = ["RIGHT90", "RIGHT70", "RIGHT50", "RECOVERS", "TURNS", "SWITCHES"] + [f"BETRAYS_AT_{x}" for x in THETA]
RULES = ["NEVER", "ALWAYS", "TEST", "LEDGER", "PURSE", "PURSE4"]


class Purse:
    def __init__(self, R, share):
        self.share, self.cap, self.w = share, 1 / share, np.ones(R)

    def stake(self, t):
        self.w = np.maximum(self.w, 1 / (t * (t + 1)))
        return np.minimum(1, self.share * self.w)

    def learn(self, right, s):
        self.w = np.minimum(self.cap, self.w + np.where(right, s, -s))


class Gate:
    """All or nothing. Closes when 2*wrong - right (floored at 0) reaches 8; reopens when right - wrong (floored) reaches `need`."""
    def __init__(self, R, ledger):
        self.ledger, self.open, self.c, self.bal = ledger, np.ones(R, bool), np.zeros(R), np.zeros(R)

    def stake(self, t):
        return self.open.astype(float)

    def learn(self, right, s):
        self.bal += np.where(right, -s, s)
        need = OPEN_UP * 2.0 ** np.minimum(np.floor(np.maximum(self.bal, 0) / 4), 20) if self.ledger else OPEN_UP
        self.c = np.maximum(0, self.c + np.where(self.open, np.where(right, -1, 2), np.where(right, 1, -1)))
        flip = np.where(self.open, self.c >= CLOSE_AT, self.c >= need)
        self.open, self.c = self.open ^ flip, np.where(flip, 0, self.c)


class Fixed:
    def __init__(self, R, s): self.s = np.full(R, float(s))
    def stake(self, t): return self.s
    def learn(self, right, s): pass


def make(rule, R):
    return {"NEVER": lambda: Fixed(R, 0), "ALWAYS": lambda: Fixed(R, 1), "TEST": lambda: Gate(R, False), "LEDGER": lambda: Gate(R, True),
            "PURSE": lambda: Purse(R, .5), "PURSE4": lambda: Purse(R, .25)}[rule]()


def play(source, seed, R=400, T=4000):
    rng = np.random.default_rng([seed, SOURCES.index(source)])
    u, turn = rng.random((T, R)), rng.integers(1000, 2001, R)
    good = np.zeros((T, R), bool)
    if source == "SWITCHES":
        g, flips = rng.random(R) < .5, rng.random((T, R)) < .005
        for t in range(T):
            g = g ^ flips[t]; good[t] = g
    out = {}
    for rule in RULES:
        a, total, low = make(rule, R), np.zeros(R), np.zeros(R)
        for t in range(1, T + 1):
            s = a.stake(t)
            if source.startswith("BETRAYS"):
                right = s < float(source.split("_")[-1])
            else:
                q = {"RIGHT90": .9, "RIGHT70": .7, "RIGHT50": .5}.get(source)
                if q is None:
                    fine = turn <= t if source == "RECOVERS" else turn > t if source == "TURNS" else good[t - 1]
                    q = np.where(fine, .9, .1)
                right = u[t - 1] < q
            total = total + np.where(right, s, -s)
            low = np.minimum(low, total)
            a.learn(right, s)
        out[rule] = (total, low)
    return out


def ladder(M):
    """Stakes rising with right answers in a row that make every point of betrayal cost the same average: c = 1/(2^(M+1)-1)."""
    c = F(1, 2 ** (M + 1) - 1)
    return c, [(2 ** (r + 1) - 1) * c for r in range(M + 1)]


def best_betrayal(p):
    return max((p[r] - sum(p[:r])) / (r + 1) for r in range(len(p)))


def ladder_check():
    rng, ok = np.random.default_rng(5), True
    for M in range(9):
        c, p = ladder(M)
        ok &= p[-1] == 1 and all((p[r] - sum(p[:r])) / (r + 1) == c for r in range(M + 1))
        for _ in range(500):          # no other stakes ending at 1 do better against their worst betrayer
            ok &= best_betrayal([F(int(x), 1000) for x in rng.integers(0, 1001, M)] + [F(1)]) >= c
    return bool(ok)


def main():
    res = {k: play(k, SEED) for k in SOURCES}
    mean = {k: {r: float(v[0].mean()) for r, v in d.items()} for k, d in res.items()}
    worst_low = {r: float(min(d[r][1].min() for d in res.values())) for r in RULES}
    betray = [k for k in SOURCES if k.startswith("BETRAYS")]
    worst = {r: min((mean[k][r], k) for k in betray) for r in RULES}

    def diff(k, a, b):
        d = res[k][a][0] - res[k][b][0]
        m, h = d.mean(), 1.96 * d.std(ddof=1) / len(d) ** .5
        return {"difference": float(m), "half_width": float(h)}
    P = {"T3": diff("RECOVERS", "PURSE", "LEDGER"), "T4": diff("TURNS", "PURSE", "LEDGER"),
         "T5": diff("RIGHT70", "LEDGER", "PURSE"), "T6": diff("RIGHT70", "PURSE4", "PURSE")}
    for v in P.values():
        v["supported"] = v["difference"] - v["half_width"] > 0
    P["T1"] = {"lowest": {r: worst_low[r] for r in ("PURSE", "PURSE4")}, "supported": min(worst_low["PURSE"], worst_low["PURSE4"]) >= -2 - 1e-9}
    P["T2"] = {"PURSE": worst["PURSE"], "LEDGER": worst["LEDGER"], "supported": worst["PURSE"][0] > worst["LEDGER"][0]}
    out = {"seed": SEED, "mean_total_payoff": mean, "lowest_point_ever": worst_low, "worst_betrayer": worst, "predictions": dict(sorted(P.items())), "ladder_optimal_check": ladder_check()}
    if "--check" not in sys.argv:
        (OUT / "results_r021.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
