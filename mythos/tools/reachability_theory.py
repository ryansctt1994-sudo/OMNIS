#!/usr/bin/env python3
"""EPISTEMIC REACHABILITY: exact formulas (REACHABILITY_NOTES.md) and an independent check by simulation.

A source turns good at rate lam and bad at rate mu. An agent using it sees at once when it goes bad,
and closes. While closed it probes at rate eps; a probe costs c, plus h if the source is bad.
Use of a good source is worth g per unit time.
"""
import math

import numpy as np


def value(eps, lam, mu, g, c, h=0.0, false=0.0):
    """Long-run gain over never asking. `false`: rate at which a good source is wrongly abandoned."""
    pg, pb, nu = lam / (lam + mu), mu / (lam + mu), mu + false
    return eps * (g * pg - c * pg * nu - (c + h) * pb * (eps + nu)) / (eps + nu)


def worth_asking(lam, mu, g, c, h=0.0, false=0.0):
    pg = lam / (lam + mu)
    return pg * g / (mu + false) > c + h * (1 - pg)


def eps_max(lam, mu, g, c, h=0.0, false=0.0):
    pg, pb, nu = lam / (lam + mu), mu / (lam + mu), mu + false
    return max(0.0, (g * pg - c * pg * nu) / ((c + h) * pb) - nu)


def eps_star(lam, mu, g, c, h=0.0, false=0.0):
    nu = mu + false
    return nu * (math.sqrt(1 + eps_max(lam, mu, g, c, h, false) / nu) - 1)


def periodic_value(T, lam, mu, g, c, h=0.0):
    """Probe every T while closed (belief restarts at 'bad' after each failure)."""
    pg, s = lam / (lam + mu), lam + mu
    p = pg * (1 - math.exp(-s * T))
    # one cycle: Geometric(p) probes, then an open spell of mean 1/mu
    return (g / mu - c / p - h * (1 - p) / p) / (T / p + 1 / mu)


def best_periodic(lam, mu, g, c, h=0.0):
    Ts = np.exp(np.linspace(math.log(1e-3 / (lam + mu)), math.log(50 / (lam + mu)), 4000))
    v = [periodic_value(T, lam, mu, g, c, h) for T in Ts]
    i = int(np.argmax(v))
    return Ts[i], v[i]


def simulate(eps, lam, mu, g, c, h, T, rng):
    """Event-by-event simulation of the memoryless prober."""
    t = pay = 0.0
    good = open_ = False
    while t < T:
        rate = (mu if good else lam) + (0 if open_ else eps)
        dt = rng.exponential(1 / rate)
        t += dt
        pay += g * dt * open_
        if not open_ and rng.random() < eps / rate:
            pay -= c + (0 if good else h)
            open_ = good
        else:
            good = not good
            open_ = open_ and good
    return pay / t


if __name__ == "__main__":
    rng = np.random.default_rng(20290101)
    worst = 0
    for _ in range(8):
        lam, mu = 10 ** rng.uniform(-2, -0.5, 2)
        g, c, h, e = rng.uniform(.5, 2), rng.uniform(.1, 2), rng.uniform(0, 2), 10 ** rng.uniform(-2, .5)
        reps = [simulate(e, lam, mu, g, c, h, 4e4, rng) for _ in range(6)]
        z = (np.mean(reps) - value(e, lam, mu, g, c, h)) / (np.std(reps, ddof=1) / 6 ** .5)
        worst = max(worst, abs(z))
        print(f"lam {lam:.3f} mu {mu:.3f} eps {e:.3f}: formula {value(e, lam, mu, g, c, h):+.4f} simulated {np.mean(reps):+.4f} z {z:+.1f}")
    bad = signs = 0
    ratios = []
    for _ in range(3000):
        lam, mu = 10 ** rng.uniform(-3, 0, 2)
        g, c, h = 1, 10 ** rng.uniform(-2, 3), 10 ** rng.uniform(-2, 3) * rng.integers(0, 2)
        grid = np.exp(np.linspace(-14, 9, 3000))
        v = value(grid, lam, mu, g, c, h)
        w = worth_asking(lam, mu, g, c, h)
        signs += (v.max() > 0) != w
        if w:
            bad += v.max() > value(eps_star(lam, mu, g, c, h), lam, mu, g, c, h) * (1 + 1e-9)
    for _ in range(150):
        lam, mu = 10 ** rng.uniform(-3, 0, 2)
        c, h = 10 ** rng.uniform(-2, 2), 10 ** rng.uniform(-2, 2) * rng.integers(0, 2)
        _, vp = best_periodic(lam, mu, 1, c, h)
        if worth_asking(lam, mu, 1, c, h):
            ratios.append(value(eps_star(lam, mu, 1, c, h), lam, mu, 1, c, h) / vp)
        else:
            signs += vp > 1e-12
    print("optimum beaten on grid:", bad, "| threshold sign errors:", signs)
    print("random probing / best regular probing: min %.3f median %.3f max %.3f" % (min(ratios), np.median(ratios), max(ratios)))
