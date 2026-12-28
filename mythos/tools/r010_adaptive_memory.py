#!/usr/bin/env python3
"""R010: adaptive memory selection in four synthetic environments.

Implements research/experiments/R010/PREREG.md exactly. Verdicts use only the
pre-registered quantities; sensitivity sweeps and cost figures are reported
separately and do not change any verdict.

Usage:
    python3 tools/r010_adaptive_memory.py            # run, write outputs, check determinism
    python3 tools/r010_adaptive_memory.py --outdir DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

BASE_SEED = 20261227
K = 20            # concepts
T = 2000          # steps per world
BURN = 200        # scored steps are t >= BURN
S = 500           # seeds (worlds) per environment
CHANGE_T = 1000   # E2 change point
REGIME_LEN = 250  # E3 regime length
SIGMA_DRIFT = 0.15
ALPHA_RECENT = 0.2
ETA = 2.0
GAMMA = 0.99
CS_DELTA = 0.01
CS_LAMBDA = 1.0
WINDOW = 100
BOOT_RESAMPLES = 10000
BOOT_LEVEL = 0.9875  # Bonferroni over four primary tests: 1 - 0.05/4 two-sided

ENVS = ["E0_stationary", "E1_drift", "E2_abrupt", "E3_recurring"]
PREDICTORS = ["HISTORICAL", "RECENT", "FIXED_DUAL", "ADAPTIVE", "CHANGEPOINT", "GLOBAL", "ORACLE"]
DEFAULTS = {"eta": ETA, "gamma": GAMMA, "alpha": ALPHA_RECENT,
            "delta": CS_DELTA, "lam": CS_LAMBDA, "window": WINDOW}


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def make_world(env_idx, sigma=SIGMA_DRIFT):
    """Exogenous world: presented concepts C (T,S), outcomes Y (T,S), true probs P (T,S).

    Draw order is fixed by PREREG §8 and must not change.
    """
    env = ENVS[env_idx]
    rng = np.random.default_rng([BASE_SEED, 200 + env_idx])
    C = np.empty((T, S), dtype=np.int64)
    Y = np.empty((T, S), dtype=np.float64)
    P = np.empty((T, S), dtype=np.float64)
    idx = np.arange(S)
    if env == "E3_recurring":
        th_a = rng.standard_normal((S, K))
        th_b = rng.standard_normal((S, K))
        theta = None
    else:
        theta = rng.standard_normal((S, K))
    for t in range(T):
        if env == "E2_abrupt" and t == CHANGE_T:
            theta = rng.standard_normal((S, K))
        if env == "E1_drift" and t >= 1:
            theta = theta + sigma * rng.standard_normal((S, K))
        if env == "E3_recurring":
            cur = th_a if (t // REGIME_LEN) % 2 == 0 else th_b
        else:
            cur = theta
        c = rng.integers(0, K, size=S)
        p = sigmoid(cur[idx, c])
        u = rng.random(S)
        C[t] = c
        P[t] = p
        Y[t] = (u < p).astype(np.float64)
    return C, Y, P


def run_predictors(C, Y, P, params):
    """Run all predictors on one world. Returns per-seed mean Brier losses and diagnostics."""
    idx = np.arange(S)
    n = np.zeros((S, K))
    s = np.zeros((S, K))
    r = np.full((S, K), 0.5)
    nG = np.zeros(S)
    sG = np.zeros(S)
    LH = np.zeros(S)
    LR = np.zeros(S)
    cus = np.zeros(S)
    wl = np.zeros(S, dtype=np.int64)
    sums = {nm: np.zeros(S) for nm in PREDICTORS}
    wH_sum = np.zeros(S)
    window_steps = np.zeros(S)
    alarms_total = np.zeros(S, dtype=np.int64)
    first_alarm_after_change = np.full(S, -1, dtype=np.int64)
    gamma, eta, alpha = params["gamma"], params["eta"], params["alpha"]
    delta, lam, window = params["delta"], params["lam"], params["window"]

    for t in range(T):
        c = C[t]
        y = Y[t]
        nk = n[idx, c]
        sk = s[idx, c]
        rk = r[idx, c]
        qH = (sk + 0.5) / (nk + 1.0)
        qR = rk
        qF = 0.5 * qH + 0.5 * qR
        wH = sigmoid(eta * (LR - LH))            # PREREG §3.4: w_H = exp(-eta LH)/(exp(-eta LH)+exp(-eta LR))
        qA = wH * qH + (1.0 - wH) * qR
        qCP = np.where(wl > 0, qR, qH)
        qG = (sG + 0.5) / (nG + 1.0)
        qO = P[t]
        preds = {"HISTORICAL": qH, "RECENT": qR, "FIXED_DUAL": qF, "ADAPTIVE": qA,
                 "CHANGEPOINT": qCP, "GLOBAL": qG, "ORACLE": qO}
        if t >= BURN:
            for nm in PREDICTORS:
                sums[nm] += (preds[nm] - y) ** 2
            wH_sum += wH
            window_steps += (wl > 0)

        lH = (qH - y) ** 2
        lR = (qR - y) ** 2
        # memory updates (after forecasts)
        n[idx, c] = nk + 1.0
        s[idx, c] = sk + y
        r[idx, c] = rk + alpha * (y - rk)
        nG += 1.0
        sG += y
        # adaptive expert losses (discounted)
        LH = gamma * LH + lH
        LR = gamma * LR + lR
        # one-sided CUSUM on g = loss_H - loss_R
        g = lH - lR
        cus = np.maximum(0.0, cus + g - delta)
        alarm = cus > lam
        cus = np.where(alarm, 0.0, cus)
        wl = np.maximum(wl - 1, 0)
        wl = np.where(alarm, window, wl)
        alarms_total += alarm
        if t >= CHANGE_T:
            first_alarm_after_change = np.where(
                (first_alarm_after_change < 0) & alarm, t, first_alarm_after_change)

    nsc = T - BURN
    per_seed = {nm: sums[nm] / nsc for nm in PREDICTORS}
    diag = {
        "mean_wH_scored": float(np.mean(wH_sum / nsc)),
        "window_fraction_scored": float(np.mean(window_steps / nsc)),
        "alarms_total_mean": float(np.mean(alarms_total)),
        "alarms_total_per_seed": alarms_total.astype(int).tolist(),
        "first_alarm_after_change": first_alarm_after_change.astype(int).tolist(),
    }
    return per_seed, diag


def paired_bootstrap(d):
    """Percentile bootstrap over seeds, 10,000 resamples, fresh generator with seed [BASE, 998]."""
    rng = np.random.default_rng([BASE_SEED, 998])
    idx = rng.integers(0, d.shape[0], size=(BOOT_RESAMPLES, d.shape[0]))
    means = d[idx].mean(axis=1)
    lo_q = (1.0 - BOOT_LEVEL) / 2.0
    lo, hi = np.quantile(means, [lo_q, 1.0 - lo_q])
    return {"mean": float(np.mean(d)), "lo": float(lo), "hi": float(hi),
            "frac_seeds_negative": float(np.mean(d < 0)), "frac_seeds_positive": float(np.mean(d > 0))}


def round_list(a):
    return [round(float(x), 6) for x in a]


def run_all():
    worlds = {}
    per_env = {}
    for e, env in enumerate(ENVS):
        C, Y, P = make_world(e)
        ps, diag = run_predictors(C, Y, P, DEFAULTS)
        worlds[env] = ps
        per_env[env] = {"diag": diag, "per_seed": ps}

    # primary verdicts (PREREG §4)
    e0, e1, e2, e3 = (per_env[x]["per_seed"] for x in ENVS)
    tests = {
        "H1_E0_ADAPTIVE_minus_HISTORICAL": (e0["ADAPTIVE"] - e0["HISTORICAL"], "gt0_lo"),
        "H2_E2_CHANGEPOINT_minus_HISTORICAL": (e2["CHANGEPOINT"] - e2["HISTORICAL"], "lt0_hi"),
        "H3_E1_ADAPTIVE_minus_FIXED_DUAL": (e1["ADAPTIVE"] - e1["FIXED_DUAL"], "lt0_hi"),
        "H4_E3_ADAPTIVE_minus_best_simple": (
            e3["ADAPTIVE"] - np.minimum(e3["HISTORICAL"], e3["RECENT"]), "lt_margin_hi"),
    }
    verdicts = {}
    for name, (d, rule) in tests.items():
        b = paired_bootstrap(d)
        if rule == "gt0_lo":
            supported = b["lo"] > 0
        elif rule == "lt0_hi":
            supported = b["hi"] < 0
        else:
            supported = b["hi"] < 0.005
        verdicts[name] = {**b, "rule": rule, "supported": bool(supported)}

    # simple-versus-adaptive reporting (no verdict): where does a simpler predictor beat ADAPTIVE/CHANGEPOINT?
    negative = {}
    for env in ENVS:
        ps = per_env[env]["per_seed"]
        best_simple = np.minimum(ps["HISTORICAL"], ps["RECENT"])
        negative[env] = {
            "best_simple_minus_ADAPTIVE": paired_bootstrap(best_simple - ps["ADAPTIVE"]),
            "best_simple_minus_CHANGEPOINT": paired_bootstrap(best_simple - ps["CHANGEPOINT"]),
        }

    # full pairwise table and ranking (PREREG §6)
    ranking = {}
    for env in ENVS:
        ps = per_env[env]["per_seed"]
        means = {nm: float(np.mean(ps[nm])) for nm in PREDICTORS}
        ranking[env] = sorted(means, key=lambda k: means[k])
        per_env[env]["means"] = means

    # sensitivity sweeps (exploratory; PREREG §6)
    sweeps = {}
    # ADAPTIVE eta sweep in all four environments
    for e, env in enumerate(ENVS):
        C, Y, P = make_world(e)
        rows = {}
        for eta in (0.5, 2.0, 8.0):
            p2 = {**DEFAULTS, "eta": eta}
            ps, _ = run_predictors(C, Y, P, p2)
            rows[str(eta)] = {"ADAPTIVE_mean": float(np.mean(ps["ADAPTIVE"])),
                              "ADAPTIVE_minus_HISTORICAL": float(np.mean(ps["ADAPTIVE"] - ps["HISTORICAL"])),
                              "ADAPTIVE_minus_FIXED_DUAL": float(np.mean(ps["ADAPTIVE"] - ps["FIXED_DUAL"]))}
        sweeps.setdefault("eta_ADAPTIVE", {})[env] = rows
    # CHANGEPOINT one-at-a-time sweeps in E0 and E2
    for env_idx, env in ((0, "E0_stationary"), (2, "E2_abrupt")):
        C, Y, P = make_world(env_idx)
        for key, vals in (("window", [50, 100, 200]), ("delta", [0.005, 0.01, 0.02]), ("lam", [0.5, 1.0, 2.0])):
            rows = {}
            for v in vals:
                p2 = {**DEFAULTS, key: v}
                ps, dg = run_predictors(C, Y, P, p2)
                rows[str(v)] = {"CHANGEPOINT_mean": float(np.mean(ps["CHANGEPOINT"])),
                                "CHANGEPOINT_minus_HISTORICAL": float(np.mean(ps["CHANGEPOINT"] - ps["HISTORICAL"])),
                                "alarms_total_mean": dg["alarms_total_mean"]}
            sweeps.setdefault(f"changepoint_{key}", {})[env] = rows
    # drift scale (E1, sigma = 0.05 extra)
    C, Y, P = make_world(1, sigma=0.05)
    ps, dg = run_predictors(C, Y, P, DEFAULTS)
    sweeps["drift_sigma_0.05"] = {"E1_sigma_0.05": {
        "ADAPTIVE_minus_FIXED_DUAL": float(np.mean(ps["ADAPTIVE"] - ps["FIXED_DUAL"])),
        "RECENT_minus_HISTORICAL": float(np.mean(ps["RECENT"] - ps["HISTORICAL"])),
        "CHANGEPOINT_minus_HISTORICAL": float(np.mean(ps["CHANGEPOINT"] - ps["HISTORICAL"]))}}

    # delay for E2 (exploratory)
    fa = np.array(per_env["E2_abrupt"]["diag"]["first_alarm_after_change"])
    delay = fa[fa >= 0] - CHANGE_T
    e2_delay = {"seeds_with_alarm": int(delay.size),
                "median_delay_steps": float(np.median(delay)) if delay.size else None}

    results = {
        "experiment": "R010",
        "prereg": "research/experiments/R010/PREREG.md",
        "parameters": {"K": K, "T": T, "burn_in": BURN, "seeds": S, "change_point_E2": CHANGE_T,
                       "regime_length_E3": REGIME_LEN, "sigma_drift_E1": SIGMA_DRIFT,
                       "alpha_recent": ALPHA_RECENT, "eta": ETA, "gamma": GAMMA,
                       "cusum_delta": CS_DELTA, "cusum_lambda": CS_LAMBDA, "window": WINDOW,
                       "bootstrap_resamples": BOOT_RESAMPLES, "bootstrap_level": BOOT_LEVEL,
                       "base_seed": BASE_SEED},
        "environments": {},
        "verdicts": verdicts,
        "simple_vs_adaptive": negative,
        "ranking": ranking,
        "sweeps": sweeps,
        "E2_detection_delay": e2_delay,
    }
    for env in ENVS:
        results["environments"][env] = {
            "mean_brier": {nm: round(float(np.mean(per_env[env]["per_seed"][nm])), 6) for nm in PREDICTORS},
            "sd_brier": {nm: round(float(np.std(per_env[env]["per_seed"][nm], ddof=1)), 6) for nm in PREDICTORS},
            "per_seed_mean": {nm: round_list(per_env[env]["per_seed"][nm]) for nm in PREDICTORS},
            "diagnostics": {k: v for k, v in per_env[env]["diag"].items()},
        }
    return results


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def fmt(x, nd=6):
    return f"{x:+.{nd}f}"


def write_outputs(results, outdir: Path, timing):
    outdir.mkdir(parents=True, exist_ok=True)
    js = canonical_json(results)
    (outdir / "results.json").write_text(js, encoding="utf-8")
    digest = hashlib.sha256(js.encode("utf-8")).hexdigest()
    (outdir / "timing.json").write_text(canonical_json(timing), encoding="utf-8")

    v = results["verdicts"]
    lines = ["# R010 — Results", "",
             f"results.json sha256: {digest}", "",
             "Pre-registration: research/experiments/R010/PREREG.md (committed before any run).",
             "Verdicts use the pre-registered quantities only (PREREG §4). Everything else is exploratory.", "",
             "## Primary verdicts (98.75% percentile bootstrap, 10,000 resamples over 500 seeds)", "",
             "| Test | Mean difference | 98.75% CI | Rule | Supported |", "|---|---:|---|---|---|"]
    for name, row in v.items():
        rule = {"gt0_lo": "CI lower bound > 0", "lt0_hi": "CI upper bound < 0",
                "lt_margin_hi": "CI upper bound < 0.005"}[row["rule"]]
        lines.append(f"| {name} | {fmt(row['mean'])} | [{fmt(row['lo'])}, {fmt(row['hi'])}] | {rule} | "
                     f"{'yes' if row['supported'] else 'no'} |")
    lines += ["", "## Mean Brier loss by environment (lower is better; scored steps t >= 200)", ""]
    hdr = "| Environment | " + " | ".join(PREDICTORS) + " |"
    lines += [hdr, "|---|" + "---:|" * len(PREDICTORS)]
    for env in ENVS:
        m = results["environments"][env]["mean_brier"]
        lines.append(f"| {env} | " + " | ".join(f"{m[nm]:.6f}" for nm in PREDICTORS) + " |")
    lines += ["", "## Ranking (best first)", ""]
    for env in ENVS:
        lines.append(f"- {env}: " + " < ".join(results["ranking"][env]))
    lines += ["", "## Where a simpler predictor beats an adaptive one (reported, no verdict)", "",
              "Positive mean = the simple predictor (best of HISTORICAL and RECENT, per seed) has higher loss.", "",
              "| Environment | best simple − ADAPTIVE | 98.75% CI | best simple − CHANGEPOINT | 98.75% CI |",
              "|---|---:|---|---:|---|"]
    for env in ENVS:
        a = results["simple_vs_adaptive"][env]["best_simple_minus_ADAPTIVE"]
        b = results["simple_vs_adaptive"][env]["best_simple_minus_CHANGEPOINT"]
        lines.append(f"| {env} | {fmt(a['mean'])} | [{fmt(a['lo'])}, {fmt(a['hi'])}] | "
                     f"{fmt(b['mean'])} | [{fmt(b['lo'])}, {fmt(b['hi'])}] |")
    lines += ["", "## Diagnostics", ""]
    for env in ENVS:
        d = results["environments"][env]["diagnostics"]
        lines.append(f"- {env}: mean wH (scored) {d['mean_wH_scored']:.3f}; "
                     f"recent-window fraction (scored) {d['window_fraction_scored']:.3f}; "
                     f"alarms per world {d['alarms_total_mean']:.2f}")
    dl = results["E2_detection_delay"]
    lines.append(f"- E2 detection delay: {dl['seeds_with_alarm']} of {S} worlds alarmed after t = {CHANGE_T}; "
                 f"median delay {dl['median_delay_steps']} steps")
    lines += ["", "## Exploratory sweeps (reported, not used for verdicts)", "",
              "Full tables are in results.json under `sweeps`.", ""]
    for key in results["sweeps"]:
        lines.append(f"- {key}")
    lines += ["", "## Determinism", "",
              f"The full computation was run twice; results hashes: {timing['determinism']['hash_run1']} "
              f"and {timing['determinism']['hash_run2']}; match: {timing['determinism']['match']}.", "",
              "## Limits", "",
              "Synthetic worlds only; one change type per environment; Bernoulli outcomes; no side information; "
              "ORACLE is a reference. These results do not support general claims about memory, learning, "
              "existence, freedom or dignity, and they do not reproduce any historical R009 figure.", ""]
    (outdir / "results.md").write_text("\n".join(lines), encoding="utf-8")
    return digest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--outdir", default=str(Path(__file__).resolve().parent.parent
                                            / "research" / "experiments" / "R010"))
    args = ap.parse_args(argv)

    t0 = time.perf_counter()
    r1 = run_all()
    t1 = time.perf_counter()
    r2 = run_all()
    h1 = hashlib.sha256(canonical_json(r1).encode("utf-8")).hexdigest()
    h2 = hashlib.sha256(canonical_json(r2).encode("utf-8")).hexdigest()
    timing = {"note": "informational; machine-dependent; not used for any verdict",
              "seconds_per_full_run": round(t1 - t0, 3),
              "determinism": {"hash_run1": h1, "hash_run2": h2, "match": h1 == h2}}
    digest = write_outputs(r1, Path(args.outdir), timing)
    print(f"results.json sha256 {digest}")
    print(f"determinism match: {h1 == h2}")
    for name, row in r1["verdicts"].items():
        print(f"{name}: mean {row['mean']:+.6f} CI [{row['lo']:+.6f}, {row['hi']:+.6f}] supported={row['supported']}")
    return 0 if h1 == h2 else 1


if __name__ == "__main__":
    sys.exit(main())
