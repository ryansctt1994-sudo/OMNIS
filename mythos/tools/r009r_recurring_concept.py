#!/usr/bin/env python3
"""R009R: dual-timescale memory for recurring concepts.

Implements the protocol committed in research/experiments/R009R/PREREG.md
(including its addendum). Parameters are fixed here and must not be changed
after a run; any change is a new pre-registration.

Usage:
    python3 tools/r009r_recurring_concept.py            # writes research/experiments/R009R/
    python3 tools/r009r_recurring_concept.py --check    # small determinism check, no files written

The historical R009 numbers are not reproduced. The predictor names
ORIGINAL, RECENT and DUAL are operational labels for the definitions below.
"""

import argparse
import hashlib
import json
import os

import numpy as np

K = 20            # recurring concepts
T = 2000          # horizon
BURN = 200        # steps excluded from scoring
SEEDS = 500       # replicate environments per condition
BASE = 20261227   # base seed
ALPHA = 0.2       # RECENT exponential weight
PRIOR = 0.5       # pseudo-count prior mean
BOOT = 10000      # bootstrap resamples
MIN_EFFECT = -0.005

# Condition indices are fixed by the pre-registration addendum.
CONDITIONS = [
    {"index": 0, "name": "drift_0.15", "sigma": 0.15, "w": 0.5, "role": "primary"},
    {"index": 1, "name": "stationary", "sigma": 0.0, "w": 0.5, "role": "control"},
    {"index": 2, "name": "drift_0.02", "sigma": 0.02, "w": 0.5, "role": "exploratory"},
    {"index": 3, "name": "drift_0.05", "sigma": 0.05, "w": 0.5, "role": "exploratory"},
    {"index": 4, "name": "drift_0.15_w0.25", "sigma": 0.15, "w": 0.25, "role": "exploratory"},
    {"index": 5, "name": "drift_0.15_w0.75", "sigma": 0.15, "w": 0.75, "role": "exploratory"},
]


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def run_condition(cond, seeds=SEEDS, horizon=T, burn=BURN, k_concepts=K):
    """Simulate one condition. Returns per-seed mean Brier loss for each predictor."""
    rng = np.random.default_rng([BASE, cond["index"]])
    sigma, w = cond["sigma"], cond["w"]

    theta = rng.normal(0.0, 1.0, size=(seeds, k_concepts))   # addendum item 1
    n = np.zeros((seeds, k_concepts))
    k = np.zeros((seeds, k_concepts))
    ew = np.full((seeds, k_concepts), 0.5)
    gn = np.zeros(seeds)
    gk = np.zeros(seeds)
    rows = np.arange(seeds)

    names = ["original", "recent", "dual", "global", "oracle"]
    sums = {name: np.zeros(seeds) for name in names}
    scored = 0

    for t in range(horizon):
        # (a) drift, skipped when sigma == 0
        if sigma > 0:
            theta = theta + sigma * rng.normal(size=(seeds, k_concepts))
        # (b) concept draw
        c = rng.integers(0, k_concepts, size=seeds)
        # (c) outcome
        p_true = sigmoid(theta[rows, c])
        y = (rng.random(seeds) < p_true).astype(float)

        nc = n[rows, c]
        kc = k[rows, c]
        ec = ew[rows, c]
        preds = {
            "original": (kc + PRIOR) / (nc + 1.0),
            "recent": ec,
            "dual": w * ((kc + PRIOR) / (nc + 1.0)) + (1.0 - w) * ec,
            "global": (gk + PRIOR) / (gn + 1.0),
            "oracle": p_true,
        }
        if t >= burn:
            for name in names:
                sums[name] += (preds[name] - y) ** 2
            scored += 1

        # update after the outcome is revealed
        n[rows, c] = nc + 1.0
        k[rows, c] = kc + y
        ew[rows, c] = ec + ALPHA * (y - ec)
        gn += 1.0
        gk += y

    per_seed = {name: sums[name] / scored for name in names}
    return per_seed


def paired_summary(diff, rng_seed_pair):
    """Mean paired difference with a 95% bootstrap CI over seeds."""
    rng = np.random.default_rng(rng_seed_pair)
    idx = rng.integers(0, diff.shape[0], size=(BOOT, diff.shape[0]))
    boot_means = diff[idx].mean(axis=1)
    lo, hi = np.percentile(boot_means, [2.5, 97.5])
    return {
        "mean": float(diff.mean()),
        "ci95": [float(lo), float(hi)],
        "share_seeds_negative": float((diff < 0).mean()),
    }


def _round_summary(s):
    return {
        "mean": round(s["mean"], 6),
        "ci95": [round(s["ci95"][0], 6), round(s["ci95"][1], 6)],
        "share_seeds_negative": round(s["share_seeds_negative"], 6),
    }


def analyse(cond):
    per = run_condition(cond)
    means = {name: float(v.mean()) for name, v in per.items()}
    d_dual = per["dual"] - per["original"]
    d_recent = per["recent"] - per["original"]
    d_global = per["global"] - per["original"]
    boot_seed = [BASE, 999, cond["index"]]
    result = {
        "condition": cond["name"],
        "index": cond["index"],
        "role": cond["role"],
        "sigma": cond["sigma"],
        "dual_weight": cond["w"],
        "mean_brier": {k_: round(v, 6) for k_, v in means.items()},
        "dual_minus_original": _round_summary(paired_summary(d_dual, boot_seed)),
        "recent_minus_original": _round_summary(paired_summary(d_recent, boot_seed)),
        "global_minus_original": _round_summary(paired_summary(d_global, boot_seed)),
    }
    dual = result["dual_minus_original"]
    result["h1_success"] = bool(dual["ci95"][1] < 0 and dual["mean"] <= MIN_EFFECT)
    result["h2_direction_supported"] = bool(dual["mean"] >= 0)
    return result


def run_all():
    return [analyse(c) for c in CONDITIONS]


def write_outputs(results, outdir):
    os.makedirs(outdir, exist_ok=True)
    payload = {
        "experiment": "R009R",
        "protocol": "research/experiments/R009R/PREREG.md",
        "parameters": {"K": K, "T": T, "burn_in": BURN, "seeds": SEEDS, "base_seed": BASE,
                       "alpha": ALPHA, "prior": PRIOR, "bootstrap": BOOT, "min_effect": MIN_EFFECT},
        "conditions": results,
    }
    path = os.path.join(outdir, "results.json")
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()

    lines = [
        "| condition | role | σ | w | Brier original | Brier recent | Brier dual | Brier global | dual − original (mean) | 95% CI | seeds dual better | H1 | H2 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---|",
    ]
    for r in results:
        mb = r["mean_brier"]
        d = r["dual_minus_original"]
        lines.append(
            f"| {r['condition']} | {r['role']} | {r['sigma']} | {r['dual_weight']} | "
            f"{mb['original']:.6f} | {mb['recent']:.6f} | {mb['dual']:.6f} | {mb['global']:.6f} | "
            f"{d['mean']:+.6f} | [{d['ci95'][0]:+.6f}, {d['ci95'][1]:+.6f}] | "
            f"{d['share_seeds_negative']:.3f} | {'supported' if r['h1_success'] else 'not met'} | "
            f"{'supported' if r['h2_direction_supported'] else 'not supported'} |"
        )
    lines.append("")
    lines.append(f"Oracle (reference only), mean Brier per condition: " +
                 ", ".join(f"{r['condition']} {r['mean_brier']['oracle']:.6f}" for r in results))
    lines.append("")
    lines.append(f"results.json sha256: {digest}")
    with open(os.path.join(outdir, "results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return digest


def check_determinism():
    """Small deterministic check: same inputs give identical outputs; scores are valid probabilities."""
    cond = CONDITIONS[0]
    a = run_condition(cond, seeds=8, horizon=300, burn=30)
    b = run_condition(cond, seeds=8, horizon=300, burn=30)
    for name in a:
        assert np.array_equal(a[name], b[name]), name
        assert np.all(a[name] >= 0) and np.all(a[name] <= 1), name
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description="R009R dual-timescale memory experiment")
    parser.add_argument("--check", action="store_true", help="determinism check only, write nothing")
    parser.add_argument("--outdir", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "research", "experiments", "R009R"))
    args = parser.parse_args(argv)
    if args.check:
        print("determinism check:", "ok" if check_determinism() else "failed")
        return 0
    results = run_all()
    digest = write_outputs(results, args.outdir)
    print("wrote", os.path.normpath(args.outdir), "sha256", digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
