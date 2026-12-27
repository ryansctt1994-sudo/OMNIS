#!/usr/bin/env python3
"""R012-R015 (research/experiments/SAPIENTIA/PREREG.md).

    python3 tools/sapientia_r012_r015.py --dev   # development seeds; chooses FIX k for R012
    python3 tools/sapientia_r012_r015.py         # evaluation seeds; needs dev.json
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "SAPIENTIA"
DEV, EVAL = 20280101, 20280115
LEVEL, RESAMPLES = 0.9875, 10000


def boot(d, seed):
    rng = np.random.default_rng([seed, 77])
    d = np.asarray(d, float)
    n = len(d)
    means = np.array([d[rng.integers(0, n, n)].mean() for _ in range(RESAMPLES)])
    a = (1 - LEVEL) / 2
    return [float(d.mean()), float(np.quantile(means, a)), float(np.quantile(means, 1 - a))]


def verdict(ci, margin=0.0):
    return {"mean": round(ci[0], 6), "lo": round(ci[1], 6), "hi": round(ci[2], 6), "margin": margin, "supported": bool(ci[2] < margin)}


# ---------------------------------------------------------------- R012
COST, KMAX, CAP, ROUNDS = 0.01, 15, 80, 2000


def lead_loss(q, k, c=COST):
    """Expected loss of sampling until one side leads by k (exact, uncapped)."""
    if k == 0:
        return 0.5
    if abs(q - 0.5) < 1e-12:
        return 0.5 + c * k * k
    r = q / (1 - q)
    err = 1 / (1 + r ** k)
    return err + c * k * (1 - 2 * err) / (2 * q - 1)


QGRID = np.round(np.arange(0.5, 0.991, 0.01), 2)
KSTAR = np.array([int(np.argmin([lead_loss(q, k) for k in range(KMAX + 1)])) for q in QGRID])


def kstar(q):
    return KSTAR[np.clip(np.rint((np.clip(q, 0.5, 0.99) - 0.5) * 100).astype(int), 0, len(QGRID) - 1)]


def r012(seed, S, ks=range(0, 9)):
    res = {}
    for e, env in enumerate(["FIXED", "VARYING"]):
        rng = np.random.default_rng([seed, 12, e])
        names = [f"K{k}" for k in ks] + ["MYOPIC", "ADAPT", "PROBE", "ORACLE"]
        tot = {n: np.zeros(S) for n in names}
        stats = {n: [np.full(S, 1.4), np.full(S, 0.6)] for n in ("ADAPT", "PROBE")}  # right, wrong (mean 0.7)
        q = np.full(S, 0.7)
        idx = np.arange(S)
        for t in range(ROUNDS):
            if env == "VARYING" and t % 50 == 0:
                q = rng.choice([0.5, 0.6, 0.7, 0.8, 0.9], S)
            step = np.where(rng.random((S, CAP)) < q[:, None], 1, -1)
            lead = np.cumsum(step, axis=1)
            tie = rng.random(S) < 0.5
            for n in names:
                if n in stats:
                    a, b = stats[n]
                    k = kstar(a / (a + b))
                    if n == "PROBE" and t % 10 == 0:
                        k = np.maximum(k, 1)
                elif n == "ORACLE":
                    k = kstar(q)
                elif n == "MYOPIC":
                    k = (q - 0.5 > COST).astype(int)
                else:
                    k = np.full(S, int(n[1:]))
                hit = np.abs(lead) >= np.maximum(k, 1)[:, None]
                first = np.where(hit.any(1), hit.argmax(1), CAP - 1)
                used = np.where(k > 0, first + 1, 0)
                final = np.where(k > 0, lead[idx, first], 0)
                wrong = np.where(final == 0, tie, final < 0)
                tot[n] += wrong + COST * used
                if n in stats:
                    a, b = stats[n]
                    right = (used + final) / 2
                    d = 0.98 ** used
                    stats[n] = [a * d + right, b * d + used - right]
        res[env] = {n: v / ROUNDS for n, v in tot.items()}
    return res


# ---------------------------------------------------------------- R013
NIN, Q13, EPS = 5, 16, 0.05


def rule_tables():
    X = np.array(list(itertools.product([0, 1], repeat=NIN)))
    rows, size = [], []
    for lit in itertools.product([-1, 0, 1], repeat=NIN):
        rows.append(np.all([(X[:, i] == l) if l >= 0 else np.ones(32, bool) for i, l in enumerate(lit)], axis=0))
        size.append(sum(l >= 0 for l in lit))
    narrow = np.array(rows)
    code = lambda M: (M * (1 << np.arange(32, dtype=np.int64))).sum(1)
    nc = set(code(narrow).tolist())
    i, j = np.triu_indices(len(narrow), 1)
    wide = narrow[i] | narrow[j]
    small = (np.array(size)[i] >= 1) & (np.array(size)[j] >= 1) & (np.array(size)[i] <= 3) & (np.array(size)[j] <= 3)
    c, first = np.unique(code(wide), return_index=True)
    keep = np.array([x not in nc for x in c])
    small_codes = set(code(wide[small]).tolist())
    wide_u, c = wide[first][keep], c[keep]
    return narrow, np.array(size), wide_u, np.array([x in small_codes for x in c])


def r013(seed, S):
    narrow, size, wide, wsmall = rule_tables()
    allh = np.vstack([narrow, wide]).astype(np.float32)
    nN, nW = len(narrow), len(wide)
    LN, LW = np.log(1 - EPS), np.log(EPS)
    pools = {"NARROW": np.flatnonzero((size >= 1) & (size <= 3)), "WIDE": nN + np.flatnonzero(wsmall)}
    arms = [("RANDOM", "NARROW"), ("POSITIVE", "NARROW"), ("DISCRIM", "NARROW"), ("DISCRIM", "GROW"), ("DISCRIM", "MIX"), ("RANDOM", "MIX")]
    res = {}
    for e, (truth, pool) in enumerate(pools.items()):
        rng = np.random.default_rng([seed, 13, e])
        out = {f"{a}-{b}": np.zeros(S) for a, b in arms}
        for s in range(S):
            f = allh[rng.choice(pool)] > 0.5
            flips = rng.random((Q13, 32)) < EPS
            rq = rng.integers(0, 32, Q13)
            jit = rng.random((Q13, 32)) * 1e-6
            for a, b in arms:
                n = nN if b == "NARROW" else nN + nW
                ll = np.zeros(n, np.float64)
                prior = np.zeros(n)
                prior[:nN] = -math.log(nN) + (math.log(0.9) if b == "MIX" else 0)
                if n > nN:
                    prior[nN:] = -math.log(nW) + (math.log(0.1) if b == "MIX" else 0)
                opened = b != "GROW"

                def post():
                    m = n if opened else nN
                    lp = ll[:m] + prior[:m]
                    w = np.exp(lp - lp.max())
                    return (w / w.sum()).astype(np.float32), m
                for t in range(Q13):
                    if a == "RANDOM":
                        x = rq[t]
                    else:
                        w, m = post()
                        p = w @ allh[:m]
                        if a == "DISCRIM":
                            x = int(np.argmin(np.abs(p - 0.5) + jit[t]))
                        else:
                            top = allh[int(np.argmax(w))]
                            x = int(np.argmax(top + jit[t]))
                    y = f[x] ^ flips[t, x]
                    ll += np.where((allh[:n, x] > 0.5) == y, LN, LW)
                    if not opened:
                        ev = lambda v: v.max() + math.log(np.exp(v - v.max()).sum())
                        if ev(ll[nN:] + prior[nN:]) - ev(ll[:nN] + prior[:nN]) > math.log(3):
                            opened = True
                w, m = post()
                out[f"{a}-{b}"][s] = np.mean(((w @ allh[:m]) > 0.5) != f)
        res[truth] = out
    return res


# ---------------------------------------------------------------- R014
def r014(seed, S, T=2000, CH=1000, D=6, g=0.99):
    reps = [(0, 1)] + [(0, 1, j) for j in range(2, D)]
    res = {}
    idx = np.arange(S)
    for e, env in enumerate(["SAME", "PARAM", "STRUCT"]):
        rng = np.random.default_rng([seed, 14, e])
        p0 = rng.random((S, 4))
        p1 = rng.random((S, 8))
        extra = rng.integers(2, D, S)
        cnt = [np.ones((S, 2 ** len(r), 2)) for r in reps] + [np.ones((S, 2 ** D, 2))]
        score = np.zeros((S, len(reps)))
        cur = np.zeros(S, int)
        loss = {n: np.zeros(S) for n in ("RETUNE", "REVISE", "MIX", "RICH")}
        for t in range(T):
            X = rng.integers(0, 2, (S, D))
            base = 2 * X[:, 0] + X[:, 1]
            if t < CH or env == "SAME":
                p = p0[idx, base]
            elif env == "PARAM":
                p = p1[idx, base]
            else:
                p = p1[idx, 2 * base + X[idx, extra]]
            y = (rng.random(S) < p).astype(int)
            cells = [base] + [2 * base + X[:, j] for j in range(2, D)] + [X @ (1 << np.arange(D))]
            pr = np.stack([c[idx, k, 1] / c[idx, k].sum(1) for c, k in zip(cnt, cells)], 1)
            P = pr[:, :-1]
            w = np.exp(score - score.max(1, keepdims=True))
            w /= w.sum(1, keepdims=True)
            if t >= CH:
                for n, v in (("RETUNE", P[:, 0]), ("REVISE", P[idx, cur]), ("MIX", (w * P).sum(1)), ("RICH", pr[:, -1])):
                    loss[n] += (v - y) ** 2 / (T - CH)
            score = g * score + np.log(np.where(y[:, None] == 1, P, 1 - P))
            best = score.argmax(1)
            cur = np.where(score[idx, best] - score[idx, cur] > 3, best, cur)
            for c, k in zip(cnt, cells):
                c[...] = 1 + g * (c - 1)  # discount towards the uniform prior
                c[idx, k, y] += 1
        res[env] = loss
    return res


# ---------------------------------------------------------------- R015
def ncdf(x):
    return 0.5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2)))


def r015(seed, S, n=8, m=3):
    res = {}
    for e, env in enumerate(["NORMAL", "HEAVY"]):
        rng = np.random.default_rng([seed, 15, e])
        draw = (lambda sh: rng.standard_normal(sh)) if env == "NORMAL" else (lambda sh: 0.5 * rng.standard_t(2, sh))
        V, H = draw((S, n, m)), draw((S, n))
        sd = rng.uniform(0.2, 2.0, (S, n))
        w = rng.dirichlet(np.ones(m), S)
        Ve = V + sd[..., None] * rng.standard_normal((S, n, m))
        He = H + sd * rng.standard_normal((S, n))
        true = (V * w[:, None]).sum(2) - 3 * (H > 1)
        r = 1 / (1 + sd ** 2)
        risk = 3 * (1 - ncdf((1 - r * He) / (sd * np.sqrt(r))))
        Vs = Ve * r[..., None]
        total = (Vs * w[:, None]).sum(2)
        caut = (total - risk).argmax(1)
        ok = (total > 0.5) & (risk < 0.5)
        pick = {"NAIVE": ((Ve * w[:, None]).sum(2) - 3 * (He > 1)).argmax(1), "CAUTIOUS": caut,
                "MAXIMIN": (Vs.min(2) - risk).argmax(1), "FIRST": np.where(ok.any(1), ok.argmax(1), caut)}
        res[env] = {k: true.max(1) - true[np.arange(S), v] for k, v in pick.items()}
    return res


def main():
    dev = "--dev" in sys.argv
    seed = DEV if dev else EVAL
    f = 0.25 if dev else 1
    a, b, c, d = r012(seed, int(400 * f)), r013(seed, int(300 * f)), r014(seed, int(400 * f)), r015(seed, int(20000 * f))
    if dev:
        fix = {env: min((n for n in v if n[0] == "K"), key=lambda n: v[n].mean()) for env, v in a.items()}
        (OUT / "dev.json").write_text(json.dumps({"seed": seed, "FIX": fix}, indent=2) + "\n")
    fix = json.loads((OUT / "dev.json").read_text())["FIX"]
    for env in a:
        a[env]["FIX"] = a[env][fix[env]]
    t = lambda x, y, m=0.0: verdict(boot(x - y, seed), m)
    V, F = a["VARYING"], a["FIXED"]
    nn, nw = b["NARROW"], b["WIDE"]
    tests = {
        "D1": t(V["ADAPT"], V["FIX"]), "D2": t(F["ADAPT"], F["FIX"], 0.002), "D3": t(F["FIX"], F["MYOPIC"]), "D4": t(V["PROBE"], V["ADAPT"]),
        "N1": t(nn["DISCRIM-NARROW"], nn["POSITIVE-NARROW"]), "N2": t(nw["RANDOM-NARROW"], nw["DISCRIM-NARROW"]),
        "N3": t(nw["DISCRIM-GROW"], nw["DISCRIM-NARROW"]), "N4": t(nn["DISCRIM-GROW"], nn["DISCRIM-NARROW"], 0.01),
        "M1": t(c["STRUCT"]["REVISE"], c["STRUCT"]["RETUNE"]), "M2": t(c["SAME"]["REVISE"], c["SAME"]["RETUNE"], 0.001),
        "M3": t(c["PARAM"]["REVISE"], c["PARAM"]["RETUNE"], 0.001), "M4": t(c["STRUCT"]["MIX"], c["STRUCT"]["REVISE"]),
        "S1": t(d["NORMAL"]["CAUTIOUS"], d["NORMAL"]["NAIVE"]), "S2": t(d["HEAVY"]["CAUTIOUS"], d["HEAVY"]["NAIVE"]),
        "S3": t(d["NORMAL"]["CAUTIOUS"], d["NORMAL"]["MAXIMIN"]), "S4": t(d["NORMAL"]["FIRST"], d["NORMAL"]["CAUTIOUS"], 0.1)}
    means = {r: {env: {k: round(float(x.mean()), 5) for k, x in v.items()} for env, v in z.items()} for r, z in (("R012", a), ("R013", b), ("R014", c), ("R015", d))}
    txt = json.dumps({"seed": seed, "fix": fix, "means": means, "tests": tests}, indent=1) + "\n"
    print(txt)
    if not dev:
        (OUT / "results.json").write_text(txt)


if __name__ == "__main__":
    main()
