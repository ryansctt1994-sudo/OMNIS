#!/usr/bin/env python3
"""Harmonic Cycles Engine: are the world's scales forced by the same number theory as its calendars?

A calendar asks how many months fit a whole number of years. A scale built by stacking
perfect fifths (ratio 3:2) asks the same question of fifths and octaves: after q fifths,
how close are we to a whole number p of octaves? The answer is the continued fraction of
log2(3/2), exactly as CYCLES-001 used the continued fraction of year / month.

For each attested division of the octave this tool asks two things:
  1. Is p/q a convergent or semiconvergent of log2(3/2)?
  2. Is it a best approximation of the first kind: no fraction with a denominator q or
     smaller comes closer?

Usage:
  python3 mythos/tools/tuning.py             # table
  python3 mythos/tools/tuning.py --json      # machine-readable
  python3 mythos/tools/tuning.py --markdown  # findings table

The arithmetic is exact (fractions and logarithms). The historical rows are reported from
general knowledge of music history and are marked unchecked in the knowledge base until a
pass opens their sources.
"""
import json
import math
import sys
from fractions import Fraction

FIFTH = math.log2(3 / 2)          # 0.584962500721156...
THIRD = math.log2(5 / 4)          # 0.321928094887362...

# (name, q = notes per octave, p = octaves closed by q fifths, tradition, note, source to open)
ATTESTED = [
    ("Pentatonic", 5, 3, "Chinese wusheng; anhemitonic pentatonic in many traditions",
     "4 fifths from one note give 5 pitches; the 5th fifth nearly returns.",
     "Lüshi Chunqiu, 'Yinlü' (3rd c. BCE) for sanfen sunyi generation"),
    ("Diatonic", 7, 4, "Greek (Pythagorean), and the medieval European modes",
     "6 fifths from one note give the 7-note scale.",
     "Barker, Greek Musical Writings II (1989)"),
    ("Chromatic (12 lü)", 12, 7, "Chinese twelve lü; Pythagorean chromatic; modern equal temperament",
     "12 fifths overshoot 7 octaves by the Pythagorean comma.",
     "Lüshi Chunqiu, 'Yinlü'; Huainanzi ch. 3 (2nd c. BCE)"),
    ("Safi al-Din 17", 17, 10, "Safi al-Din al-Urmawi, Kitab al-Adwar (13th c.)",
     "A 17-note gamut built from fifths and fourths. A tested counter-case: it is not meant to "
     "close a cycle, and it is not a best approximation.",
     "Wright, The Modal System of Arab and Persian Music (1978)"),
    ("Jing Fang 53", 53, 31, "Jing Fang (78-37 BCE), Han dynasty; Nicholas Mercator (17th c.); "
     "Ottoman-Turkish theory counts in 53 commas",
     "53 fifths miss 31 octaves by about 3.6 cents.",
     "Hou Hanshu, 'Lüli zhi' (on Jing Fang's 60 lü); Stillwell on Mercator"),
]


def cf(x, n=12):
    a = []
    for _ in range(n):
        t = math.floor(x)
        a.append(t)
        f = x - t
        if f < 1e-12:
            break
        x = 1 / f
    return a


def convergents(a):
    h0, h1, k0, k1 = 0, 1, 1, 0
    out = []
    for t in a:
        h0, h1 = h1, t * h1 + h0
        k0, k1 = k1, t * k1 + k0
        out.append(Fraction(h1, k1))
    return out


def semiconvergents(a):
    """Convergents plus the intermediate fractions between them, in order of denominator."""
    out = []
    h = [0, 1]
    k = [1, 0]
    for i, t in enumerate(a):
        lo = 1 if i else t
        for m in range(lo, t + 1):
            out.append(Fraction(m * h[-1] + h[-2], m * k[-1] + k[-2]))
        h.append(t * h[-1] + h[-2])
        k.append(t * k[-1] + k[-2])
    return sorted(set(out), key=lambda f: (f.denominator, f.numerator))


def best_approximations(x, qmax):
    """Fractions p/q (q <= qmax) closer to x than any fraction with a smaller denominator."""
    out, best = [], math.inf
    for q in range(1, qmax + 1):
        p = round(x * q)
        err = abs(x - p / q)
        if err < best - 1e-15:
            best = err
            out.append(Fraction(p, q))
    return out


def cents(octaves):
    return 1200 * octaves


def comma(q, p, x=FIFTH):
    """Gap, in cents, between q stacked fifths and p octaves."""
    return cents(q * x - p)


def analyse(x=FIFTH):
    a = cf(x)
    conv = convergents(a)
    semi = semiconvergents(a)
    best = best_approximations(x, 400)
    rows = []
    for name, q, p, trad, note, src in ATTESTED:
        f = Fraction(p, q)
        rows.append({
            "name": name, "q": q, "p": p, "tradition": trad, "note": note, "source": src,
            "convergent": f in conv, "semiconvergent": f in semi and f not in conv,
            "best_first_kind": f in best,
            "comma_cents": round(comma(q, p, x), 3),
            "step_error_cents": round(cents(x - p / q), 3),
        })
    return {"ratio": "log2(3/2)", "value": x, "cf": a,
            "convergents": [f"{f.numerator}/{f.denominator}" for f in conv if f.denominator <= 700],
            "best_approximations": [f"{f.numerator}/{f.denominator}" for f in best],
            "attested": rows,
            "pythagorean_comma_cents": round(cents(12 * x - 7), 4),
            "mercator_comma_cents": round(cents(53 * x - 31), 4)}


def thirds():
    """How well each attested division also renders the pure major third 5:4 (cents off)."""
    out = []
    for q in (5, 7, 12, 19, 31, 41, 53):
        steps = round(THIRD * q)
        out.append({"q": q, "steps": steps, "error_cents": round(cents(steps / q - THIRD), 2)})
    return out


def main(argv):
    r = analyse()
    if "--json" in argv:
        r["thirds"] = thirds()
        print(json.dumps(r, indent=1))
        return 0
    if "--markdown" in argv:
        print("| Scale | Notes | Fifths ≈ octaves | Convergent | Best of its size | Comma, cents |")
        print("|---|---:|---|---|---|---:|")
        for x in r["attested"]:
            kind = "yes" if x["convergent"] else ("semiconvergent" if x["semiconvergent"] else "no")
            print(f"| {x['name']} | {x['q']} | {x['q']} ≈ {x['p']} | {kind} | "
                  f"{'yes' if x['best_first_kind'] else 'no'} | {x['comma_cents']:+.2f} |")
        return 0
    print(f"log2(3/2) = {r['value']:.12f} = [{', '.join(map(str, r['cf']))}]")
    print("convergents:", ", ".join(r["convergents"]))
    print("best approximations (q <= 400):", ", ".join(r["best_approximations"]))
    print(f"Pythagorean comma {r['pythagorean_comma_cents']} cents; Mercator's comma {r['mercator_comma_cents']} cents")
    for x in r["attested"]:
        kind = "convergent" if x["convergent"] else ("semiconvergent" if x["semiconvergent"] else "neither")
        print(f"  {x['name']:<20} {x['q']:>3} notes  {kind:<15} best-of-size={x['best_first_kind']}  "
              f"comma {x['comma_cents']:+8.3f} c")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
