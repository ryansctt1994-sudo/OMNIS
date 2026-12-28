#!/usr/bin/env python3
"""NOESIS expedition 001 (exploratory, not pre-registered): can company reopen a closed ear?

Groups of five face the same changing source as R012 VARYING. In each round every member may
overhear, with probability p, the signals one random other member bought. Overhearing is free
and is used only to update the estimate of the source.
"""
import json
import sys

import numpy as np

import sapientia_r012_r015 as m


def run(p, listeners, G=80, N=5, rounds=2000, seed=20280331):
    rng = np.random.default_rng([seed, 1])
    S = G * N
    idx = np.arange(S)
    a, b = np.full(S, 1.4), np.full(S, 0.6)
    steady = np.zeros(S, bool)
    for j in range(listeners):
        steady[j::N] = True
    loss = np.zeros(S)
    silent = 0.0
    qg = np.full(G, 0.7)
    for t in range(rounds):
        if t % 50 == 0:
            qg = rng.choice([0.5, 0.6, 0.7, 0.8, 0.9], G)
        q = np.repeat(qg, N)
        lead = np.cumsum(np.where(rng.random((S, m.CAP)) < q[:, None], 1, -1), 1)
        tie, hear, who = rng.random(S) < 0.5, rng.random(S), rng.integers(1, N, S)
        k = np.where(steady, 3, m.kstar(a / (a + b)))
        hit = np.abs(lead) >= np.maximum(k, 1)[:, None]
        f = np.where(hit.any(1), hit.argmax(1), m.CAP - 1)
        used = np.where(k > 0, f + 1, 0)
        fin = np.where(k > 0, lead[idx, f], 0)
        loss += np.where(fin == 0, tie, fin < 0) + m.COST * used
        silent += (k == 0)[~steady].mean() / rounds
        right = (used + fin) / 2
        other = (idx // N) * N + (idx % N + who) % N
        h = hear < p
        u2, r2 = used + h * used[other], right + h * right[other]
        d = 0.98 ** u2
        a, b = a * d + r2, b * d + u2 - r2
    loss /= rounds
    g = loss[~steady].reshape(G, -1).mean(1)
    out = {"p": p, "steady_listeners": listeners, "loss_learners": round(float(g.mean()), 4), "se": round(float(g.std(ddof=1) / np.sqrt(G)), 4), "share_of_rounds_silent": round(float(silent), 3)}
    if listeners:
        out["loss_steady"] = round(float(loss[steady].mean()), 4)
    return out


if __name__ == "__main__":
    rows = [run(p, L) for L in (0, 1) for p in (0.0, 0.05, 0.2, 1.0)]
    for r in rows:
        print(r)
    if "--write" in sys.argv:
        (m.OUT.parent.parent / "noesis" / "closed_ears.json").write_text(json.dumps(rows, indent=1) + "\n")
