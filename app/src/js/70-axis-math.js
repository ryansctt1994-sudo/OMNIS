/* HERMETIC AXIS · mathematics. Pure and deterministic: no graph, no randomness, no network.
   Constructions for GEOMETRIA and interval arithmetic for HARMONIA. Every number here is a property of a
   construction or a ratio. None of them carries a meaning; meanings live in the graph, attributed to sources.
   Runs in the browser (window.LUX_AXIS_MATH) and in Node (module.exports), from the same file. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.LUX_AXIS_MATH = factory;
})(typeof self !== "undefined" ? self : this, function createAxisMath() {
  "use strict";
  const PHI = (1 + Math.sqrt(5)) / 2, R3 = Math.sqrt(3), TAU = 2 * Math.PI;
  const deg = (r) => (r * 180) / Math.PI;
  const round = (x, d = 6) => +x.toFixed(d);
  const m = (name, exact, value, note) => ({ name, exact, value: value === null ? null : round(value), note: note || null });
  const poly = (n, r = 1, rot = -Math.PI / 2) => Array.from({ length: n }, (_, k) => [r * Math.cos(rot + (TAU * k) / n), r * Math.sin(rot + (TAU * k) / n)]);
  const dist = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));

  // ---------------------------------------------------------------- symmetry, by brute force over the dihedral group D_n
  // Elements act on vertex indices: rotation by k, or reflection k - i. Returns the group order and which elements
  // preserve a given structure, so stated symmetry counts are checked rather than asserted.
  function dihedral(n) {
    const els = [];
    for (let k = 0; k < n; k++) { els.push({ name: `r${k}`, f: (i) => (i + k) % n }); els.push({ name: `s${k}`, f: (i) => (((k - i) % n) + n) % n }); }
    return els;
  }
  const setKey = (s) => [...s].sort((a, b) => a - b).join(",");
  const preserves = (g, family) => { const keys = new Set(family.map(setKey)); return family.every((s) => keys.has(setKey(s.map(g.f)))); };
  const fixesEach = (g, family) => family.every((s) => setKey(s.map(g.f)) === setKey(s));

  // ---------------------------------------------------------------- constructions
  function vesica() {
    const r = 1, c1 = [-r / 2, 0], c2 = [r / 2, 0], h = R3 * r;           // centres one radius apart
    const lensArea = (2 * Math.PI / 3 - R3 / 2) * r * r;
    return { id: "vesica-piscis", label: "Vesica piscis", symmetry: { group: "D2", order: 4 },
      shapes: [{ circle: [c1, r] }, { circle: [c2, r] }, { line: [[0, -h / 2], [0, h / 2]] }, { line: [c1, c2] }, { line: [c1, [0, h / 2]] }, { line: [c2, [0, h / 2]] }],
      measurements: [
        m("Lens height : width", "√3 : 1", h / r, "Two circles of radius r, each through the other's centre: the lens is r wide and √3·r tall."),
        m("Angle of the lens at each tip", "120°", 120),
        m("Lens area / r²", "2π/3 − √3/2", lensArea),
        m("Triangle formed by the centres and a tip", "equilateral, side r", dist(c1, [0, h / 2]) / r, "Every side equals r: ratio 1."),
      ] };
  }
  function flower(rings = 2) {
    // hexagonal lattice of equal circles, each centre on neighbours' circumferences
    const cs = [[0, 0]];
    for (let k = 1; k <= rings; k++) for (let s = 0; s < 6; s++) for (let j = 0; j < k; j++) {
      const a = (TAU * s) / 6, b = (TAU * (s + 2)) / 6;
      cs.push([k * Math.cos(a) + j * Math.cos(b), k * Math.sin(a) + j * Math.sin(b)].map((v) => round(v, 9)));
    }
    const count = cs.length, expected = 1 + 3 * rings * (rings + 1);
    // v0.5.1: incidence counted from coordinates, at every centre whose six neighbours are all present.
    // A circumference passes through a point at distance exactly r; a closed disc contains it at distance ≤ r.
    // A circle's own centre lies inside its disc but not on its circumference, so the two counts differ by one.
    const EPS = 1e-9, near = (a, b) => Math.abs(a - b) < EPS;
    const inner = cs.filter((c) => cs.filter((d) => near(dist(c, d), 1)).length === 6);
    const through = inner.map((c) => cs.filter((d) => near(dist(c, d), 1)).length);
    const inside = inner.map((c) => cs.filter((d) => dist(c, d) <= 1 + EPS).length);
    const one = (xs) => (xs.every((x) => x === xs[0]) ? xs[0] : null);
    return { id: "flower-of-life", label: rings === 1 ? "Seed of Life (7 circles)" : `Flower of Life (${count} circles)`, symmetry: { group: "D6", order: 12 },
      shapes: [...cs.map((c) => ({ circle: [c, 1] })), { circle: [[0, 0], rings + 1] }],
      measurements: [
        m("Circles", `1 + 3k(k+1) for k = ${rings} rings`, count, `Centred hexagonal number; the formula gives ${expected}.`),
        m("Distance between neighbouring centres / radius", "1", 1),
        m("Fully surrounded centres", "1 + 3(k−1)k", inner.length, "Centres whose six neighbouring circles are all drawn."),
        m("Circumferences passing through each fully surrounded centre", "6 (the six neighbours)", one(through),
          "Counted from coordinates: circles whose centre lies exactly one radius away."),
        m("Closed discs containing each fully surrounded centre", "7 (the six neighbours, plus its own circle)", one(inside),
          "Its own circle contains the centre but does not pass through it. Containment and incidence are different counts."),
        m("Angle between neighbouring centres, seen from a centre", "60°", 60),
      ] };
  }
  function star(n, k, id, label, extra) {
    const P = poly(n), lines = [];
    for (let i = 0; i < n; i++) lines.push({ line: [P[i], P[(i + k) % n]] });
    return { id, label, symmetry: { group: `D${n}`, order: 2 * n }, shapes: [{ circle: [[0, 0], 1] }, ...lines], measurements: extra(P) };
  }
  const pentagram = () => star(5, 2, "pentagram", "Pentagram {5/2}", (P) => {
    const side = dist(P[0], P[1]), diag = dist(P[0], P[2]);
    return [
      m("Diagonal : side of the pentagon", "φ = (1+√5)/2", diag / side, "The golden ratio, exactly."),
      m("φ² − φ − 1", "0", PHI * PHI - PHI - 1, "φ is the positive root of x² = x + 1."),
      m("Angle at each point of the star", "36°", 36),
      m("Unicursal (drawn in one stroke)", "yes: gcd(5, 2) = 1", 1),
    ];
  });
  const hexagram = () => {
    const c = star(6, 2, "hexagram", "Hexagram {6/2}", (P) => {
      const tri = dist(P[0], P[2]);
      return [
        m("Triangle side / circumradius", "√3", tri, "Each of the two equilateral triangles."),
        m("Inner hexagon side / circumradius", "√3/3 = 1/√3", tri / 3),
        m("Star area / one triangle's area", "4/3", 4 / 3, "The star is one triangle plus three small triangles, each a ninth of it."),
        m("Angle at each point", "60°", 60),
        m("Unicursal (drawn in one stroke)", "no: gcd(6, 2) = 2, so two separate triangles", 0),
      ];
    });
    return c;
  };

  // Platonic solids from coordinates; vertex, edge and face counts are computed, then checked against {p, q}
  function solids() {
    const sgn = [1, -1], perms = (v) => [[v[0], v[1], v[2]], [v[1], v[2], v[0]], [v[2], v[0], v[1]]];
    const cube = []; for (const a of sgn) for (const b of sgn) for (const c of sgn) cube.push([a, b, c]);
    const tetra = cube.filter((v) => v[0] * v[1] * v[2] > 0);
    const octa = []; for (const a of sgn) for (let i = 0; i < 3; i++) { const v = [0, 0, 0]; v[i] = a; octa.push(v); }
    const icosa = []; for (const a of sgn) for (const b of sgn) icosa.push(...perms([0, a, b * PHI]));
    const dodeca = [...cube]; for (const a of sgn) for (const b of sgn) dodeca.push(...perms([0, a / PHI, b * PHI]));
    const S = [["tetrahedron", "Tetrahedron", tetra, 3, 3, "tetrahedron", 24], ["cube", "Cube", cube, 4, 3, "octahedron", 48],
               ["octahedron", "Octahedron", octa, 3, 4, "cube", 48], ["dodecahedron", "Dodecahedron", dodeca, 5, 3, "icosahedron", 120],
               ["icosahedron", "Icosahedron", icosa, 3, 5, "dodecahedron", 120]];
    return S.map(([id, label, V, p, q, dual, order]) => {
      let min = Infinity; for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) min = Math.min(min, dist(V[i], V[j]));
      const E = []; for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) if (Math.abs(dist(V[i], V[j]) - min) < 1e-9) E.push([i, j]);
      const F = (2 * E.length) / p;                                     // each edge borders two faces of p edges
      const dihedralAngle = deg(2 * Math.asin(Math.cos(Math.PI / q) / Math.sin(Math.PI / p)));
      return { id, label, schlafli: [p, q], dual, vertices: V, edges: E, symmetry: { group: { 24: "full tetrahedral", 48: "full octahedral", 120: "full icosahedral" }[order], order },
        measurements: [m("Vertices", "V", V.length), m("Edges", "E", E.length), m("Faces", `F = 2E/${p}`, F),
          m("Euler characteristic", "V − E + F = 2", V.length - E.length + F), m("Schläfli symbol", `{${p}, ${q}}`, null, `${q} faces of ${p} sides meet at each vertex.`),
          m("Dihedral angle", "2·arcsin(cos(π/q) / sin(π/p))", dihedralAngle, "degrees"), m("Dual", dual, null)] };
    });
  }
  // Why exactly five: every {p, q} with p, q ≥ 3 whose angles leave room at a vertex, (p − 2)(q − 2) < 4
  const platonicCondition = () => { const out = []; for (let p = 3; p <= 12; p++) for (let q = 3; q <= 12; q++) if ((p - 2) * (q - 2) < 4) out.push([p, q]); return out; };

  // The ninefold lattice of CHOIR SYMBOLICA (README §4): nine vertices in Z/9Z, triads = residue classes mod 3
  function ninefold() {
    const n = 9, triads = [0, 1, 2].map((r) => [r, r + 3, r + 6]);
    const G = dihedral(n);
    const keepSet = G.filter((g) => preserves(g, triads)).length;      // the unlabelled set of three triangles
    const keepEach = G.filter((g) => fixesEach(g, triads)).length;     // each named triad, as a set
    const keepLabels = G.filter((g) => [...Array(n).keys()].every((i) => g.f(i) === i)).length;
    const P = poly(n);
    return { id: "ninefold", label: "Ninefold lattice (three triads)", symmetry: { group: "D9", order: G.length },
      shapes: [{ circle: [[0, 0], 1] }, ...triads.flatMap((t) => t.map((v, i) => ({ line: [P[v], P[t[(i + 1) % 3]]] })))],
      measurements: [m("Vertices", "9", n), m("Edges (within each triad)", "9", triads.length * 3), m("Triangles", "3", triads.length),
        m("Angle between neighbouring vertices", "40°", 360 / n), m("Central separation within a triad", "120°", 360 / 3),
        m("Symmetries of the nonagon", "|D9| = 18", G.length), m("…preserving the unlabelled set of triangles", "18", keepSet),
        m("…preserving each named triad as a set", "3", keepEach), m("…preserving every vertex label", "1 (the identity)", keepLabels)],
      triads };
  }

  function mandala144() {
    const n = 144, divisors = []; for (let d = 1; d <= n; d++) if (n % d === 0) divisors.push(d);
    const pts = Array.from({ length: n }, (_, k) => [Math.cos(-Math.PI / 2 + (TAU * k) / n), Math.sin(-Math.PI / 2 + (TAU * k) / n)]);
    // v0.5.1: two structures, two symmetry groups, both found by brute force over D144 acting on point indices.
    // The 144 points alone are preserved by all 288 elements. The construction as drawn marks every twelfth point and
    // joins the marked points by a {12/5} star; only the elements that send marked points to marked points survive.
    const G144 = dihedral(n), marked = Array.from({ length: 12 }, (_, i) => 12 * i);
    const star = marked.map((v, i) => [v, marked[(i + 5) % 12]]);
    const unmarked = G144.filter((g) => preserves(g, [Array.from({ length: n }, (_, k) => k)])).length;
    const keepMarks = G144.filter((g) => preserves(g, [marked])).length;
    const keepDrawn = G144.filter((g) => preserves(g, [marked]) && preserves(g, star)).length;
    return { id: "mandala-144", label: "144-point mandala",
      symmetry: { group: keepDrawn === 24 ? "D12" : `order ${keepDrawn}`, order: keepDrawn, of: "the construction as drawn: 12 marked points and the {12/5} star" },
      symmetries: { unmarked_points: unmarked, marked_points: keepMarks, as_drawn: keepDrawn },
      shapes: [{ circle: [[0, 0], 1] }, ...pts.map((p, k) => ({ dot: [p, k % 12 === 0 ? 0.018 : 0.008] })), ...poly(12).map((p, i, P) => ({ line: [p, P[(i + 5) % 12]] }))],
      measurements: [
        m("Symmetries of the 144 points, unmarked", "D144: 144 rotations + 144 reflections = 288", unmarked),
        m("…that also keep the 12 marked points marked", "D12: 12 rotations + 12 reflections = 24", keepMarks,
          "Distinguishing twelve points removes every symmetry that would move a marked point onto an unmarked one."),
        m("…that also keep the {12/5} star", "D12 = 24", keepDrawn, "Adding distinctions to a symmetric figure can only keep or shrink its symmetry group. That is a fact about the figure, not a principle about anything else."),m("Angle between neighbouring points", "360° / 144 = 2.5°", 360 / n), m("Prime factorisation", "144 = 2⁴ · 3²", 2 ** 4 * 3 ** 2),
        m("Number of divisors", "(4+1)(2+1) = 15", divisors.length), m("Regular polygons drawable from these points", `one per divisor ≥ 3: ${divisors.filter((d) => d >= 3).join(", ")}`, divisors.filter((d) => d >= 3).length),
        m("12 threads × 12", "144", 12 * 12), m("432 / 144", "3", 432 / 144, "Arithmetic only. GOD / LOGOS CANON §6.2: each mathematical subclaim of the 144/432 artifact must be checked individually; the artifact itself is not in the corpus.")],
      divisors };
  }

  // ---------------------------------------------------------------- HARMONIA: exact ratios, cents, frequencies
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  function ratio(s) {
    const m2 = /^\s*(\d{1,6})\s*(?:\/\s*(\d{1,6}))?\s*$/.exec(String(s));
    if (!m2) throw new Error(`not a ratio: ${s}`);
    const p = +m2[1], q = +(m2[2] || 1);
    if (!p || !q) throw new Error(`not a ratio: ${s}`);
    const g = gcd(p, q); return [p / g, q / g];
  }
  const rstr = ([p, q]) => (q === 1 ? `${p}` : `${p}/${q}`);
  const mul = (a, b) => { const p = a[0] * b[0], q = a[1] * b[1], g = gcd(p, q); return [p / g, q / g]; };
  const div = (a, b) => mul(a, [b[1], b[0]]);
  const cents = (r) => 1200 * Math.log2(r[0] / r[1]);
  function octaveReduce(r) { let [p, q] = r; while (p >= 2 * q) q *= 2; while (p < q) p *= 2; const g = gcd(p, q); return [p / g, q / g]; }
  const NOTES = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"];
  function nearestNote(f, a4 = 440) {
    const semis = 12 * Math.log2(f / a4), k = Math.round(semis), midi = 69 + k;
    return { name: NOTES[((midi % 12) + 12) % 12] + (Math.floor(midi / 12) - 1), cents_off: round((semis - k) * 100, 2), reference: `A4 = ${a4} Hz, twelve-tone equal temperament (a convention)` };
  }
  const SPEED = 343;                                                   // m/s in dry air at 20 °C
  // v0.5.1: every frequency is checked at the engine boundary: a finite number of hertz, greater than zero.
  // Nothing is coerced: a string, NaN, ±Infinity, zero or a negative number is rejected, never turned into null or NaN output.
  function hz(f, what = "frequency", max = Infinity) {
    if (typeof f !== "number" || !Number.isFinite(f)) throw new Error(`${what} must be a finite number of hertz`);
    if (!(f > 0)) throw new Error(`${what} must be greater than 0 Hz`);
    if (f > max) throw new Error(`${what} must be at most ${max} Hz`);
    return f;
  }
  const a4Of = (opts) => (opts && opts.a4 !== undefined ? hz(opts.a4, "reference A4") : 440);
  function interval(f1, r, opts = {}) {
    hz(f1, "fundamental", 20000);
    if (f1 < 1) throw new Error("fundamental must be between 1 and 20000 Hz");
    const R = typeof r === "string" ? ratio(r) : r;
    if (!Array.isArray(R) || R.length !== 2 || !R.every((v) => Number.isInteger(v) && v > 0)) throw new Error(`not a ratio: ${r}`);
    const f2 = (f1 * R[0]) / R[1]; opts = { ...opts, a4: a4Of(opts) };
    return { f1: round(f1, 4), ratio: rstr(R), f2: round(f2, 4), cents: round(cents(R), 3), octave_reduced: rstr(octaveReduce(R)),
      difference_hz: round(Math.abs(f2 - f1), 4), period_ms: [round(1000 / f1, 4), round(1000 / f2, 4)],
      wavelength_m: [round(SPEED / f1, 4), round(SPEED / f2, 4)], speed_of_sound: `${SPEED} m/s (dry air, 20 °C)`,
      notes: [nearestNote(f1, opts.a4), nearestNote(f2, opts.a4)],
      common_period_ms: round((1000 * R[1]) / f1, 4) };
  }
  function frequency(f, opts = {}) {
    hz(f); opts = { ...opts, a4: a4Of(opts) };
    return { hz: f, period_ms: round(1000 / f, 4), wavelength_m: round(SPEED / f, 4), speed_of_sound: `${SPEED} m/s (dry air, 20 °C)`,
             note: nearestNote(f, opts.a4), octaves: [-2, -1, 1, 2].map((k) => round(f * 2 ** k, 4)),
             audible: f >= 20 && f <= 20000 ? "within the nominal range of human hearing (20 Hz – 20 kHz)" : "outside the nominal range of human hearing" };
  }
  // Check the HARMONIA claims (README §5) on a given list of ratios
  function harmoniaChecks(list) {
    const R = list.map(ratio);
    const classes = new Set(R.map((r) => rstr(octaveReduce(r))));
    const triples = [0, 3, 6].map((i) => R.slice(i, i + 3).map((r) => rstr(div(r, R[i]))));
    return { ratios: R.map(rstr), distinct: new Set(R.map(rstr)).size, pitch_classes: classes.size, pitch_class_list: [...classes],
             triples_relative: triples, cents: R.map((r) => round(cents(r), 3)) };
  }
  // waveform samples for the sum of two sines (deterministic), t in ms
  function waveform(f1, f2, ms, n = 600) {
    hz(f1); hz(f2);
    if (typeof ms !== "number" || !Number.isFinite(ms) || !(ms > 0)) throw new Error("duration must be a finite number of milliseconds greater than 0");
    if (!Number.isInteger(n) || n < 2 || n > 100000) throw new Error("sample count must be an integer from 2 to 100000");
    const out = []; for (let i = 0; i < n; i++) { const t = (ms * i) / (n - 1) / 1000; out.push(round((Math.sin(TAU * f1 * t) + Math.sin(TAU * f2 * t)) / 2, 5)); }
    return out;
  }

  return { PHI, constructions: { vesica, flower, pentagram, hexagram, ninefold, mandala144 }, solids, platonicCondition, dihedral,
           ratio, rstr, cents, octaveReduce, interval, frequency, hz, harmoniaChecks, waveform, nearestNote, gcd };
});
