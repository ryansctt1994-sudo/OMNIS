#!/usr/bin/env python3
"""R011: PHRONESIS, context-sensitive strategy selection, in six synthetic environments.

Implements research/experiments/R011/PREREG.md. Two modes:

    python3 tools/r011_phronesis.py          # confirmatory run on fresh seeds (BASE_CONF), with determinism check
    python3 tools/r011_phronesis.py --dev    # exploratory dev-seed grid (BASE_DEV); cannot change confirmatory settings

Verdicts use only the four pre-registered tests on the defaults in PREREG §3-§4.
Pairwise tables, switch-cost sensitivity, diagnostics and the dev grid are exploratory.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "R011"

K = 20
T = 2000
BURN = 200
S_CONF = 500
S_DEV = 300
CHANGE_T = 1000
REGIME_LEN = 250
BASE_CONF = 20270115
BASE_DEV = 20261228

ENVS = ["E0_stationary", "E1_drift", "E2_abrupt", "E3_recurring", "E4_subtle", "E5_slow_drift"]
SIGMA = {"E1_drift": 0.15, "E5_slow_drift": 0.03}
SUBTLE_SD = 0.5

# simple-strategy settings (R010 values)
ALPHA_RECENT = 0.2
CS_DELTA = 0.01
CS_LAMBDA = 1.0
CS_WINDOW = 100

# adaptive mixtures
ETA = 2.0
GAMMA_HEDGE = 0.99

# PHRONESIS defaults (PREREG §3)
GAMMA_P = 0.98
M_HYST = 0.02
K_PERSIST = 10
U_CONF = 0.01
C_SW = 0.5

BOOT_RESAMPLES = 10000
BOOT_LEVEL = 0.9875

# pool indices
H_, R_, F_, C_ = 0, 1, 2, 3
POOL = ["H", "R", "F", "C"]
PREDICTORS = ["H", "R", "F", "C", "A2", "A4", "PH", "GLOBAL", "ORACLE"]
PRIMARY = ["P1_E0_PH_minus_A2", "P2_E1_PH_minus_bestsimple", "P3_E2_PH_minus_A2", "P4_pooled_PH_minus_A4"]


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def make_world(env_idx: int, base: int, S: int):
    """Exogenous world (PREREG §2 draw order). Returns concepts C (T,S), outcomes Y (T,S), true probs P (T,S)."""
    env = ENVS[env_idx]
    rng = np.random.default_rng([base, 300 + env_idx])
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
        if env == "E4_subtle" and t == CHANGE_T:
            theta = theta + SUBTLE_SD * rng.standard_normal((S, K))
        if env in SIGMA and t >= 1:
            theta = theta + SIGMA[env] * rng.standard_normal((S, K))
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


def run_world(C, Y, P, m=M_HYST, k=K_PERSIST, u=U_CONF, csw=C_SW, gp=GAMMA_P):
    """Run every predictor on one set of worlds. Returns per-seed arrays."""
    S = C.shape[1]
    idx = np.arange(S)
    n = np.zeros((S, K))
    s = np.zeros((S, K))
    r = np.full((S, K), 0.5)
    nG = np.zeros(S)
    sG = np.zeros(S)
    cus = np.zeros(S)
    wl = np.zeros(S, dtype=np.int64)
    LH = np.zeros(S)
    LR = np.zeros(S)
    LA = np.zeros((4, S))
    N = np.zeros((4, S))
    D = np.zeros(S)
    a = np.full(S, F_, dtype=np.int64)
    prev_leader = np.full(S, -1, dtype=np.int64)
    streak = np.zeros(S, dtype=np.int64)
    sw_ph = np.zeros(S, dtype=np.int64)
    sw_c = np.zeros(S, dtype=np.int64)
    labC_prev = np.zeros(S, dtype=np.int64)
    lossS = np.empty((T, 4, S))
    aused = np.empty((T, S), dtype=np.int64)
    uncert = np.zeros(S)
    lab_counts = np.zeros((4, S))
    sums = {nm: np.zeros(S) for nm in PREDICTORS}
    nsc = T - BURN

    for t in range(T):
        c = C[t]
        y = Y[t]
        nk = n[idx, c]
        sk = s[idx, c]
        rk = r[idx, c]
        qH = (sk + 0.5) / (nk + 1.0)
        qR = rk
        qF = 0.5 * qH + 0.5 * qR
        labC = (wl > 0).astype(np.int64)  # 1 = RECENT inside a window, 0 = HISTORICAL
        qC = np.where(labC == 1, qR, qH)
        if t > 0:
            sw_c = sw_c + (labC != labC_prev).astype(np.int64)
        labC_prev = labC
        Q = np.stack([qH, qR, qF, qC])
        L = (Q - y) ** 2
        lossS[t] = L

        wA2 = sigmoid(ETA * (LR - LH))
        qA2 = wA2 * qH + (1.0 - wA2) * qR
        z = -ETA * LA
        z = z - z.max(axis=0, keepdims=True)
        w4 = np.exp(z)
        w4 = w4 / w4.sum(axis=0, keepdims=True)
        qA4 = (w4 * Q).sum(axis=0)
        qG = (sG + 0.5) / (nG + 1.0)
        qO = P[t]
        qPH = Q[a, idx]
        aused[t] = a

        if t >= BURN:
            sums["H"] += L[0]
            sums["R"] += L[1]
            sums["F"] += L[2]
            sums["C"] += L[3]
            sums["A2"] += (qA2 - y) ** 2
            sums["A4"] += (qA4 - y) ** 2
            sums["PH"] += (qPH - y) ** 2
            sums["GLOBAL"] += (qG - y) ** 2
            sums["ORACLE"] += (qO - y) ** 2
            lab_counts[a, idx] += 1.0

        # memory and expert updates (after all forecasts for step t)
        n[idx, c] = nk + 1.0
        s[idx, c] = sk + y
        r[idx, c] = rk + ALPHA_RECENT * (y - rk)
        nG += 1.0
        sG += y
        LH = GAMMA_HEDGE * LH + L[0]
        LR = GAMMA_HEDGE * LR + L[1]
        LA = GAMMA_HEDGE * LA + L

        g = L[0] - L[1]
        cus = np.maximum(0.0, cus + g - CS_DELTA)
        alarm = cus > CS_LAMBDA
        cus = np.where(alarm, 0.0, cus)
        wl = np.maximum(wl - 1, 0)
        wl = np.where(alarm, CS_WINDOW, wl)

        # PHRONESIS selector (PREREG §3)
        N = gp * N + L
        D = gp * D + 1.0
        Aavg = np.where(D > 0, N / np.maximum(D, 1e-300), 0.5)
        leader = np.argmin(Aavg, axis=0)
        srt = np.sort(Aavg, axis=0)
        gap = srt[1] - srt[0]
        confident = gap >= u
        same = leader == prev_leader
        streak = np.where(same, streak + 1, 1)
        prev_leader = leader
        A_a = Aavg[a, idx]
        A_l = Aavg[leader, idx]
        switch = confident & (leader != a) & (streak >= k) & (A_l <= A_a - m)
        a = np.where(switch, leader, a)
        sw_ph = sw_ph + switch.astype(np.int64)
        if t >= BURN:
            uncert += (~confident).astype(np.float64)

    means = {nm: sums[nm] / nsc for nm in PREDICTORS}
    M = dict(means)
    M["PH"] = means["PH"] + csw * sw_ph / nsc
    M["C"] = means["C"] + csw * sw_c / nsc

    # hindsight block regret over 100-step blocks of scored steps (PREREG §6)
    nb = nsc // 100
    reg = np.zeros(S)
    mis = np.zeros(S)
    for b in range(nb):
        t0 = BURN + 100 * b
        act = np.zeros(S)
        strat = np.zeros((4, S))
        for tt in range(t0, t0 + 100):
            lab = aused[tt]
            act += lossS[tt][lab, idx]
            strat += lossS[tt]
        act /= 100.0
        strat /= 100.0
        rb = act - strat.min(axis=0)
        reg += rb
        mis += (rb > 0.005).astype(np.float64)
    reg /= nb
    mis /= nb

    return {
        "means": means,
        "M": M,
        "switches_ph": sw_ph,
        "switches_c": sw_c,
        "uncertain_frac": uncert / nsc,
        "label_frac": lab_counts / nsc,
        "regret": reg,
        "misclassified_blocks": mis,
    }


def paired_bootstrap(d):
    rng = np.random.default_rng([BASE_CONF, 998])
    idx = rng.integers(0, d.shape[0], size=(BOOT_RESAMPLES, d.shape[0]))
    means = d[idx].mean(axis=1)
    lo_q = (1.0 - BOOT_LEVEL) / 2.0
    lo, hi = np.quantile(means, [lo_q, 1.0 - lo_q])
    return {"mean": float(np.mean(d)), "lo": float(lo), "hi": float(hi)}


def r6(x):
    return round(float(x), 6)


def confirmatory():
    per_env = {}
    for e, env in enumerate(ENVS):
        C, Y, P = make_world(e, BASE_CONF, S_CONF)
        per_env[env] = run_world(C, Y, P)
    Mv = {env: per_env[env]["M"] for env in ENVS}

    tests = {
        "P1_E0_PH_minus_A2": (Mv["E0_stationary"]["PH"] - Mv["E0_stationary"]["A2"], "upper<0", 0.0),
        "P2_E1_PH_minus_bestsimple": (
            Mv["E1_drift"]["PH"] - np.minimum(Mv["E1_drift"]["H"], Mv["E1_drift"]["R"]),
            "upper<margin", 0.001),
        "P3_E2_PH_minus_A2": (Mv["E2_abrupt"]["PH"] - Mv["E2_abrupt"]["A2"], "upper<0", 0.0),
        "P4_pooled_PH_minus_A4": (
            np.mean([Mv[env]["PH"] - Mv[env]["A4"] for env in ENVS], axis=0), "upper<0", 0.0),
    }
    verdicts = {}
    for name, (d, rule, margin) in tests.items():
        b = paired_bootstrap(d)
        supported = b["hi"] < margin
        verdicts[name] = {**b, "rule": rule, "margin": margin, "supported": bool(supported)}

    # exploratory: pairwise differences on M, all predictors pairs
    pairwise = {}
    for env in ENVS:
        rows = []
        for a_, b_ in itertools.combinations(PREDICTORS, 2):
            d = Mv[env][a_] - Mv[env][b_]
            bs = paired_bootstrap(d)
            if bs["hi"] < 0:
                who = a_
            elif bs["lo"] > 0:
                who = b_
            else:
                who = "tie (CI includes 0)"
            rows.append({"A": a_, "B": b_, **{k2: r6(v) for k2, v in bs.items()}, "lower_loss": who})
        pairwise[env] = rows

    # exploratory: best simple strategy minus PH (negative = a simple strategy is better)
    simple_vs_ph = {}
    for env in ENVS:
        best_simple = np.min(np.stack([per_env[env]["M"][x] for x in POOL]), axis=0)
        simple_vs_ph[env] = paired_bootstrap(best_simple - per_env[env]["M"]["PH"])

    # exploratory: switch-cost sensitivity (PH and C only; mixtures are never charged)
    csw_sens = {}
    for csw in (0.0, 0.5, 2.0):
        row = {}
        for env in ENVS:
            ph = per_env[env]["means"]["PH"] + csw * per_env[env]["switches_ph"] / (T - BURN)
            row[env] = {"PH_minus_A2": r6(np.mean(ph - per_env[env]["M"]["A2"])),
                        "PH_mean": r6(np.mean(ph)),
                        "switches_per_world_PH": r6(np.mean(per_env[env]["switches_ph"]))}
        csw_sens[str(csw)] = row

    diagnostics = {}
    for env in ENVS:
        pe = per_env[env]
        diagnostics[env] = {
            "PH_label_fraction": {POOL[i]: r6(np.mean(pe["label_frac"][i])) for i in range(4)},
            "PH_uncertain_fraction": r6(np.mean(pe["uncertain_frac"])),
            "PH_switches_per_world": r6(np.mean(pe["switches_ph"])),
            "C_switches_per_world": r6(np.mean(pe["switches_c"])),
            "PH_mean_regret_vs_block_best": r6(np.mean(pe["regret"])),
            "PH_misclassified_block_fraction": r6(np.mean(pe["misclassified_blocks"])),
        }

    results = {
        "experiment": "R011",
        "prereg": "research/experiments/R011/PREREG.md",
        "seeds": {"confirmatory_base": BASE_CONF, "dev_base": BASE_DEV, "worlds_per_env": S_CONF},
        "defaults": {"gamma_p": GAMMA_P, "m": M_HYST, "k": K_PERSIST, "u": U_CONF, "c_sw": C_SW,
                     "eta": ETA, "gamma_hedge": GAMMA_HEDGE, "cusum_delta": CS_DELTA,
                     "cusum_lambda": CS_LAMBDA, "window": CS_WINDOW, "alpha_recent": ALPHA_RECENT},
        "verdicts": verdicts,
        "environments": {env: {"mean_M": {nm: r6(np.mean(Mv[env][nm])) for nm in PREDICTORS},
                               "mean_brier": {nm: r6(np.mean(per_env[env]["means"][nm])) for nm in PREDICTORS}}
                         for env in ENVS},
        "diagnostics": diagnostics,
        "simple_best_minus_PH": {env: simple_vs_ph[env] for env in ENVS},
        "switch_cost_sensitivity": csw_sens,
        "pairwise": pairwise,
    }
    return results


def write_outputs(results, timing):
    OUT.mkdir(parents=True, exist_ok=True)
    js = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    (OUT / "results.json").write_text(js, encoding="utf-8")
    digest = hashlib.sha256(js.encode("utf-8")).hexdigest()
    (OUT / "timing.json").write_text(json.dumps(timing, sort_keys=True, indent=2) + "\n", encoding="utf-8")

    v = results["verdicts"]
    lines = ["# R011 — Results", "", f"results.json sha256: {digest}", "",
             "Pre-registration: research/experiments/R011/PREREG.md (committed before any run).",
             "Verdicts: four primary tests on the defaults, metric M (Brier plus switch cost). Everything else exploratory.",
             "", "## Primary verdicts (98.75% percentile bootstrap, 500 fresh seeds)", "",
             "| Test | Mean | 98.75% CI | Rule | Supported |", "|---|---:|---|---|---|"]
    for name in PRIMARY:
        row = v[name]
        rule = "CI upper bound < 0" if row["margin"] == 0 else f"CI upper bound < {row['margin']}"
        lines.append(f"| {name} | {row['mean']:+.6f} | [{row['lo']:+.6f}, {row['hi']:+.6f}] | {rule} | "
                     f"{'yes' if row['supported'] else 'no'} |")
    lines += ["", "## Mean metric M by environment (lower is better)", ""]
    lines += ["| Environment | " + " | ".join(PREDICTORS) + " |", "|---|" + "---:|" * len(PREDICTORS)]
    for env in ENVS:
        m = results["environments"][env]["mean_M"]
        lines.append(f"| {env} | " + " | ".join(f"{m[nm]:.6f}" for nm in PREDICTORS) + " |")
    lines += ["", "## Best simple strategy minus PHRONESIS (exploratory; negative = a simple strategy is better)", "",
              "| Environment | mean | 98.75% CI |", "|---|---:|---|"]
    for env in ENVS:
        b = results["simple_best_minus_PH"][env]
        lines.append(f"| {env} | {b['mean']:+.6f} | [{b['lo']:+.6f}, {b['hi']:+.6f}] |")
    lines += ["", "## PHRONESIS diagnostics (exploratory)", ""]
    for env in ENVS:
        d = results["diagnostics"][env]
        lab = d["PH_label_fraction"]
        lines.append(f"- {env}: labels H {lab['H']:.3f}, R {lab['R']:.3f}, F {lab['F']:.3f}, C {lab['C']:.3f}; "
                     f"uncertain {d['PH_uncertain_fraction']:.3f}; PH switches {d['PH_switches_per_world']:.2f}; "
                     f"C switches {d['C_switches_per_world']:.2f}; mean regret {d['PH_mean_regret_vs_block_best']:.6f}; "
                     f"misclassified blocks {d['PH_misclassified_block_fraction']:.3f}")
    lines += ["", "## Switch-cost sensitivity (exploratory; PH minus A2, mean)", "",
              "| c_sw | " + " | ".join(ENVS) + " |", "|---|" + "---:|" * len(ENVS)]
    for csw, row in results["switch_cost_sensitivity"].items():
        lines.append(f"| {csw} | " + " | ".join(f"{row[env]['PH_minus_A2']:+.6f}" for env in ENVS) + " |")
    lines += ["", "Pairwise differences are in pairwise.md (exploratory, bound to results.json by hash).", ""]
    lines += ["## Determinism", "", f"Hashes: {timing['determinism']['hash_run1']} and "
              f"{timing['determinism']['hash_run2']}; match: {timing['determinism']['match']}.", ""]
    lines += ["## Limits", "",
              "Synthetic worlds only; one change type per environment (E4 and E5 are added dynamics); Bernoulli outcomes; "
              "no side information. Mixtures are not charged a switching cost, which favours them. The switching cost is "
              "a modelling choice. These results do not support any claim about practical wisdom, intelligence, "
              "consciousness or real systems.", ""]
    (OUT / "results.md").write_text("\n".join(lines), encoding="utf-8")

    pw = [f"# R011 — Pairwise differences (exploratory)", "", f"Bound to results.json sha256: {digest}", "",
          "Difference = A − B of metric M over seeds; negative means A has lower M. A pair is called only when its "
          "98.75% CI excludes zero.", ""]
    for env in ENVS:
        pw += [f"## {env}", "", "| A | B | A − B | 98.75% CI | Lower M |", "|---|---|---:|---|---|"]
        for row in results["pairwise"][env]:
            pw.append(f"| {row['A']} | {row['B']} | {row['mean']:+.6f} | [{row['lo']:+.6f}, {row['hi']:+.6f}] | "
                      f"{row['lower_loss']} |")
        pw.append("")
    (OUT / "pairwise.md").write_text("\n".join(pw), encoding="utf-8")
    return digest


def dev_grid():
    worlds = [make_world(e, BASE_DEV, S_DEV) for e in range(len(ENVS))]
    rows = []
    for m, k, u in itertools.product([0.01, 0.02, 0.04], [5, 10, 20], [0.005, 0.01, 0.02]):
        ph = {}
        a2 = {}
        for e, env in enumerate(ENVS):
            C, Y, P = worlds[e]
            out = run_world(C, Y, P, m=m, k=k, u=u)
            ph[env] = float(np.mean(out["M"]["PH"]))
            a2[env] = float(np.mean(out["M"]["A2"]))
        mean_diff = float(np.mean([ph[e] - a2[e] for e in ENVS]))
        rows.append((m, k, u, mean_diff, ph))
    lines = ["# R011 — Dev-seed grid (exploratory; BASE_DEV 20261228, 300 worlds per environment)", "",
             "Cannot change the confirmatory settings (PREREG §7). Entries: PH minus A2 on metric M, mean over the six "
             "environments (negative = PH better). c_sw fixed at 0.5.", "",
             "| m | k | u | mean over envs (PH − A2) | " + " | ".join(f"{e}: PH mean M" for e in ENVS) + " |",
             "|---:|---:|---:|---:|" + "---:|" * len(ENVS)]
    for m, k, u, md, ph in rows:
        lines.append(f"| {m} | {k} | {u} | {md:+.6f} | " + " | ".join(f"{ph[e]:.6f}" for e in ENVS) + " |")
    lines += ["", "The last six columns show PH's mean M per environment, not the difference."]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dev_grid.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    best = min(rows, key=lambda r: r[3])
    return best


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dev", action="store_true", help="run the exploratory dev-seed grid only")
    args = ap.parse_args(argv)
    if args.dev:
        best = dev_grid()
        print(f"dev grid written; best mean (PH − A2) {best[3]:+.6f} at m={best[0]}, k={best[1]}, u={best[2]} "
              f"(exploratory; confirmatory settings unchanged)")
        return 0
    t0 = time.perf_counter()
    r1 = confirmatory()
    t1 = time.perf_counter()
    r2 = confirmatory()
    h1 = hashlib.sha256((json.dumps(r1, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")).hexdigest()
    h2 = hashlib.sha256((json.dumps(r2, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")).hexdigest()
    timing = {"note": "informational; machine-dependent; not used for any verdict",
              "seconds_per_full_run": round(t1 - t0, 3),
              "determinism": {"hash_run1": h1, "hash_run2": h2, "match": h1 == h2}}
    digest = write_outputs(r1, timing)
    print(f"results.json sha256 {digest}")
    print(f"determinism match: {h1 == h2}")
    for name in PRIMARY:
        row = r1["verdicts"][name]
        print(f"{name}: mean {row['mean']:+.6f} CI [{row['lo']:+.6f}, {row['hi']:+.6f}] supported={row['supported']}")
    return 0 if h1 == h2 else 1


if __name__ == "__main__":
    sys.exit(main())
