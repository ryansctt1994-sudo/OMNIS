#!/usr/bin/env python3
"""R010 exploratory pairwise table (PREREG §6). Reports differences only; it gives no verdicts.

Recomputes every predictor's per-seed losses from the same worlds as r010_adaptive_memory.py,
checks that the recomputed means match research/experiments/R010/results.json to six decimal
places, then reports all pairwise differences among the seven predictors with 98.75% bootstrap
CIs (same bootstrap as the primary tests). Output: research/experiments/R010/pairwise.md.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r010_adaptive_memory as R  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "R010"


def main() -> int:
    raw = (OUT / "results.json").read_bytes()
    committed = json.loads(raw)
    digest = hashlib.sha256(raw).hexdigest()
    lines = [
        "# R010 — Pairwise differences (exploratory, PREREG §6)",
        "",
        f"Bound to results.json sha256: {digest}",
        "",
        "Difference = A − B of mean Brier loss over seeds. Negative means A has lower loss. "
        "A pair is called only when its 98.75% CI excludes zero. These are exploratory: no verdict "
        "in PREREG §4 depends on this table.",
        "",
    ]
    all_match = True
    for e, env in enumerate(R.ENVS):
        C, Y, P = R.make_world(e)
        ps, _ = R.run_predictors(C, Y, P, R.DEFAULTS)
        for nm in R.PREDICTORS:
            recomputed = round(float(np.mean(ps[nm])), 6)
            if recomputed != committed["environments"][env]["mean_brier"][nm]:
                all_match = False
        lines += [f"## {env}", "", "| A | B | A − B | 98.75% CI | Lower loss |", "|---|---|---:|---|---|"]
        for a, b in itertools.combinations(R.PREDICTORS, 2):
            d = ps[a] - ps[b]
            bs = R.paired_bootstrap(d)
            if bs["hi"] < 0:
                who = a
            elif bs["lo"] > 0:
                who = b
            else:
                who = "tie (CI includes 0)"
            lines.append(f"| {a} | {b} | {bs['mean']:+.6f} | [{bs['lo']:+.6f}, {bs['hi']:+.6f}] | {who} |")
        lines.append("")
    if not all_match:
        print("recomputed means do not match results.json; not writing pairwise.md", file=sys.stderr)
        return 1
    lines.insert(4, "Recomputed means match results.json to six decimal places in every environment: yes.")
    lines.insert(5, "")
    (OUT / "pairwise.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"pairwise.md written; bound to results.json sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
