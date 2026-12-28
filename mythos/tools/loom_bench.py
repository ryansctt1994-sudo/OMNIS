#!/usr/bin/env python3
"""LEX CREATIONIS Bench 1: random Boolean networks across the edge of chaos.

SL-001 hypothesis H-B, the Loom Principle, says organisation peaks at an
intermediate degree of constraint. Kauffman's random Boolean networks (1969)
are the oldest model of that claim. Each of N genes reads K others and applies
a random rule, which outputs 1 with probability p (the bias). The expected
number of genes one flipped gene disturbs in a single step is

    lambda = 2 p (1 - p) K        (Derrida and Pomeau 1986)

Below lambda = 1 disturbances die out (ordered, frozen). Above it they spread
(chaotic). This bench sweeps lambda and measures, rather than assumes:

  derrida     one-step spread of a single flip (calibration against lambda)
  damage      how much of the network a single flip has changed 100 steps on,
              on average and in the runs where the change survived
  frozen      share of genes that no longer change once the network settles
  coordination  N<I>: N times the mean mutual information between one gene
              now and another gene one step later, minus the same quantity for
              runs paired at random (the chance level)
  attractors  for small N, every state is followed to its cycle, so attractors
              are counted exactly and compared with the count that 100 random
              starts find

The prediction is fixed in PREDICTION below and written into the output
before any number is computed. Run:

    python3 tools/loom_bench.py --json kb/sources/loom_bench.json
"""
import argparse
import json
import math
import sys
import time

import numpy as np

PREDICTION = {
    "written": "2026-12-09, before the reference run",
    "coordination": ("If the Loom Principle holds in this model, coordination (N<I> above chance) peaks at an "
                     "intermediate sensitivity, with the peak between lambda 0.7 and 1.6. Ribeiro et al. report a "
                     "finite-size peak near lambda 1, slightly on the disordered side. The frozen share falls and "
                     "late damage rises as lambda grows, each without a peak."),
    "fails_if": "coordination rises or falls steadily with lambda, or peaks outside 0.7 to 1.6",
    "attractors": ("At K = 2, the exact number of attractors exceeds the number that 100 random starts find, by more "
                   "as N grows, and the mean count exceeds the median."),
}

SOURCES = [
    {"cite": "Kauffman 1969, J. Theor. Biol. 22: 437", "v": "V2",
     "url": "https://doi.org/10.1016/0022-5193(69)90015-0", "use": "the model"},
    {"cite": "Derrida and Pomeau 1986, Europhys. Lett. 1: 45", "v": "V2",
     "url": "https://doi.org/10.1209/0295-5075/1/2/001", "use": "lambda = 2p(1-p)K and the annealed damage map"},
    {"cite": "Ribeiro, Kauffman, Lloyd-Price, Samuelsson, Socolar 2008, Phys. Rev. E 77: 011901", "v": "V3",
     "url": "https://arxiv.org/abs/0707.3642",
     "use": "abstract read: pairwise mutual information peaks near critical, slightly disordered for finite N"},
    {"cite": "Bilke and Sjunnesson 2001, Phys. Rev. E 65: 016129", "v": "V3",
     "url": "https://arxiv.org/abs/cond-mat/0107035",
     "use": "abstract read: full enumeration to N = 32; limit cycles grow linearly with N, not as sqrt(N)"},
    {"cite": "Samuelsson and Troein 2003, Phys. Rev. Lett. 90: 098701", "v": "V3",
     "url": "https://arxiv.org/abs/cond-mat/0211020",
     "use": "abstract read: proof that the mean number of attractors grows faster than any power of N"},
    {"cite": "Mitchell, Hraber, Crutchfield 1993, Complex Systems 7: 89", "v": "V3",
     "url": "https://arxiv.org/abs/adap-org/9303003",
     "use": "abstract read: evolved cellular automata did not cluster at the 'edge of chaos'"},
]


def lam(k, p):
    """Expected one-step spread of a single flip."""
    return 2 * p * (1 - p) * k


def bias_for(lmb, k):
    """The bias p <= 1/2 that gives sensitivity lmb at K inputs."""
    x = 2 * lmb / k
    if x > 1:
        raise ValueError(f"lambda {lmb} is out of reach with K = {k}")
    return (1 - math.sqrt(1 - x)) / 2


def annealed_damage(k, p, steps=4000):
    """Fixed point of d -> 2p(1-p)(1 - (1-d)^K): the share a flip disturbs in a large random network."""
    d = 0.5
    for _ in range(steps):
        d = 2 * p * (1 - p) * (1 - (1 - d) ** k)
    return d if d > 1e-6 else 0.0


def make_net(n, k, p, rng):
    """Each gene reads k distinct genes (itself allowed) through a random rule of bias p."""
    inputs = np.array([rng.choice(n, size=k, replace=False) for _ in range(n)])
    tables = (rng.random((n, 1 << k)) < p).astype(np.uint8)
    return inputs, tables


def step(X, net):
    """Synchronous update of every row of X (runs x genes, values 0/1)."""
    inputs, tables = net
    k = inputs.shape[1]
    idx = (X[:, inputs].astype(np.int64) << np.arange(k)).sum(axis=2)
    return tables[np.arange(X.shape[1]), idx]


def random_states(runs, n, rng):
    return rng.integers(0, 2, size=(runs, n), dtype=np.uint8)


def flip_one(X, rng):
    Y = X.copy()
    Y[np.arange(len(Y)), rng.integers(0, X.shape[1], size=len(Y))] ^= 1
    return Y


def derrida(net, rng, samples=400):
    """Mean number of genes that differ one step after a single flip."""
    X = random_states(samples, len(net[0]), rng)
    return float((step(X, net) != step(flip_one(X, rng), net)).sum(axis=1).mean())


def damage(net, rng, runs=100, t=100):
    """Share of genes that differ t steps after a single flip, and share of runs where any difference survives."""
    X = random_states(runs, len(net[0]), rng)
    Y = flip_one(X, rng)
    for _ in range(t):
        X, Y = step(X, net), step(Y, net)
    d = (X != Y).mean(axis=1)
    return float(d.mean()), float((d > 0).mean())


def pair_mi(A, B):
    """Mean over ordered pairs i != j of I(A_i; B_j) in bits, from samples in rows."""
    m, n = A.shape
    A = A.astype(np.float64)
    B = B.astype(np.float64)
    n11 = A.T @ B
    a1 = A.sum(axis=0)[:, None]
    b1 = B.sum(axis=0)[None, :]
    cells = [(m - a1 - b1 + n11, m - a1, m - b1), (b1 - n11, m - a1, b1),
             (a1 - n11, a1, m - b1), (n11, a1, b1)]
    total = np.zeros((n, n))
    for c, pa, pb in cells:
        with np.errstate(divide="ignore", invalid="ignore"):
            term = np.where(c > 0, c / m * np.log2(c * m / (pa * pb)), 0.0)
        total += term
    np.fill_diagonal(total, 0.0)
    return float(total.sum() / (n * (n - 1)))


def dynamics(net, rng, runs=100, transient=300, window=40):
    """Frozen share and coordination N<I> (measured, chance level) after the transient."""
    n = len(net[0])
    X = random_states(runs, n, rng)
    for _ in range(transient):
        X = step(X, net)
    S = np.empty((window, runs, n), dtype=np.uint8)
    for t in range(window):
        S[t] = X
        X = step(X, net)
    frozen = float((S == S[0]).all(axis=0).mean())
    A = S[:-1].reshape(-1, n)
    B = S[1:].reshape(-1, n)
    Bnull = S[1:][:, rng.permutation(runs)].reshape(-1, n)
    return frozen, n * pair_mi(A, B), n * pair_mi(A, Bnull)


def successors(net):
    """The successor of every one of the 2^N states, as integers."""
    n = len(net[0])
    states = np.arange(1 << n, dtype=np.int64)
    bits = ((states[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    return (step(bits, net).astype(np.int64) << np.arange(n)).sum(axis=1)


def attractors(succ):
    """Exact attractors of a map on 0..M-1: cycle lengths, basin sizes, and each state's attractor."""
    M = len(succ)
    f = succ.copy()
    for _ in range(max(1, math.ceil(math.log2(M))) + 1):
        f = f[f]                       # f = succ applied at least M times: every state lands on its cycle
    label = np.full(M, -1, dtype=np.int64)
    lengths = []
    for s in np.unique(f):
        if label[s] >= 0:
            continue
        a, x, L = len(lengths), s, 0
        while label[x] < 0:
            label[x] = a
            x = succ[x]
            L += 1
        lengths.append(L)
    of = label[f]
    return lengths, np.bincount(of, minlength=len(lengths)), of


def sampled_count(of, rng, starts=100):
    """Attractors found by following `starts` random states, as Kauffman counted them."""
    return len(set(of[rng.integers(0, len(of), size=starts)].tolist()))


def sweep_point(k, p, nets, n, rng, runs=100):
    rows = []
    for _ in range(nets):
        net = make_net(n, k, p, rng)
        fr, mi, null = dynamics(net, rng, runs=runs)
        dm, alive = damage(net, rng, runs=runs)
        rows.append((derrida(net, rng), dm, alive, fr, mi, null))
    a = np.array(rows)
    mean = a.mean(axis=0)
    se = a.std(axis=0, ddof=1) / math.sqrt(nets) if nets > 1 else np.zeros(a.shape[1])
    mean, se = [float(x) for x in mean], [float(x) for x in se]
    return {"k": k, "p": round(p, 4), "lambda": round(lam(k, p), 3),
            "derrida": round(mean[0], 3), "derrida_se": round(se[0], 3),
            "damage": round(mean[1], 4), "damage_se": round(se[1], 4), "damage_alive": round(mean[2], 3),
            "damage_if_alive": round(mean[1] / mean[2], 4) if mean[2] else 0.0,
            "damage_annealed": round(annealed_damage(k, p), 4),
            "frozen": round(mean[3], 4), "frozen_se": round(se[3], 4),
            "coord": round(mean[4] - mean[5], 4), "coord_se": round(float(np.std(a[:, 4] - a[:, 5], ddof=1) / math.sqrt(nets)) if nets > 1 else 0.0, 4),
            "coord_raw": round(mean[4], 4), "coord_null": round(mean[5], 4)}


def attractor_point(n, k, p, nets, rng, starts=100):
    exact, found, lens, small = [], [], [], 0
    for _ in range(nets):
        lengths, basins, of = attractors(successors(make_net(n, k, p, rng)))
        exact.append(len(lengths))
        found.append(sampled_count(of, rng, starts))
        lens.extend(lengths)
        small += int((basins < (1 << n) / starts).sum())
    exact, found = np.array(exact), np.array(found)
    return {"n": n, "k": k, "nets": nets, "starts": starts,
            "exact_mean": round(float(exact.mean()), 2), "exact_median": float(np.median(exact)),
            "exact_max": int(exact.max()), "found_mean": round(float(found.mean()), 2),
            "missed_share": round(float(1 - found.sum() / exact.sum()), 3),
            "small_basin_share": round(small / exact.sum(), 3),
            "cycle_len_mean": round(float(np.mean(lens)), 2), "sqrt_n": round(math.sqrt(n), 2)}


def peak(points, key="coord"):
    """The highest point, and the span of points that reach within its standard error."""
    best = max(points, key=lambda r: r[key])
    near = [r["lambda"] for r in points if r[key] >= best[key] - best[key + "_se"]]
    return {"lambda": best["lambda"], "value": best[key], "se": best[key + "_se"], "band": [min(near), max(near)]}


def reference(seed=369, n=100, nets=16, k_sweep=4, quick=False):
    rng = np.random.default_rng(seed)
    if quick:
        n, nets = 48, 4
    grid = [round(0.1 * i, 1) for i in range(1, 21)] if not quick else [0.4, 0.8, 1.0, 1.2, 1.6, 2.0]
    t0 = time.time()
    bias = [sweep_point(k_sweep, bias_for(x, k_sweep), nets, n, rng) for x in grid]
    by_k = [sweep_point(k, 0.5, nets, n, rng) for k in (1, 2, 3, 4, 5)]
    sizes = [(8, 200), (10, 200), (12, 200), (14, 100), (16, 50)] if not quick else [(8, 40), (10, 30), (12, 20)]
    atts = [attractor_point(s, 2, 0.5, m, rng) for s, m in sizes]
    pk = peak(bias)
    lo, hi = 0.7, 1.6
    monotone = all(bias[i]["frozen"] >= bias[i + 1]["frozen"] - 0.02 for i in range(len(bias) - 1))
    verdict = {
        "coordination_peak": pk,
        "peak_inside_band": bool(lo <= pk["lambda"] <= hi),
        "peak_is_interior": bool(bias[0]["coord"] < pk["value"] > bias[-1]["coord"]),
        "frozen_falls": bool(monotone),
        "derrida_max_error": round(float(max(abs(r["derrida"] - r["lambda"]) for r in bias + by_k)), 3),
        "attractors_undercounted": bool(all(a["found_mean"] < a["exact_mean"] for a in atts)),
        "missed_grows": bool(all(atts[i]["missed_share"] <= atts[i + 1]["missed_share"] for i in range(len(atts) - 1))),
        "mean_exceeds_median": bool(all(a["exact_mean"] > a["exact_median"] for a in atts)),
    }
    return {"bench": "LEX CREATIONIS Bench 1", "seed": seed, "n": n, "nets_per_point": nets,
            "k_for_bias_sweep": k_sweep, "prediction": PREDICTION, "sources": SOURCES,
            "bias_sweep": bias, "k_sweep": by_k, "attractors": atts, "verdict": verdict,
            "seconds": round(time.time() - t0, 1)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", help="write the reference run to this path")
    ap.add_argument("--seed", type=int, default=369)
    ap.add_argument("--quick", action="store_true", help="small run, for checking the code")
    a = ap.parse_args(argv)
    out = reference(seed=a.seed, quick=a.quick)
    print(f"{'lambda':>6} {'derrida':>7} {'frozen':>7} {'damage':>7} {'annealed':>8} {'coord':>7} {'null':>6}")
    for r in out["bias_sweep"] + [dict(r, sep=1) for r in out["k_sweep"]]:
        tag = f"  K={r['k']} p=.5" if "sep" in r else ""
        print(f"{r['lambda']:6.2f} {r['derrida']:7.3f} {r['frozen']:7.3f} {r['damage']:7.4f} {r['damage_annealed']:8.4f} {r['coord']:7.4f} {r['coord_null']:6.4f}{tag}")
    print()
    for r in out["attractors"]:
        print(f"N={r['n']:2d}  exact mean {r['exact_mean']:6.2f}  median {r['exact_median']:4.1f}  max {r['exact_max']:3d}  "
              f"found by {r['starts']} starts {r['found_mean']:5.2f}  missed {r['missed_share']:.3f}  sqrt N {r['sqrt_n']}")
    print()
    print(json.dumps(out["verdict"]), f"({out['seconds']} s)")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
