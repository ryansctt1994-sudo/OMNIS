#!/usr/bin/env python3
"""R022: a purse that remembers good service. Predictions: research/epistemic-reachability/PREREG_R022.md."""
import json, sys
import reachability_r021 as m

SEED = 20290415


class Credit(m.Purse):
    """Stake half the purse, at most 1. Up to K of what the source has earned stays in the purse."""
    def __init__(self, R, K):
        super().__init__(R, .5)
        self.cap = float(K)


base = m.make
m.make = lambda rule, R: Credit(R, int(rule[6:])) if rule.startswith("CREDIT") else base(rule, R)
RULES = ["ALWAYS", "TEST", "LEDGER", "PURSE", "CREDIT4", "CREDIT8", "CREDIT16"]


def play(k, seed=SEED, **kw):
    keep, m.RULES = m.RULES, RULES
    try:
        return m.play(k, seed, **kw)
    finally:
        m.RULES = keep


def main():
    res = {k: play(k) for k in m.SOURCES}
    mean = {k: {r: float(v[0].mean()) for r, v in d.items()} for k, d in res.items()}
    low = {r: float(min(d[r][1].min() for d in res.values())) for r in RULES}

    def diff(k, a, b, share=1.0, margin=0.0):
        d = res[k][a][0] - share * res[k][b][0]
        x, h = float(d.mean()), float(1.96 * d.std(ddof=1) / len(d) ** .5)
        return {"difference": x, "half_width": h, "supported": bool(x - h > margin)}
    P = {"U1": {"lowest": {r: low[r] for r in RULES[-3:]}, "supported": min(low[r] for r in RULES[-3:]) >= -2 - 1e-9},
         "U2": diff("RIGHT70", "CREDIT8", "TEST", margin=50), "U3": diff("RIGHT90", "CREDIT4", "ALWAYS", share=.99),
         "U4": diff("TURNS", "CREDIT8", "LEDGER"), "U5": diff("RECOVERS", "LEDGER", "CREDIT8")}
    out = {"seed": SEED, "mean_total_payoff": mean, "lowest_point_ever": low, "predictions": P}
    if "--check" not in sys.argv:
        (m.OUT / "results_r022.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(P, indent=1))
    for k, d in mean.items():
        print(k, {r: round(x, 1) for r, x in d.items()})


if __name__ == "__main__":
    main()
