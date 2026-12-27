#!/usr/bin/env python3
"""R011B: recalibrated PHRONESIS (research/experiments/R011/PREREG_ADDENDUM_B.md).

Steps, in order:
1. Exploratory extended dev-seed grid (BASE_DEV, 300 worlds per environment), 60 settings.
2. Pre-specified selection: lowest mean over six environments of (PH − A2) on metric M; ties to the
   lexicographically smallest (m, k, u). Written to dev_selected_B.json before step 3.
3. Confirmatory run of the selected setting on fresh seeds (BASE_B = 20270201, 500 worlds), with the
   four primary tests P1–P4 exactly as in R011 §4, and a determinism check.

Reuses the R011 world generator and selector from tools/r011_phronesis.py without modifying it.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r011_phronesis as R  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "R011" / "B"
BASE_B = 20270201
GRID_M = [0.0005, 0.001, 0.0025, 0.005, 0.01]
GRID_U = [0.0005, 0.001, 0.0025, 0.005]
GRID_K = [5, 10, 20]
LO_Q = (1.0 - R.BOOT_LEVEL) / 2.0


def bootstrap(d, base):
    rng = np.random.default_rng([base, 998])
    idx = rng.integers(0, d.shape[0], size=(R.BOOT_RESAMPLES, d.shape[0]))
    means = d[idx].mean(axis=1)
    lo, hi = np.quantile(means, [LO_Q, 1.0 - LO_Q])
    return {"mean": float(np.mean(d)), "lo": float(lo), "hi": float(hi)}


def dev_grid():
    worlds = [R.make_world(e, R.BASE_DEV, R.S_DEV) for e in range(len(R.ENVS))]
    rows = []
    for m, k, u in itertools.product(GRID_M, GRID_K, GRID_U):
        diff, phm = {}, {}
        for e, env in enumerate(R.ENVS):
            C, Y, P = worlds[e]
            out = R.run_world(C, Y, P, m=m, k=k, u=u)
            diff[env] = float(np.mean(out["M"]["PH"] - out["M"]["A2"]))
            phm[env] = float(np.mean(out["M"]["PH"]))
        rows.append({"m": m, "k": k, "u": u, "mean_diff": float(np.mean(list(diff.values()))),
                     "diff": diff, "ph_mean": phm})
    ranked = sorted(rows, key=lambda r: (r["mean_diff"], r["m"], r["k"], r["u"]))
    return rows, ranked[0]


def write_dev(rows, chosen):
    OUT.mkdir(parents=True, exist_ok=True)
    lines = ["# R011B — Extended dev-seed grid (exploratory; BASE_DEV 20261228, 300 worlds per environment)", "",
             "Selection rule (PREREG_ADDENDUM_B §2b): lowest mean over six environments of (PH − A2), metric M. "
             "Only the chosen setting has confirmatory status (R011B run on BASE_B).", "",
             "| m | k | u | mean over envs (PH − A2) | " + " | ".join(f"{e} (PH − A2)" for e in R.ENVS) + " |",
             "|---:|---:|---:|---:|" + "---:|" * len(R.ENVS)]
    for r in sorted(rows, key=lambda r: (r["mean_diff"], r["m"], r["k"], r["u"])):
        lines.append(f"| {r['m']} | {r['k']} | {r['u']} | {r['mean_diff']:+.6f} | "
                     + " | ".join(f"{r['diff'][e]:+.6f}" for e in R.ENVS) + " |")
    lines += ["", f"Chosen: m = {chosen['m']}, k = {chosen['k']}, u = {chosen['u']}."]
    (OUT / "dev_grid_B.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "dev_selected_B.json").write_text(
        json.dumps({"m": chosen["m"], "k": chosen["k"], "u": chosen["u"], "mean_diff_dev": chosen["mean_diff"],
                    "rule": "lowest mean over six environments of (PH - A2) on dev seeds; ties lexicographic (m,k,u)"},
                   indent=2, sort_keys=True) + "\n", encoding="utf-8")


def confirm(settings):
    per_env = {}
    for e, env in enumerate(R.ENVS):
        C, Y, P = R.make_world(e, BASE_B, R.S_CONF)
        per_env[env] = R.run_world(C, Y, P, **settings)
    Mv = {env: per_env[env]["M"] for env in R.ENVS}
    tests = {
        "P1_E0_PH_minus_A2": (Mv["E0_stationary"]["PH"] - Mv["E0_stationary"]["A2"], 0.0),
        "P2_E1_PH_minus_bestsimple": (Mv["E1_drift"]["PH"] - np.minimum(Mv["E1_drift"]["H"], Mv["E1_drift"]["R"]), 0.001),
        "P3_E2_PH_minus_A2": (Mv["E2_abrupt"]["PH"] - Mv["E2_abrupt"]["A2"], 0.0),
        "P4_pooled_PH_minus_A4": (np.mean([Mv[env]["PH"] - Mv[env]["A4"] for env in R.ENVS], axis=0), 0.0),
    }
    verdicts = {}
    for name, (d, margin) in tests.items():
        b = bootstrap(d, BASE_B)
        verdicts[name] = {**b, "margin": margin, "supported": bool(b["hi"] < margin)}
    pairwise = {}
    for env in R.ENVS:
        rows = []
        for a_, b_ in itertools.combinations(R.PREDICTORS, 2):
            bs = bootstrap(Mv[env][a_] - Mv[env][b_], BASE_B)
            who = a_ if bs["hi"] < 0 else (b_ if bs["lo"] > 0 else "tie (CI includes 0)")
            rows.append({"A": a_, "B": b_, **bs, "lower_loss": who})
        pairwise[env] = rows
    simple_vs_ph = {env: bootstrap(np.min(np.stack([Mv[env][x] for x in R.POOL]), axis=0) - Mv[env]["PH"], BASE_B)
                    for env in R.ENVS}
    diagnostics = {}
    for env in R.ENVS:
        pe = per_env[env]
        diagnostics[env] = {
            "PH_label_fraction": {R.POOL[i]: round(float(np.mean(pe["label_frac"][i])), 6) for i in range(4)},
            "PH_uncertain_fraction": round(float(np.mean(pe["uncertain_frac"])), 6),
            "PH_switches_per_world": round(float(np.mean(pe["switches_ph"])), 6),
            "C_switches_per_world": round(float(np.mean(pe["switches_c"])), 6),
            "PH_mean_regret_vs_block_best": round(float(np.mean(pe["regret"])), 6),
            "PH_misclassified_block_fraction": round(float(np.mean(pe["misclassified_blocks"])), 6),
        }
    return {
        "experiment": "R011B",
        "addendum": "research/experiments/R011/PREREG_ADDENDUM_B.md",
        "seeds": {"confirmatory_base": BASE_B, "worlds_per_env": R.S_CONF},
        "settings": settings,
        "verdicts": verdicts,
        "environments": {env: {"mean_M": {nm: round(float(np.mean(Mv[env][nm])), 6) for nm in R.PREDICTORS},
                               "mean_brier": {nm: round(float(np.mean(per_env[env]["means"][nm])), 6)
                                              for nm in R.PREDICTORS}} for env in R.ENVS},
        "diagnostics": diagnostics,
        "simple_best_minus_PH": simple_vs_ph,
        "pairwise": pairwise,
    }


def write_confirm(res, digest, timing):
    OUT.mkdir(parents=True, exist_ok=True)
    js = json.dumps(res, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    (OUT / "results.json").write_text(js, encoding="utf-8")
    digest = hashlib.sha256(js.encode("utf-8")).hexdigest()
    (OUT / "timing.json").write_text(json.dumps(timing, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    s = res["settings"]
    lines = ["# R011B — Results (recalibrated PHRONESIS, fresh seeds)", "", f"results.json sha256: {digest}", "",
             f"Setting (selected on dev seeds, addendum B): m = {s['m']}, k = {s['k']}, u = {s['u']}; "
             "gamma_p = 0.98; c_sw = 0.5.",
             "Pre-registration: research/experiments/R011/PREREG.md and PREREG_ADDENDUM_B.md (committed before the run).",
             "", "## Primary verdicts (98.75% percentile bootstrap, 500 fresh seeds, base 20270201)", "",
             "| Test | Mean | 98.75% CI | Rule | Supported |", "|---|---:|---|---|---|"]
    for name in ["P1_E0_PH_minus_A2", "P2_E1_PH_minus_bestsimple", "P3_E2_PH_minus_A2", "P4_pooled_PH_minus_A4"]:
        v = res["verdicts"][name]
        rule = "CI upper bound < 0" if v["margin"] == 0 else f"CI upper bound < {v['margin']}"
        lines.append(f"| {name} | {v['mean']:+.6f} | [{v['lo']:+.6f}, {v['hi']:+.6f}] | {rule} | "
                     f"{'yes' if v['supported'] else 'no'} |")
    lines += ["", "## Mean metric M by environment", "",
              "| Environment | " + " | ".join(R.PREDICTORS) + " |", "|---|" + "---:|" * len(R.PREDICTORS)]
    for env in R.ENVS:
        m = res["environments"][env]["mean_M"]
        lines.append(f"| {env} | " + " | ".join(f"{m[nm]:.6f}" for nm in R.PREDICTORS) + " |")
    lines += ["", "## Diagnostics (exploratory)", ""]
    for env in R.ENVS:
        d = res["diagnostics"][env]
        lab = d["PH_label_fraction"]
        lines.append(f"- {env}: labels H {lab['H']:.3f}, R {lab['R']:.3f}, F {lab['F']:.3f}, C {lab['C']:.3f}; "
                     f"uncertain {d['PH_uncertain_fraction']:.3f}; PH switches {d['PH_switches_per_world']:.2f}; "
                     f"misclassified blocks {d['PH_misclassified_block_fraction']:.3f}")
    lines += ["", "Pairwise differences: pairwise.md (exploratory).", "",
              "## Determinism", "", f"Hashes {timing['determinism']['hash_run1']} and "
              f"{timing['determinism']['hash_run2']}; match: {timing['determinism']['match']}.", "",
              "## Limits", "",
              "One selected setting on new seeds. The dev seeds chose it. Synthetic worlds; Bernoulli outcomes; "
              "no side information; mixtures not charged a switching cost. No claim about practical wisdom, "
              "intelligence, consciousness or real systems.", ""]
    (OUT / "results.md").write_text("\n".join(lines), encoding="utf-8")
    pw = ["# R011B — Pairwise differences (exploratory)", "", f"Bound to results.json sha256: {digest}", ""]
    for env in R.ENVS:
        pw += [f"## {env}", "", "| A | B | A − B | 98.75% CI | Lower M |", "|---|---|---:|---|---|"]
        for row in res["pairwise"][env]:
            pw.append(f"| {row['A']} | {row['B']} | {row['mean']:+.6f} | [{row['lo']:+.6f}, {row['hi']:+.6f}] | "
                      f"{row['lower_loss']} |")
        pw.append("")
    (OUT / "pairwise.md").write_text("\n".join(pw), encoding="utf-8")
    return digest


def main():
    t0 = time.perf_counter()
    rows, chosen = dev_grid()
    write_dev(rows, chosen)
    settings = {"m": chosen["m"], "k": chosen["k"], "u": chosen["u"], "gamma_p": R.GAMMA_P, "csw": R.C_SW}
    print(f"selected on dev seeds: m={chosen['m']} k={chosen['k']} u={chosen['u']} "
          f"(dev mean PH − A2 {chosen['mean_diff']:+.6f})")
    # confirm() takes csw/gamma_p through run_world's defaults; pass only m, k, u to run_world
    run_settings = {"m": chosen["m"], "k": chosen["k"], "u": chosen["u"]}
    t1 = time.perf_counter()
    r1 = confirm(run_settings)
    r2 = confirm(run_settings)
    h1 = hashlib.sha256((json.dumps(r1, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()).hexdigest()
    h2 = hashlib.sha256((json.dumps(r2, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()).hexdigest()
    timing = {"note": "informational; machine-dependent; not used for any verdict",
              "dev_grid_seconds": round(t1 - t0, 3),
              "determinism": {"hash_run1": h1, "hash_run2": h2, "match": h1 == h2}}
    digest = write_confirm(r1, h1, timing)
    print(f"R011B results.json sha256 {digest}; determinism match: {h1 == h2}")
    for name, v in r1["verdicts"].items():
        print(f"{name}: mean {v['mean']:+.6f} CI [{v['lo']:+.6f}, {v['hi']:+.6f}] supported={v['supported']}")
    return 0 if h1 == h2 else 1


if __name__ == "__main__":
    sys.exit(main())
