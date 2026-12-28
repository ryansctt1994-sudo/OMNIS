#!/usr/bin/env python3
"""What n silences can show. Exact fractions, no simulation. Used by research/noesis/EXPEDITION_002_THE_GOD_WHO_IS_SILENT.md.

Hypothesis H: there is one who may answer; each call is answered with an unknown chance r.
Rival N: there is no one; no call is answered.
"""
from fractions import Fraction as F


def odds_factor(n, w=F(0)):
    """How far n silences multiply the odds of H against N, when r is 0 with chance w and otherwise uniform on [0,1]."""
    return w + (1 - w) * F(1, n + 1)          # integral of (1-r)^n


def mean_answer_chance(n, w=F(0)):
    """What H, if kept, now expects of the next call."""
    return (1 - w) * F(1, (n + 1) * (n + 2)) / odds_factor(n, w)


def check():
    # brute check of the integral by the midpoint rule, and the symmetry between answer and silence
    for n in (1, 5, 30):
        m = 20000
        assert abs(sum((1 - (i + .5) / m) ** n for i in range(m)) / m - float(odds_factor(n))) < 1e-6
    for p in range(1, 20):                    # chance of an answer if H
        for q in range(1, 20):                # chance of a seeming answer if N
            assert (p > q) == (20 - p < 20 - q)
    return True


if __name__ == "__main__":
    check()
    for w in (F(0), F(1, 5)):
        print("chance that H never answers:", w)
        for n in (1, 10, 100, 1000):
            print(n, "odds x", float(odds_factor(n, w)), " next call answered:", float(mean_answer_chance(n, w)))
    print("fixed r=0.1, 100 silences: odds x", .9 ** 100)
