#!/usr/bin/env python3
"""R012B and R016 (research/experiments/SAPIENTIA/PREREG_R012B_R016.md). Use --dev to tune, then run without it."""
import json
import math
import sys

import numpy as np

import sapientia_r012_r015 as m

EVAL2, QCOST, QMAX = 20280215, 0.002, 40
TAUS, NS = [0.002, 0.005, 0.01, 0.02, 0.04], [4, 8, 12, 16, 20, 24, 32, 40]
ARMS = {"FULL": ("DISCRIM", "MIX", "STOP"), "RANDOM": ("RANDOM", "MIX", "STOP"), "NARROW": ("DISCRIM", "NARROW", "STOP"),
        "FIXED": ("DISCRIM", "MIX", "FIXED"), "PLAIN": ("RANDOM", "NARROW", "FIXED")}


def r012b(seed, S):
    res = {}
    idx = np.arange(S)
    for e, env in enumerate(["FIXED", "VARYING"]):
        rng = np.random.default_rng([seed, 121, e])
        q, a, b = np.full(S, 0.7), np.full(S, 1.4), np.full(S, 0.6)
        tot = {"FLOOR": np.zeros(S), "FIX": np.zeros(S), "ORACLE": np.zeros(S)}
        for t in range(m.ROUNDS):
            if env == "VARYING" and t % 50 == 0:
                q = rng.choice([0.5, 0.6, 0.7, 0.8, 0.9], S)
            lead = np.cumsum(np.where(rng.random((S, m.CAP)) < q[:, None], 1, -1), 1)
            tie = rng.random(S) < 0.5
            for n, k in (("FLOOR", np.maximum(m.kstar(a / (a + b)), 2)), ("FIX", np.full(S, 4 if env == "FIXED" else 3)), ("ORACLE", m.kstar(q))):
                hit = np.abs(lead) >= np.maximum(k, 1)[:, None]
                f = np.where(hit.any(1), hit.argmax(1), m.CAP - 1)
                used = np.where(k > 0, f + 1, 0)
                fin = np.where(k > 0, lead[idx, f], 0)
                tot[n] += np.where(fin == 0, tie, fin < 0) + m.COST * used
                if n == "FLOOR":
                    right, d = (used + fin) / 2, 0.98 ** used
                    a, b = a * d + right, b * d + used - right
        res[env] = {n: v / m.ROUNDS for n, v in tot.items()}
    return res


def r016(seed, S):
    """Error and expected error after every number of queries, so tuning and stopping need one pass."""
    narrow, size, wide, wsmall = m.rule_tables()
    H = np.vstack([narrow, wide]).astype(np.float32)
    nN, nW = len(narrow), len(wide)
    pools = [np.flatnonzero((size >= 1) & (size <= 3)), nN + np.flatnonzero(wsmall)]
    rng = np.random.default_rng([seed, 16])
    keys = {(a, s) for a, s, _ in ARMS.values()}
    err = {k: np.zeros((S, QMAX + 1)) for k in keys}
    exp = {k: np.zeros((S, QMAX + 1)) for k in keys}
    for s in range(S):
        f = H[rng.choice(pools[s % 2])] > 0.5
        flips, rq, jit = rng.random((QMAX, 32)) < m.EPS, rng.integers(0, 32, QMAX), rng.random((QMAX, 32)) * 1e-6
        for (how, space) in sorted(keys):
            n = nN if space == "NARROW" else nN + nW
            lp = np.full(n, -math.log(nN))
            if n > nN:
                lp[:nN] += math.log(0.9)
                lp[nN:] = math.log(0.1) - math.log(nW)
            for t in range(QMAX + 1):
                w = np.exp(lp - lp.max())
                p = (w / w.sum()).astype(np.float32) @ H[:n]
                err[how, space][s, t] = np.mean((p > 0.5) != f)
                exp[how, space][s, t] = np.minimum(p, 1 - p).mean()
                if t < QMAX:
                    x = rq[t] if how == "RANDOM" else int(np.argmin(np.abs(p - 0.5) + jit[t]))
                    y = f[x] ^ flips[t, x]
                    lp = lp + np.where((H[:n, x] > 0.5) == y, math.log(1 - m.EPS), math.log(m.EPS))
    return err, exp


def arm_loss(err, exp, arm, setting):
    a, s, stop = ARMS[arm]
    S = len(err[a, s])
    if stop == "FIXED":
        n = np.full(S, setting)
    else:
        hit = exp[a, s] < setting
        n = np.where(hit.any(1), hit.argmax(1), QMAX)
    return err[a, s][np.arange(S), n] + QCOST * n, n


def main():
    dev = "--dev" in sys.argv
    if dev:
        err, exp = r016(m.DEV, 200)
        tuned = {arm: min(NS if v[2] == "FIXED" else TAUS, key=lambda z: arm_loss(err, exp, arm, z)[0].mean()) for arm, v in ARMS.items()}
        (m.OUT / "dev_r016.json").write_text(json.dumps(tuned, indent=1) + "\n")
        print(tuned, {a: round(arm_loss(err, exp, a, z)[0].mean(), 4) for a, z in tuned.items()})
        return
    tuned = json.loads((m.OUT / "dev_r016.json").read_text())
    b = r012b(EVAL2, 400)
    err, exp = r016(EVAL2, 400)
    L = {a: arm_loss(err, exp, a, z) for a, z in tuned.items()}
    t4 = lambda d, g=0.0: m.verdict(m.boot(d, EVAL2), g)
    m.LEVEL, keep = 0.975, m.LEVEL
    tests = {"B1": t4(b["VARYING"]["FLOOR"] - b["VARYING"]["FIX"]), "B2": t4(b["FIXED"]["FLOOR"] - b["FIXED"]["FIX"], 0.003)}
    m.LEVEL = keep
    for y, a in zip(("Y1", "Y2", "Y3", "Y4"), ("RANDOM", "NARROW", "FIXED", "PLAIN")):
        tests[y] = t4(L["FULL"][0] - L[a][0])
    out = {"seed": EVAL2, "tuned": tuned, "R012B": {e: {k: round(float(v.mean()), 5) for k, v in z.items()} for e, z in b.items()},
           "R016": {a: {"loss": round(float(l.mean()), 5), "queries": round(float(n.mean()), 2), "narrow_truth": round(float(l[::2].mean()), 5), "wide_truth": round(float(l[1::2].mean()), 5)} for a, (l, n) in L.items()}, "tests": tests}
    txt = json.dumps(out, indent=1) + "\n"
    (m.OUT / "results_r012b_r016.json").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
