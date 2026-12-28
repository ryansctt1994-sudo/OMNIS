#!/usr/bin/env python3
"""R020 NOESIS and the ledger rule (research/epistemic-reachability/PREREG_R020.md).

    --worst   exact worst case of the ledger rule against any source (dynamic programme)
    --dev     development; writes dev_r020.json
"""
import json
import math
import sys

import numpy as np

from reachability_r017_r019 import CLOSE_AT, OPEN_UP, OUT
from reachability_r017_r019 import SOURCES, r019, step_score
from sapientia_r012_r015 import boot, verdict
from concurrent.futures import ProcessPoolExecutor

DEV, EVAL, CAPNEED = 20290210, 20290220, 3 * 2 ** 20


def need_for(balance):
    """The ledger rule: evidence required doubles with every 4 points of net harm done so far."""
    k = np.maximum(-balance, 0) // 4
    return np.minimum(OPEN_UP * 2 ** np.minimum(k, 20), CAPNEED)


def worst_case(n):
    """Greatest net harm (wrong minus right answers acted on) any source can do in t = 0..n rounds, if every round is a check or a use.
    Exact: forward reachability over (open, score, harm)."""
    best = [0]
    states = {(False, 0, 0)}
    for _ in range(n):
        new = set()
        for op, s, d in states:
            if op:
                for right in (True, False):
                    s2, d2 = max(s - 1, 0) if right else s + 2, d + (-1 if right else 1)
                    new.add((False, 0, d2) if s2 >= CLOSE_AT else (True, s2, d2))
            else:
                s2, need = s + 1, OPEN_UP * 2 ** (max(d, 0) // 4)
                new.add((True, 0, d) if s2 >= need else (False, s2, d))
                new.add((False, max(s - 2, 0), d))
        # a state is dominated by one with the same mode and harm and a score that is better for the source
        keep = {}
        for op, s, d in new:
            if op:
                keep[(op, d, s)] = s
            else:
                keep[(op, d)] = max(keep.get((op, d), 0), s)
        states = {(k[0], v, k[1]) for k, v in keep.items() if k[1] >= -12}
        best.append(max(best[-1], max(d for _, _, d in states)))
    return best


TYPES = ["RECOVERS", "RECOVERS", "WORTHLESS", "EXPLOITER", "TURNS", "FAIR"]
ARMS = ["LEDGER", "SCAR", "TEST", "OBEY", "NO_TEST", "EGREEDY", "THOMPSON", "MAJORITY"]


def run(seed, arm, R, par, T=4000, c=.02):
    r = np.random.default_rng([seed, 200])
    K, ri = len(TYPES), np.arange(R)
    good, turn = r.random((R, K)) < .5, r.integers(T // 4, 3 * T // 4, R)
    score, op = np.zeros((R, K), int), np.ones((R, K), bool) if arm == "NO_TEST" else np.zeros((R, K), bool)
    bal, scars, est = np.zeros((R, K), int), np.zeros((R, K), int), np.full((R, K), .5)
    a, b = np.ones((R, K)), np.ones((R, K))
    wrong, cost = np.zeros(R), np.zeros(R)
    p2 = np.random.default_rng([seed, 201])
    for t in range(T):
        flip, draw, guess, u, pick = r.random((R, K)), r.random((R, K)), r.random(R) < .5, r.random(R), r.random((R, K))
        good = np.where(good, flip >= .005, flip < .005)
        if arm == "THOMPSON":
            choice, trusted = p2.beta(a, b).argmax(1), (a / (a + b)).argmax(1)
        elif arm == "EGREEDY":
            trusted = (est + pick * 1e-9).argmax(1)
            choice = np.where(u < par, pick.argmax(1), trusted)
        elif arm == "MAJORITY":
            trusted = np.full(R, -1)
        else:
            use = np.where(op, est + pick * 1e-9, -1)
            trusted = np.where(op.any(1), use.argmax(1), -1)
        q = np.empty((R, K))
        q[:, :2] = np.where(good[:, :2], .85, .25)
        q[:, 2] = .5
        q[:, 3] = np.where(trusted == 3, .1, .9)
        q[:, 4] = np.where(t < turn, .85, .25)
        q[:, 5] = .65
        right = draw < q
        if arm == "MAJORITY":
            s = right.sum(1)
            wrong += ~np.where(s == K / 2, guess, s > K / 2)
            cost += K * c
            continue
        if arm in ("THOMPSON", "EGREEDY"):
            x = right[ri, choice]
            wrong += ~x
            cost += c
            if arm == "THOMPSON":
                a, b = 1 + (a - 1) * par, 1 + (b - 1) * par
                a[ri, choice] += x
                b[ri, choice] += ~x
            else:
                est[ri, choice] += .05 * (x - est[ri, choice])
            continue
        # gate-keeping learners: use the best open source; now and then check one closed source
        rank = np.where(op, -1, pick)
        tested = np.where((u < par) & ~op.all(1) & (arm != "NO_TEST"), rank.argmax(1), -1)
        used = np.zeros((R, K), bool)
        used[ri[trusted >= 0], trusted[trusted >= 0]] = True
        acted = used.copy()
        used[ri[tested >= 0], tested[tested >= 0]] = True
        follow = trusted if arm != "OBEY" else np.where((trusted < 0) & (tested >= 0), tested, trusted)
        x = right[ri, follow]
        wrong += ~np.where(follow >= 0, x, guess)
        cost += used.sum(1) * c
        est += np.where(used, .05 * (right - est), 0)
        bal += np.where(acted, np.where(right, 1, -1), 0)
        need = need_for(bal) if arm == "LEDGER" else OPEN_UP * 2 ** np.minimum(scars, 20) if arm == "SCAR" else OPEN_UP
        score, op, closed = step_score(score, op, right, used, need)
        scars += closed
    return (wrong + cost) / T


def job(x):
    return run(*x)


def single(seed, R):
    """The dilemma of R019 with the ledger rule added."""
    return {k: r019(seed, k, R, .1, arms=["NEVER", "TEST", "SCAR", "LEDGER"])[0] for k in SOURCES}


def pmap(jobs):
    with ProcessPoolExecutor(4) as ex:
        return list(ex.map(job, jobs))


PARS = {a: [.03, .1, .3, 1.0] for a in ("LEDGER", "SCAR", "TEST", "OBEY")} | {"NO_TEST": [0.0], "EGREEDY": [.03, .1, .3], "THOMPSON": [.95, .98, .99, .995], "MAJORITY": [0]}

if __name__ == "__main__":
    if "--worst" in sys.argv:
        w = worst_case(3000)
        for n in (10, 30, 100, 300, 1000, 3000):
            print(n, "worst harm", w[n], "bound", round(4 * math.log2(n / 3 + 1) + 4, 1))
        print("bound holds everywhere:", all(w[n] <= 4 * math.log2(n / 3 + 1) + 4 for n in range(len(w))))
        (OUT / "worst_case.json").write_text(json.dumps({str(n): w[n] for n in (10, 30, 100, 300, 1000, 3000)}) + "\n")
    elif "--dev" in sys.argv:
        jobs = [(DEV, a, 150, p) for a in ARMS for p in PARS[a]]
        res, d = pmap(jobs), {}
        for (_, a, _, p), v in zip(jobs, res):
            print(a, p, round(float(v.mean()), 4))
            if a not in d or v.mean() < d[a][1]:
                d[a] = (p, float(v.mean()))
        print({k: {a: round(float(x.mean()), 4) for a, x in v.items()} for k, v in single(DEV, 300).items()})
        (OUT / "dev_r020.json").write_text(json.dumps({a: v[0] for a, v in d.items()}) + "\n")
    else:
        d = json.loads((OUT / "dev_r020.json").read_text())
        L = dict(zip(ARMS, pmap([(EVAL, a, 800, d[a]) for a in ARMS])))
        T = {f"N{i}": verdict(boot(L["LEDGER"] - L[a], 9)) for i, a in enumerate(ARMS[1:], 1)}
        S = single(EVAL, 1500)
        T["L1"] = verdict(boot(S["RECOVERS"]["LEDGER"] - S["RECOVERS"]["TEST"], 9), .01)
        T["L2"] = verdict(boot(S["EXPLOITER"]["LEDGER"] - S["EXPLOITER"]["SCAR"], 9), .005)
        T["L3"] = verdict(boot(S["RECOVERS"]["LEDGER"] - S["RECOVERS"]["SCAR"], 9))
        out = {"means": {a: round(float(v.mean()), 6) for a, v in L.items()},
               "single_source": {k: {a: round(float(x.mean()), 6) for a, x in v.items()} for k, v in S.items()}, "tests": T}
        (OUT / "results_r020.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out, indent=1))
