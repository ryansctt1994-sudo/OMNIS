#!/usr/bin/env python3
"""Data for the Mythos Laboratory's APO tab: opportunity is not acceptance.

The research package (research/apo-research/, archived unchanged and re-run by the tests) proves its results
in FINDINGS.md. This tool recomputes the probabilistic ones independently, in exact rationals where the
product telescopes and in floating point elsewhere, so the Lab can show them:

  P(never accept) = prod_t (1 - p_t) for independent chances p_t at opportunities t = 0, 1, 2, ...
  F01.6  p_t = 1/(t+2)^2: the partial product is (n+2)/(2(n+1)) exactly, so the limit is exactly 1/2.
  F01.8  P(never) = 0 iff sum p_t diverges.

Writes kb/sources/apo_lab.json. `--check` exits 1 if it is stale.
"""
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "kb" / "sources" / "apo_lab.json"
RESULTS = ROOT / "research" / "apo-research" / "RESULTS.json"
CHECKPOINTS = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]

SEQUENCES = [
    ("inverse-square", "p_t = 1/(t+2)²", lambda t: Fraction(1, (t + 2) ** 2), "converges",
     "Sum converges, so refusal forever keeps positive probability: exactly 1/2 (F01.6)."),
    ("geometric", "p_t = 1/2^(t+1)", lambda t: Fraction(1, 2 ** (t + 1)), "converges",
     "Sum converges to 1; P(never) tends to prod(1 − 2^−k), about 0.2888 (Euler's function at 1/2)."),
    ("harmonic", "p_t = 1/(t+2)", lambda t: Fraction(1, t + 2), "diverges",
     "Sum diverges; the partial product is exactly 1/(n+1), so P(never) → 0. Acceptance is almost sure, not sure (F01.7–8)."),
    ("constant", "p_t = 1/10", lambda t: Fraction(1, 10), "diverges",
     "Constant chance: P(never) = 0.9ⁿ → 0, yet the all-refusal history stays possible (F01.7)."),
]


def series(p):
    out, prod, k = [], Fraction(1), 0
    for n in CHECKPOINTS:
        while k < n:
            prod *= 1 - p(k)
            k += 1
        out.append({"n": n, "p_never": float(prod)})
    return out, prod


def build():
    rows = []
    for key, label, p, kind, note in SEQUENCES:
        if key == "geometric":   # exact rationals get huge; use floats, which are exact enough here
            prod, s = 1.0, []
            k = 0
            for n in CHECKPOINTS:
                while k < n:
                    prod *= 1 - 0.5 ** (k + 1)
                    k += 1
                s.append({"n": n, "p_never": prod})
            last = prod
        else:
            s, exact = series(p)
            last = float(exact)
        rows.append({"id": key, "label": label, "sum": kind, "note": note, "series": s, "at_10000": last})
    # The closed forms the tests check.
    inv = rows[0]["series"]
    closed = all(abs(r["p_never"] - (r["n"] + 2) / (2 * (r["n"] + 1))) < 1e-15 for r in inv)
    harm = all(abs(r["p_never"] - 1 / (r["n"] + 1)) < 1e-15 for r in rows[2]["series"])
    res = json.loads(RESULTS.read_text(encoding="utf-8"))
    return {
        "sequences": rows,
        "closed_forms": {"inverse_square_(n+2)/(2(n+1))": closed, "harmonic_1/(n+1)": harm},
        "euler_phi_half": math.prod(1 - 0.5 ** k for k in range(1, 200)),
        "package_results": [{"id": r["id"], "kind": r["kind"], "claim": r["claim"], "value": str(r["value"]), "detail": r["detail"]}
                            for r in res["results"]],
        "standing": res["standing"],
    }


if __name__ == "__main__":
    new = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == new
        print("apo lab", "up to date" if ok else "STALE")
        sys.exit(0 if ok else 1)
    OUT.write_text(new, encoding="utf-8")
    d = json.loads(new)
    print(d["closed_forms"], round(d["euler_phi_half"], 10))
    for r in d["sequences"]:
        print(r["id"], r["at_10000"])
