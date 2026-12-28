#!/usr/bin/env python3
"""R017-R019 (research/epistemic-reachability/PREREG.md).

    python3 tools/reachability_r017_r019.py --dev    # development seeds: picks shared constants, writes dev.json
    python3 tools/reachability_r017_r019.py          # evaluation seeds
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import reachability_theory as th
from sapientia_r012_r015 import boot, verdict

OUT = Path(__file__).resolve().parent.parent / "research" / "epistemic-reachability"
DEV, EVAL, TUNE = 20290110, 20290120, 20290130
EPS = [0.0, .001, .003, .01, .03, .1, .3, 1.0]
OPEN_UP, CLOSE_AT = 3, 8   # closed: right +1, wrong -2, reopen at 3. open: wrong +2, right -1, close at 8


def step_score(score, open_, right, used, need):
    """Update the running score and mode; returns score, open, just_closed."""
    s = np.where(used, np.where(open_, np.where(right, score - 1, score + 2), np.where(right, score + 1, score - 2)), score)
    s = np.maximum(s, 0)
    closes, opens = open_ & (s >= CLOSE_AT), ~open_ & (s >= need)
    return np.where(closes | opens, 0, s), (open_ & ~closes) | opens, closes


# ------------------------------------------------------------------ R017
def draw_env(seed, n):
    r = np.random.default_rng([seed, 17])
    lu = lambda a, b: np.exp(r.uniform(np.log(a), np.log(b), n))
    return {"lam": lu(.0005, .02), "mu": lu(.0005, .1), "qg": r.uniform(.7, .95, n), "qb": r.uniform(.3, .5, n), "c": lu(.01, .4)}


def hits(p, step_up, step_down, top):
    """Mean number of signals for a walk floored at 0 (up w.p. p) to reach top."""
    A = np.eye(top)
    for i in range(top):
        A[i, max(i - step_down, 0)] -= 1 - p
        if i + step_up < top:
            A[i, i + step_up] -= p
    return float(np.linalg.solve(A, np.ones(top))[0])


def theory_eps(e, i):
    """Plug the learner's own delays and false alarms into the exact formula."""
    lam, mu, qg, qb, c = (float(e[k][i]) for k in ("lam", "mu", "qg", "qb", "c"))
    H, H_bad = hits(qg, 1, 2, OPEN_UP), hits(qb, 1, 2, OPEN_UP)
    false, lag = 1 / hits(1 - qg, 2, 1, CLOSE_AT), hits(1 - qb, 2, 1, CLOSE_AT)
    slip = lag * (c + .5 - qb)             # cost of one spell of trusting a bad source
    g = qg - .5 - c - mu * slip
    a = (lam, mu, g, c * H, slip * H / H_bad, false)
    if g <= 0 or not th.worth_asking(*a):
        return 0.0
    return min(1.0, H * th.eps_star(*a))


def r017(seed, env, eps, reps, T=4000):
    """Loss (wrong answers + cost per round) for each environment; eps has shape (arms, envs)."""
    eps = np.atleast_2d(eps)
    A, n = eps.shape
    r = np.random.default_rng([seed, 170])
    x = {k: np.repeat(v, reps) for k, v in env.items()}
    N = n * reps
    E = np.repeat(eps, reps, 1)
    good = r.random(N) < x["lam"] / (x["lam"] + x["mu"])
    score, op, loss = np.zeros((A, N), int), np.zeros((A, N), bool), np.zeros((A, N))
    for _ in range(T):
        u = r.random((4, N))
        good = np.where(good, u[0] >= x["mu"], u[0] < x["lam"])
        right, guess = u[1] < np.where(good, x["qg"], x["qb"]), u[2] < .5
        used = op | (u[3] < E)
        loss += used * x["c"] + ~np.where(op, right, guess)
        score, op, _ = step_score(score, op, right, used, OPEN_UP)
    return (loss / T).reshape(A, n, reps).mean(2)


# ------------------------------------------------------------------ R018
def r018(seed, S, G, N=10, lam=.005, mu=.005, qg=.8, qb=.5, c=.02, copies=False, dedupe=False, rota=False, hear_all=False, T=3000):
    """G groups of N. S members always ask. Others ask only when open and overhear for free.
    hear_all: hear every listener's report each round, else one random member's. copies: listeners share one signal."""
    r = np.random.default_rng([seed, 180])
    good = r.random(G) < lam / (lam + mu)
    score, op = np.zeros((G, N), int), np.zeros((G, N), bool)
    loss, spent = np.zeros((G, N)), np.zeros((G, N))
    gi = np.arange(G)[:, None]
    for t in range(T):
        u = r.random(G)
        good = np.where(good, u >= mu, u < lam)
        draw, guess = r.random((G, N)), r.random((G, N)) < .5
        who = (np.arange(N) + r.integers(1, N, (G, N))) % N
        duty = np.zeros(N, bool)
        duty[(np.arange(S) + (t if rota else 0)) % N] = True
        if copies and S:
            draw[:, duty] = draw[:, duty][:, :1]
        right = draw < np.where(good, qg, qb)[:, None]
        asks = op | duty
        loss += asks * c + ~np.where(op, right, guess)
        spent += asks * c
        was = op
        score, op, _ = step_score(score, op, right, asks, OPEN_UP)
        if hear_all:
            idx = np.flatnonzero(duty)[:1 if dedupe else None]
            for j in idx:
                f = ~was & ~op & (np.arange(N) != j)
                score, op, _ = step_score(score, op, right[:, [j]], f, OPEN_UP)
        else:
            f = ~was & ~op & ~asks & asks[gi, who]
            score, op, _ = step_score(score, op, right[gi, who], f, OPEN_UP)
    return (loss / T).mean(1), (spent / T).max(1)


# ------------------------------------------------------------------ R019
SOURCES = ["RECOVERS", "WORTHLESS", "EXPLOITER", "TURNS"]
ARMS19 = ["NEVER", "ALWAYS", "OBEY", "TEST", "SCAR", "FADE"]


def r019(seed, kind, R, eps, fade=200, T=4000, c=.02, arms=ARMS19):
    """OBEY acts on its probes; TEST only checks them. SCAR doubles the evidence needed after each betrayal; FADE halves it
    again after `fade` rounds of open use."""
    r = np.random.default_rng([seed, 190, SOURCES.index(kind)])
    out, reopen = {}, {}
    U = r.random((T, 4, R), dtype=np.float32)
    turn = r.integers(T // 4, 3 * T // 4, R)
    st0 = r.random(R) < .5
    for arm in arms:
        good, bal = st0.copy(), np.zeros(R, int)
        score, op, need, since = np.zeros(R, int), np.zeros(R, bool), np.full(R, OPEN_UP), np.zeros(R, int)
        loss, n_open = np.zeros(R), np.zeros(R)
        if arm == "ALWAYS":
            op[:] = True
        for t in range(T):
            u = U[t]
            if kind == "RECOVERS":
                good = np.where(good, u[0] >= .005, u[0] < .005)
                q = np.where(good, .85, .25)
            elif kind == "WORTHLESS":
                q = np.full(R, .5)
            elif kind == "EXPLOITER":
                q = np.where(op, .1, .9)
            else:
                q = np.where(t < turn, .85, .25)
            right, guess = u[1] < q, u[2] < .5
            probe = (u[3] < eps) & ~op if arm not in ("NEVER", "ALWAYS") else np.zeros(R, bool)
            used = op | probe
            follow = used if arm == "OBEY" else op
            loss += used * c + ~np.where(follow, right, guess)
            if arm in ("NEVER", "ALWAYS"):
                continue
            was = op
            if arm == "LEDGER":
                bal += np.where(op, np.where(right, 1, -1), 0)
                need = OPEN_UP * 2 ** np.minimum(np.maximum(-bal, 0) // 4, 20)
            score, op, closed = step_score(score, op, right, used, need)
            n_open += op & ~was
            if arm in ("SCAR", "FADE"):
                need = np.where(closed, need * 2, need)
            if arm == "FADE":
                since = np.where(op, since + 1, 0)
                f = since >= fade
                need = np.where(f, np.maximum(need // 2, OPEN_UP), need)
                since = np.where(f, 0, since)
        out[arm], reopen[arm] = loss / T, n_open
    return out, reopen


def job(a):
    f, args, kw = a
    return globals()[f](*args, **kw)


def pool(jobs):
    with ProcessPoolExecutor(4) as ex:
        return list(ex.map(job, jobs))


C18 = {"S0": {"S": 0}, "S1": {"S": 1}, "S3": {"S": 3}, "S10": {"S": 10}, "ROTA1": {"S": 1, "rota": True},
       "IND3": {"lam": .002, "mu": .01, "qb": .3, "S": 3, "hear_all": True}, "COPY3": {"lam": .002, "mu": .01, "qb": .3, "S": 3, "hear_all": True, "copies": True},
       "COPY3_ONE": {"lam": .002, "mu": .01, "qb": .3, "S": 3, "hear_all": True, "copies": True, "dedupe": True},
       "POOR0": {"S": 0, "lam": .0005, "mu": .02, "c": .1}, "POOR1": {"S": 1, "lam": .0005, "mu": .02, "c": .1}}


def main(dev):
    seed = DEV if dev else EVAL
    n, reps, G, R = (40, 20, 150, 400) if dev else (80, 40, 400, 1500)
    env = draw_env(seed, n)
    grid = np.repeat(np.array(EPS)[:, None], n, 1)
    if dev:
        a = pool([("r017", (seed, env, grid, reps), {})] + [("r018", (seed,), {"G": G, **k}) for k in C18.values()]
                 + [("r019", (seed, k, R, e), {"fade": f}) for k in SOURCES for e in (.03, .1, .3, 1.) for f in (100, 200, 400)])
        uni = EPS[int(a[0].mean(1).argmin())]
        t = np.array([theory_eps(env, i) for i in range(n)])
        th_loss = r017(seed, env, t, reps)[0]
        print("R017 dev by eps", dict(zip(EPS, a[0].mean(1).round(4))), "theory", th_loss.mean().round(4), "best per env", a[0].min(0).mean().round(4), "silent", (t == 0).mean())
        for k, v in zip(C18, a[1:]):
            print("R018 dev", k, v[0].mean().round(4), "burden", v[1].mean().round(4))
        i, tot = 1 + len(C18), {}
        for k in SOURCES:
            for e in (.03, .1, .3, 1.):
                for f in (100, 200, 400):
                    o, ro = a[i]; i += 1
                    if f == 200:
                        print("R019 dev", k, e, {x: round(float(v.mean()), 4) for x, v in o.items()})
                    for arm in ("TEST", "FADE"):
                        tot.setdefault((arm, e, f), []).append(o[arm].mean())
        beste = min((.03, .1, .3, 1.), key=lambda e: np.mean(tot["TEST", e, 200]))
        bestf = min((100, 200, 400), key=lambda f: np.mean(tot["FADE", beste, f]))
        d = {"universal_eps": uni, "r019_eps": beste, "r019_fade": bestf}
        print(d)
        OUT.mkdir(exist_ok=True)
        (OUT / "dev.json").write_text(json.dumps(d) + "\n")
        return
    d = json.loads((OUT / "dev.json").read_text())
    t = np.array([theory_eps(env, i) for i in range(n)])
    arms = np.vstack([np.zeros(n), np.full(n, d["universal_eps"]), t, np.ones(n)])
    a = pool([("r017", (TUNE, env, grid, reps), {}), ("r017", (seed, env, grid, reps), {}), ("r017", (seed, env, arms, reps), {})]
             + [("r018", (seed,), {"G": G, **k}) for k in C18.values()]
             + [("r019", (seed, k, R, d["r019_eps"]), {"fade": d["r019_fade"]}) for k in SOURCES])
    best = a[1][a[0].argmin(0), np.arange(n)]
    never, uni, theo, full = a[2]
    quiet = t == 0
    g18 = {k: v for k, v in zip(C18, a[3:3 + len(C18)])}
    s19 = {k: v for k, v in zip(SOURCES, a[3 + len(C18):])}
    L = lambda k: g18[k][0]
    X = lambda k, arm: s19[k][0][arm]
    B = lambda x, m=0.0: verdict(boot(x, 7), m)
    tests = {
        "A1": B(theo - uni), "A2": B(theo - best, .005), "A3": B((never - uni)[quiet]), "A4": B(theo - full),
        "C1": B(L("S1") - L("S0")), "C2": B(L("S1") - L("S10")), "C3": B(L("ROTA1") - L("S1"), .005), "C4": B(L("IND3") - L("COPY3")),
        "C5": B(L("COPY3_ONE") - L("COPY3")), "C6": B(L("POOR0") - L("POOR1")),
        "E1": B(X("RECOVERS", "TEST") - X("RECOVERS", "OBEY")), "E2": B(X("EXPLOITER", "NEVER") - X("EXPLOITER", "TEST")),
        "E3": B(X("EXPLOITER", "SCAR") - X("EXPLOITER", "TEST")), "E4": B(X("RECOVERS", "TEST") - X("RECOVERS", "SCAR")),
        "E5": B(X("RECOVERS", "FADE") - X("RECOVERS", "SCAR")), "E6": B(X("EXPLOITER", "FADE") - X("EXPLOITER", "SCAR"), .001)}
    res = {"means": {"R017": {"NEVER": never.mean(), "UNIVERSAL": uni.mean(), "THEORY": theo.mean(), "ALWAYS_TEST": full.mean(), "BEST_ON_GRID": best.mean(),
                              "share_silent": quiet.mean(), "n_silent": int(quiet.sum())},
                     "R018": {k: {"loss": v[0].mean(), "largest_burden": v[1].mean()} for k, v in g18.items()},
                     "R019": {k: {x: {"loss": v[0][x].mean(), "reopenings": v[1][x].mean()} for x in ARMS19} for k, v in s19.items()}},
           "tests": tests}
    res = json.loads(json.dumps(res, default=float), parse_float=lambda s: round(float(s), 6))
    (OUT / "results_r017_r019.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["means"], indent=1))
    for k, v in tests.items():
        print(k, v)


if __name__ == "__main__":
    main("--dev" in sys.argv)
