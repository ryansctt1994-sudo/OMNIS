#!/usr/bin/env python3
"""Mathematics behind the Observatory of Mysteries (observatory/mysteries.html).

  python3 mythos/tools/mysteries.py         # the headline numbers
  python3 mythos/tools/mysteries.py --json

The page computes the same things in JavaScript; the tests in test_mythos.py
pin these Python versions so the two can be compared.

1. Nebra: the angle between the summer and winter solstice points on the
   horizon, for a latitude and an epoch (Earth's tilt changes slowly).
2. Oumuamua: the largest push sunlight-driven outgassing can give a body,
   against the push observed. Only the thinnest dimension matters.
3. Girih: a Penrose rhomb tiling from de Bruijn's pentagrid, and a periodic
   arrangement of Penrose discs on a lattice (Makovicky's reading). A
   translation test tells them apart: a periodic pattern maps onto itself
   exactly; a quasiperiodic one only ever nearly.
"""
import json
import math
import sys

# --- 1. Nebra horizon arcs -------------------------------------------------

def obliquity(year):
    """Mean obliquity in degrees, Laskar (1986), valid for +-10,000 years. year is astronomical (1 BCE = 0)."""
    t = (year - 2000) / 10000.0
    c = [84381.448, -4680.93, -1.55, 1999.25, -51.38, -249.67, -39.05, 7.12, 27.87, 5.79, 2.45]
    return sum(k * t ** i for i, k in enumerate(c)) / 3600.0


def horizon_azimuth(lat, dec, alt=0.0):
    """Azimuth from north (degrees) where a body of declination dec crosses altitude alt."""
    p, d, h = map(math.radians, (lat, dec, alt))
    x = (math.sin(d) - math.sin(p) * math.sin(h)) / (math.cos(p) * math.cos(h))
    return math.degrees(math.acos(max(-1.0, min(1.0, x))))


def solstice_span(lat, year, alt=-0.83):
    """Angle along the horizon between the summer and winter solstice risings (or settings).
    alt = -0.83 deg: the Sun's upper limb at the horizon with standard refraction."""
    e = obliquity(year)
    return horizon_azimuth(lat, -e, alt) - horizon_azimuth(lat, e, alt)


def latitude_for_span(span, year, alt=-0.83):
    lo, hi = 0.0, 65.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if solstice_span(mid, year, alt) < span:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

# --- 2. Oumuamua energy budget ----------------------------------------------

SOLAR = 1361.0          # W m^-2 at 1 au
OBSERVED_A1 = 4.92e-6   # m s^-2 at 1 au, falling as r^-2 (Micheli et al. 2018)
VOLATILES = {           # latent heat (J/kg) and typical outflow speed (m/s): order-of-magnitude values
    "H2O": (2.8e6, 400.0),
    "CO": (2.9e5, 300.0),
    "N2": (2.5e5, 300.0),
    "H2": (4.5e5, 1000.0),
}


def energy_limited_accel(thin_m, density, volatile, albedo=0.1, r_au=1.0):
    """Largest acceleration sublimation can give an ellipsoid whose thinnest axis is thin_m,
    if every joule of absorbed sunlight goes into sublimation and all gas leaves sunward-back.
    For an ellipsoid a x b x c lit on its broad face: area pi*a*b/4, volume pi*a*b*c/6,
    so a = 1.5 (1-A) F v / (L rho c): the long axes cancel."""
    L, v = VOLATILES[volatile]
    return 1.5 * (1 - albedo) * SOLAR / r_au ** 2 * v / (L * density * thin_m)


MOLAR = {"H2O": 0.018, "CO": 0.028, "N2": 0.028, "H2": 0.002}  # kg/mol
WATER_LIMIT = 4e23  # molecules/s, upper limit on water production (Sekanina 2019, arXiv:1905.00935)


def required_production(dims, density, volatile, accel=OBSERVED_A1):
    """Molecules per second a body of axes dims (m) must shed, at the gas's outflow speed, to feel accel."""
    a, b, c = dims
    mass = density * math.pi / 6 * a * b * c
    kg_s = accel * mass / VOLATILES[volatile][1]
    return kg_s / MOLAR[volatile] * 6.02214076e23


def sail_area_to_mass(accel=OBSERVED_A1, reflect=1.0):
    """Area-to-mass (m^2/kg) radiation pressure needs to give accel at 1 au."""
    return accel / ((1 + reflect) * SOLAR / 299792458.0)

# --- 3. Girih: pentagrid and the translation test ---------------------------

E5 = [(math.cos(2 * math.pi * j / 5), math.sin(2 * math.pi * j / 5)) for j in range(5)]
GAMMA = (0.1, 0.2, -0.3, 0.15, -0.15)  # generic offsets summing to 0: a Penrose tiling


def penrose_vertices(n=6, gamma=GAMMA):
    """Vertices of the rhomb tiling dual to de Bruijn's pentagrid, lines k = -n..n."""
    pts = set()
    for r in range(5):
        for s in range(r + 1, 5):
            (a1, a2), (b1, b2) = E5[r], E5[s]
            det = a1 * b2 - a2 * b1
            for kr in range(-n, n + 1):
                for ks in range(-n, n + 1):
                    cr, cs = kr - gamma[r], ks - gamma[s]
                    zx, zy = (cr * b2 - cs * a2) / det, (a1 * cs - b1 * cr) / det
                    K = [math.ceil(zx * E5[j][0] + zy * E5[j][1] + gamma[j]) for j in range(5)]
                    for dr in (0, 1):
                        for ds in (0, 1):
                            K[r], K[s] = kr + dr, ks + ds
                            x = sum(K[j] * E5[j][0] for j in range(5))
                            y = sum(K[j] * E5[j][1] for j in range(5))
                            pts.add((round(x, 6), round(y, 6)))
    return sorted(pts)


def periodic_discs(disc_r=2.6, period=6.0, reach=3):
    """Makovicky's reading: one Penrose disc repeated on a periodic (hexagonal) lattice."""
    disc = [p for p in penrose_vertices(5) if math.hypot(*p) <= disc_r]
    u, w = (period, 0.0), (period / 2, period * math.sqrt(3) / 2)
    pts = set()
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            ox, oy = i * u[0] + j * w[0], i * u[1] + j * w[1]
            for x, y in disc:
                pts.add((round(x + ox, 6), round(y + oy, 6)))
    return sorted(pts)


def match_fraction(pts, t, region=6.0, eps=0.12):
    """Share of points within `region` of the origin that land on another point after shifting by t."""
    grid = {}
    for x, y in pts:
        grid.setdefault((round(x / eps), round(y / eps)), []).append((x, y))

    def near(x, y):
        gx, gy = round(x / eps), round(y / eps)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for px, py in grid.get((gx + dx, gy + dy), ()):
                    if math.hypot(px - x, py - y) < eps:
                        return True
        return False

    inside = [p for p in pts if math.hypot(*p) <= region]
    return sum(1 for x, y in inside if near(x + t[0], y + t[1])) / len(inside)


def best_translation(pts, min_len=1.5, max_len=8.0, region=6.0):
    """Best non-trivial translation among vertex-to-vertex vectors from the vertex nearest the centre."""
    c = min(pts, key=lambda p: math.hypot(*p))
    best = (0.0, None)
    for p in pts:
        t = (p[0] - c[0], p[1] - c[1])
        if min_len <= math.hypot(*t) <= max_len:
            f = match_fraction(pts, t, region)
            if f > best[0]:
                best = (f, t)
    return best


# ---------- Hypogeum: equal steps or equal ratios? ----------
# Nine prominent peaks of the Hypogeum middle level (Wolfe, Swanson, Till 2020,
# JAS Reports 34, 102623; read in arXiv:2010.13697, section 3).
WOLFE_PEAKS = (37.2, 41.0, 46.1, 50.4, 57.1, 64.3, 72.7, 81.8, 92.5)


def _cv(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5 / m


def spacing(freqs):
    """Unevenness (coefficient of variation) of the steps, in Hz and in log-ratio."""
    f = sorted(freqs)
    return {"hz": _cv([b - a for a, b in zip(f, f[1:])]),
            "ratio": _cv([math.log(b / a) for a, b in zip(f, f[1:])])}


def ladder_fit(freqs):
    """RMS error (Hz) of the best equal-step and equal-ratio ladders."""
    f = list(freqs)
    n = list(range(len(f)))

    def lin(y):
        mx, my = sum(n) / len(n), sum(y) / len(y)
        b = sum((i - mx) * (v - my) for i, v in zip(n, y)) / sum((i - mx) ** 2 for i in n)
        return [my + b * (i - mx) for i in n]
    rms = lambda p: (sum((a - b) ** 2 for a, b in zip(p, f)) / len(f)) ** 0.5  # noqa: E731
    return {"equal_step": rms(lin(f)), "equal_ratio": rms([math.exp(v) for v in lin([math.log(x) for x in f])])}


def pick_chance(k, trials=4000, seed=99):
    """Chance that, among k random peaks between the measured ends, the seven
    nearest to an even ratio ladder are as even (in ratio) as the measured set."""
    import random
    rng = random.Random(seed)
    lo, hi = math.log(WOLFE_PEAKS[0]), math.log(WOLFE_PEAKS[-1])
    s, obs, hit = (hi - lo) / 8, spacing(WOLFE_PEAKS)["ratio"], 0
    for _ in range(trials):
        c = [rng.uniform(lo, hi) for _ in range(k)]
        p = [lo] + [min(c, key=lambda v: abs(v - (lo + j * s))) for j in range(1, 8)] + [hi]
        if all(b > a for a, b in zip(p, p[1:])) and _cv([b - a for a, b in zip(p, p[1:])]) <= obs:
            hit += 1
    return hit / trials


def summary():
    s16, s06 = solstice_span(51.28, -1599), solstice_span(51.28, -599)
    return {
        "nebra": {"lat": 51.28, "span_1600bce": round(s16, 2), "span_600bce": round(s06, 2),
                  "date_effect_deg": round(s06 - s16, 2),
                  "lat_for_82_at_1600bce": round(latitude_for_span(82.0, -1599), 2),
                  "obliquity_1600bce": round(obliquity(-1599), 3), "obliquity_600bce": round(obliquity(-599), 3)},
        "oumuamua": {"observed": OBSERVED_A1,
                     "h2o_max_thin_40m_rho500": energy_limited_accel(40, 500, "H2O"),
                     "h2o_thickest_allowed_rho500": round(energy_limited_accel(1, 500, "H2O") / OBSERVED_A1, 1),
                     "n2_max_thin_7_5m_rho1000": energy_limited_accel(7.5, 1000, "N2"),
                     "h2o_needed_240x40x40_rho500": required_production((240, 40, 40), 500, "H2O"),
                     "h2o_needed_over_limit": round(required_production((240, 40, 40), 500, "H2O") / WATER_LIMIT),
                     "sail_area_to_mass": round(sail_area_to_mass(), 3)},
        "girih": {"penrose_best": round(best_translation(penrose_vertices(7))[0], 3),
                  "periodic_best": round(best_translation(periodic_discs())[0], 3)},
        "hypogeum": {"peaks": WOLFE_PEAKS, **{k: round(v, 3) for k, v in spacing(WOLFE_PEAKS).items()},
                     **{k: round(v, 2) for k, v in ladder_fit(WOLFE_PEAKS).items()},
                     "pick_chance": {k: round(pick_chance(k), 3) for k in (15, 20, 30, 40)}},
    }


if __name__ == "__main__":
    s = summary()
    print(json.dumps(s, indent=1) if "--json" in sys.argv else s)
