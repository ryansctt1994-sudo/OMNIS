#!/usr/bin/env python3
"""Pre-registered analysis for the Divine Feminine hypothesis L1 (CX-13).

L1 (Loom Registry v0.1): "Feminine symbolism is preferentially associated with
metaphysical transition functions."

This file fixes the analysis BEFORE any figure is coded, so the test cannot be
chosen after seeing the data. It holds:

  stratified_permutation(rows)  primary test: within-tradition difference in mean
                                Threshold score, feminine minus masculine, with
                                gender labels permuted inside each tradition only
  ceiling_check(rows)           the DM-1 guard: a non-discriminating coding is
                                declared INCONCLUSIVE, never counted as support
  alpha_ordinal(a, b)           Krippendorff's alpha (ordinal), two coders
  verdict(rows, ...)            applies the decision rules of the preregistration
  power(...)                    simulation used to fix the sample size

A row is a dict: {"tradition": str, "gender": "F"|"M"|"U"|"contested", "threshold": 0..3}.
Only F and M rows enter the primary contrast; U and contested are reported apart.

    python3 mythos/tools/l1_test.py --power      # print the power table
"""
import math
import random
import sys
from collections import defaultdict

SEED = 20261210
N_PERM = 10000
SESOI = 0.5          # smallest effect of interest, in score points on the 0..3 scale
CEILING = 0.90       # share of rows at >= 2 (moderate) above which coding is non-discriminating
MIN_ALPHA = 0.667    # Krippendorff's alpha required before the primary test is read


def _strata(rows):
    s = defaultdict(list)
    for r in rows:
        if r["gender"] in ("F", "M"):
            s[r["tradition"]].append(r)
    # a tradition counts only if it contributes both genders
    return {t: g for t, g in s.items() if {"F", "M"} <= {r["gender"] for r in g}}


def _stat(strata, labels=None):
    """Mean over traditions of (mean F - mean M); each tradition weighs equally."""
    diffs = []
    for t, g in strata.items():
        lab = labels[t] if labels else [r["gender"] for r in g]
        f = [r["threshold"] for r, l in zip(g, lab) if l == "F"]
        m = [r["threshold"] for r, l in zip(g, lab) if l == "M"]
        diffs.append(sum(f) / len(f) - sum(m) / len(m))
    return sum(diffs) / len(diffs)


def stratified_permutation(rows, n_perm=N_PERM, seed=SEED):
    strata = _strata(rows)
    if len(strata) < 2:
        raise ValueError("need at least two traditions with both F and M figures")
    obs = _stat(strata)
    rng = random.Random(seed)
    ge = 0
    null = []
    for _ in range(n_perm):
        labels = {}
        for t, g in strata.items():
            lab = [r["gender"] for r in g]
            rng.shuffle(lab)
            labels[t] = lab
        v = _stat(strata, labels)
        null.append(v)
        ge += v >= obs - 1e-12
    null.sort()
    # one-sided p (L1 predicts F > M), with the +1 correction
    p = (ge + 1) / (n_perm + 1)
    return {"estimate": obs, "p_one_sided": p, "traditions": len(strata),
            "null_95": null[int(0.95 * n_perm)]}


def bootstrap_ci(rows, n_boot=4000, seed=SEED):
    """95% CI for the estimate, resampling figures within each tradition and gender."""
    strata = _strata(rows)
    rng = random.Random(seed + 1)
    est = []
    for _ in range(n_boot):
        s2 = {}
        for t, g in strata.items():
            f = [r for r in g if r["gender"] == "F"]
            m = [r for r in g if r["gender"] == "M"]
            s2[t] = [rng.choice(f) for _ in f] + [rng.choice(m) for _ in m]
        est.append(_stat(s2))
    est.sort()
    return est[int(0.025 * n_boot)], est[int(0.975 * n_boot) - 1]


def ceiling_check(rows):
    scored = [r["threshold"] for r in rows]
    share = sum(v >= 2 for v in scored) / len(scored)
    return {"share_at_least_moderate": share, "discriminating": share <= CEILING}


def alpha_ordinal(a, b, k=4):
    """Krippendorff's alpha, ordinal metric, two coders, no missing values."""
    assert len(a) == len(b) and a
    n = defaultdict(int)  # value frequencies over all pairable values
    for x in a + b:
        n[x] += 1
    N = len(a) + len(b)

    def delta(c, d):
        if c == d:
            return 0.0
        lo, hi = min(c, d), max(c, d)
        s = sum(n[g] for g in range(lo, hi + 1)) - (n[lo] + n[hi]) / 2
        return s * s

    d_o = sum(2 * delta(x, y) for x, y in zip(a, b)) / N
    d_e = sum(n[c] * n[d] * delta(c, d) for c in range(k) for d in range(k)) / (N * (N - 1))
    return 1.0 if d_e == 0 else 1 - d_o / d_e


def verdict(rows, coder_alpha):
    """Decision rules, in the order the preregistration fixes them."""
    if coder_alpha < MIN_ALPHA:
        return "INCONCLUSIVE: coders disagree (alpha below %.3f); fix the schema, do not read the test" % MIN_ALPHA
    cc = ceiling_check(rows)
    if not cc["discriminating"]:
        return "INCONCLUSIVE: non-discriminating coding (%.0f%% at moderate or above), the DM-1 failure" % (100 * cc["share_at_least_moderate"])
    res = stratified_permutation(rows)
    lo, hi = bootstrap_ci(rows)
    if res["p_one_sided"] < 0.05 and lo > 0:
        return "SUPPORTED: feminine figures score higher on Threshold within traditions (est %.2f, 95%% CI %.2f to %.2f)" % (res["estimate"], lo, hi)
    if hi < SESOI:
        return "NOT SUPPORTED: any feminine preference is smaller than %.1f points (95%% CI %.2f to %.2f)" % (SESOI, lo, hi)
    return "UNDETERMINED: the interval (%.2f to %.2f) admits both no effect and an effect of interest; more figures needed" % (lo, hi)


def _simulate(traditions, per_gender, shift, rng, base=(0.15, 0.30, 0.35, 0.20)):
    """Ordinal 0..3 scores; feminine scores shifted up by `shift` points on a latent scale."""
    cut = []
    acc = 0
    for p in base[:-1]:
        acc += p
        cut.append(math.log(acc / (1 - acc)))  # logistic cutpoints

    def draw(s):
        z = rng.random()
        latent = math.log(z / (1 - z)) + s
        return sum(latent > c for c in cut)

    rows = []
    for t in range(traditions):
        for g, s in (("F", shift), ("M", 0.0)):
            for _ in range(per_gender):
                rows.append({"tradition": f"T{t}", "gender": g, "threshold": draw(s)})
    return rows


def power(traditions, per_gender, shift, sims=400, n_perm=400, seed=SEED):
    rng = random.Random(seed)
    hits = 0
    for i in range(sims):
        rows = _simulate(traditions, per_gender, shift, rng)
        hits += stratified_permutation(rows, n_perm=n_perm, seed=seed + i)["p_one_sided"] < 0.05
    return hits / sims


if __name__ == "__main__":
    if "--power" in sys.argv:
        print("traditions per_gender | latent shift 0.0 (false positives), 0.8, 1.2 ->  power")
        for t, n in [(4, 3), (6, 4), (8, 4), (8, 5), (10, 5)]:
            row = [power(t, n, s) for s in (0.0, 0.8, 1.2)]
            print(f"{t:10d} {n:10d} | " + "  ".join(f"{v:.2f}" for v in row), flush=True)
