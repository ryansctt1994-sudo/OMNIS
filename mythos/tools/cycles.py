#!/usr/bin/env python3
"""Celestial Cycles Engine: are ancient calendar cycles forced by number theory?

For each pair of astronomical periods, compute the continued fraction of
their ratio, list its convergents and semiconvergents, and check every
historically attested cycle against them. Also apply Legendre's criterion:
if |x - p/q| < 1/(2 q^2) then p/q must be a convergent of x.

Usage:
  python3 mythos/tools/cycles.py             # table to stdout
  python3 mythos/tools/cycles.py --json      # machine-readable results
  python3 mythos/tools/cycles.py --markdown  # the findings table

Period values are mean modern values in days (J2000-era), from standard
references (Explanatory Supplement to the Astronomical Almanac). Ancient
astronomers worked from observation, not these numbers; the test is whether
their cycles sit where the mathematics says good cycles must sit.
"""
import json
import sys
from fractions import Fraction

PERIODS = {
    "tropical_year": 365.242190,
    "sidereal_year": 365.256363,
    "synodic_month": 29.530589,
    "draconic_month": 27.212221,
    "anomalistic_month": 27.554550,
    "mercury_synodic": 115.8775,
    "venus_synodic": 583.9214,
    "mars_synodic": 779.9361,
    "jupiter_synodic": 398.8840,
    "saturn_synodic": 378.0919,
}

# (name, numerator period, denominator period, p, q, culture, attestation)
# Meaning: p denominator-periods equal q numerator-periods, i.e. x = num/den ~ p/q.
ATTESTED = [
    ("Octaeteris", "tropical_year", "synodic_month", 99, 8,
     "Greek", "8 years = 99 months"),
    ("Metonic cycle", "tropical_year", "synodic_month", 235, 19,
     "Babylonian, Greek (Meton 432 BCE)", "19 years = 235 months"),
    ("Chinese zhang", "tropical_year", "synodic_month", 235, 19,
     "Chinese (Sifen calendar)", "19 years with 7 intercalary months"),
    ("Callippic cycle", "tropical_year", "synodic_month", 940, 76,
     "Greek (Callippus 330 BCE)", "4 Metonic cycles less 1 day"),
    ("Saros (draconic)", "synodic_month", "draconic_month", 242, 223,
     "Babylonian; Antikythera dial", "223 synodic = 242 draconic months"),
    ("Saros (anomalistic)", "synodic_month", "anomalistic_month", 239, 223,
     "Babylonian; Antikythera dial", "223 synodic = 239 anomalistic months"),
    ("Venus 8-year", "venus_synodic", "sidereal_year", 8, 5,
     "Babylonian goal-year; Maya Dresden Codex", "8 years = 5 Venus cycles"),
    ("Mercury goal-year", "mercury_synodic", "sidereal_year", 46, 145,
     "Babylonian goal-year texts", "46 years = 145 synodic periods"),
    ("Mars goal-year (47)", "mars_synodic", "sidereal_year", 47, 22,
     "Babylonian goal-year texts", "47 years = 22 synodic periods"),
    ("Mars goal-year (79)", "mars_synodic", "sidereal_year", 79, 37,
     "Babylonian goal-year texts", "79 years = 37 synodic periods"),
    ("Jupiter goal-year (71)", "jupiter_synodic", "sidereal_year", 71, 65,
     "Babylonian goal-year texts", "71 years = 65 synodic periods"),
    ("Jupiter goal-year (83)", "jupiter_synodic", "sidereal_year", 83, 76,
     "Babylonian goal-year texts", "83 years = 76 synodic periods"),
    ("Saturn goal-year", "saturn_synodic", "sidereal_year", 59, 57,
     "Babylonian goal-year texts", "59 years = 57 synodic periods"),
]


def continued_fraction(x, n=14, eps=1e-12):
    """First n partial quotients of x."""
    out = []
    for _ in range(n):
        a = int(x)
        out.append(a)
        f = x - a
        if f < eps:
            break
        x = 1.0 / f
    return out


def convergents(cf):
    """Convergents p/q of a continued fraction, as (p, q) tuples."""
    h0, h1, k0, k1 = 0, 1, 1, 0
    res = []
    for a in cf:
        h0, h1 = h1, a * h1 + h0
        k0, k1 = k1, a * k1 + k0
        res.append((h1, k1))
    return res


def semiconvergents(cf):
    """All intermediate fractions (t*h_{n-1}+h_{n-2})/(t*k_{n-1}+k_{n-2}), 1<=t<a_n.

    Full convergents (t == a_n) are excluded; use convergents() for those.
    """
    h = [0, 1]
    k = [1, 0]
    res = []
    for a in cf:
        for t in range(1, a):
            res.append((t * h[-1] + h[-2], t * k[-1] + k[-2]))
        h.append(a * h[-1] + h[-2])
        k.append(a * k[-1] + k[-2])
    return res


def classify(x, p, q):
    """How p/q relates to x: 'convergent', 'semiconvergent' or 'neither'."""
    cf = continued_fraction(x)
    g = Fraction(p, q)
    if any(Fraction(a, b) == g for a, b in convergents(cf)):
        return "convergent"
    if any(Fraction(a, b) == g for a, b in semiconvergents(cf)):
        return "semiconvergent"
    return "neither"


def legendre(x, p, q):
    """True when |x - p/q| < 1/(2 q^2), which forces p/q to be a convergent."""
    g = Fraction(p, q)
    return abs(x - g.numerator / g.denominator) < 1.0 / (2 * g.denominator ** 2)


def best_for_size(x, p, q):
    """True when no fraction with denominator <= q is closer to x than p/q.

    This is the stronger, empirical test: it asks whether a culture picked
    the most accurate cycle available at that length, not merely one that
    number theory labels a convergent.
    """
    g = Fraction(p, q)
    err = abs(x - g.numerator / g.denominator)
    for d in range(1, g.denominator + 1):
        n = round(x * d)
        if Fraction(n, d) != g and abs(x - n / d) < err - 1e-15:
            return False
    return True


def analyse(periods=PERIODS, attested=ATTESTED):
    rows = []
    for name, num, den, p, q, culture, note in attested:
        x = periods[num] / periods[den]
        kind = classify(x, p, q)
        # residual in days: q periods of `num` against p periods of `den`
        drift = q * periods[num] - p * periods[den]
        rows.append({
            "name": name, "ratio": f"{num} / {den}", "x": x, "p": p, "q": q,
            "culture": culture, "note": note, "kind": kind,
            "legendre": legendre(x, p, q),
            "best_for_size": best_for_size(x, p, q),
            "drift_days": drift,
            "cf": continued_fraction(x, 9),
            "convergents": convergents(continued_fraction(x, 9)),
        })
    return rows


def summary(rows):
    distinct = {}
    for r in rows:
        distinct.setdefault((r["ratio"], Fraction(r["p"], r["q"])), r)
    kinds = [r["kind"] for r in distinct.values()]
    return {
        "distinct_cycles": len(distinct),
        "convergents": kinds.count("convergent"),
        "semiconvergents": kinds.count("semiconvergent"),
        "neither": kinds.count("neither"),
        "best_for_size": sum(1 for r in distinct.values() if r["best_for_size"]),
    }


def markdown(rows):
    lines = ["| Cycle | Ratio | p / q | Culture | Result | Best for its length | Legendre | Drift per cycle (days) |",
             "|---|---|---|---|---|---|---|---:|"]
    for r in rows:
        lines.append(
            f"| {r['name']} | {r['ratio'].replace('_', ' ')} | {r['p']}/{r['q']} | "
            f"{r['culture']} | {r['kind']} | {'yes' if r['best_for_size'] else 'no'} | "
            f"{'yes' if r['legendre'] else 'no'} | "
            f"{r['drift_days']:+.2f} |")
    return "\n".join(lines)


def main(argv):
    rows = analyse()
    if "--json" in argv:
        print(json.dumps({"periods": PERIODS, "rows": rows, "summary": summary(rows)}, indent=1))
        return 0
    if "--markdown" in argv:
        print(markdown(rows))
        print()
        print(summary(rows))
        return 0
    for r in rows:
        print(f"{r['name']:<24} {r['p']:>4}/{r['q']:<4} {r['kind']:<15} "
              f"best={'Y' if r['best_for_size'] else 'n'} legendre={'Y' if r['legendre'] else 'n'}  drift {r['drift_days']:+8.2f} d   "
              f"cf={r['cf']}")
    print(summary(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
