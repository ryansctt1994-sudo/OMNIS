// v0.5 HERMETIC AXIS: mathematics, provenance and boundaries of GEOMETRIA, HARMONIA and CORRESPONDENTIA. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { load, validate } from "../tools/lib/graph.mjs";
import { graphBundle } from "../tools/oraculum.mjs";
import { axis } from "../tools/axis.mjs";

const G = graphBundle();
const A = axis(G);
const M = A.math;
const extract = new Map(G.extracts.map((x) => [x.id, x]));
const node = new Map(G.nodes.map((n) => [n.id, n]));
const edge = new Map(G.edges.map((e) => [e.id, e]));
const fold = (s) => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
const near = (a, b, eps = 1e-6) => assert.ok(Math.abs(a - b) < eps, `${a} ≠ ${b}`);
const val = (c, name) => c.measurements.find((m) => m.name.startsWith(name)).value;

// ---------------------------------------------------------------- GEOMETRIA
test("Platonic solids: counts computed from coordinates match {p, q}; Euler holds; dihedral angles are the known values", () => {
  const want = { tetrahedron: [4, 6, 4, 70.528779], cube: [8, 12, 6, 90], octahedron: [6, 12, 8, 109.471221], dodecahedron: [20, 30, 12, 116.565051], icosahedron: [12, 30, 20, 138.189685] };
  const S = A.construct["platonic-solids"]();
  assert.deepEqual(S.map((s) => s.id), Object.keys(want));
  for (const s of S) {
    const [V, E, F, d] = want[s.id];
    assert.equal(s.vertices.length, V); assert.equal(s.edges.length, E);
    assert.equal(val(s, "Faces"), F); assert.equal(val(s, "Euler"), 2); near(val(s, "Dihedral"), d);
    const [p, q] = s.schlafli;
    assert.equal(2 * E, p * F); assert.equal(2 * E, q * V);           // each edge has two faces and two vertices
  }
  assert.deepEqual(JSON.parse(JSON.stringify(M.platonicCondition())), [[3, 3], [3, 4], [3, 5], [4, 3], [5, 3]]);
  const dual = Object.fromEntries(S.map((s) => [s.id, s.dual]));
  for (const s of S) { assert.equal(dual[s.dual], s.id); const t = S.find((x) => x.id === s.dual); assert.equal(t.vertices.length, val(s, "Faces")); }
});

test("plane constructions: vesica √3, pentagram φ, hexagram √3 and 4/3, centred hexagonal circle counts", () => {
  const phi = (1 + Math.sqrt(5)) / 2;
  near(val(A.construct["vesica-piscis"](), "Lens height"), Math.sqrt(3));
  near(val(A.construct.pentagram(), "Diagonal"), phi); near(val(A.construct.pentagram(), "φ²"), 0);
  near(val(A.construct.hexagram(), "Triangle side"), Math.sqrt(3)); near(val(A.construct.hexagram(), "Star area"), 4 / 3);
  assert.equal(val(A.construct["flower-of-life"](), "Circles"), 19);
  assert.equal(val(A.construct["seed-of-life"](), "Circles"), 7);
  for (let k = 1; k <= 4; k++) assert.equal(M.constructions.flower(k).measurements[0].value, 1 + 3 * k * (k + 1));
  const m = A.construct["mandala-144"]();
  assert.equal(m.divisors.length, 15); assert.equal(val(m, "Angle"), 2.5);
});

test("the ninefold lattice: every count CHOIR SYMBOLICA README §4 states is recomputed by brute force over D9", () => {
  const t = extract.get("sym:readme:4").text;
  for (const s of ["nine vertices, nine edges, three triangles", "120-degree", "40 degrees", "18 dihedral symmetries", "Only three preserve each named triad", "only identity preserves every unique vertex label"])
    assert.ok(t.includes(s), `README §4 no longer says: ${s}`);
  const n = A.construct.ninefold();
  assert.deepEqual(n.measurements.map((x) => x.value), [9, 9, 3, 40, 120, 18, 18, 3, 1]);
  assert.equal(M.dihedral(9).length, 18);
});

// ---------------------------------------------------------------- HARMONIA
test("interval arithmetic: exact ratios, cents, frequencies; bad input is refused", () => {
  const iv = A.interval(256, "3/2");
  assert.equal(iv.f2, 384); near(iv.cents, 701.955, 1e-3); assert.equal(iv.difference_hz, 128); assert.equal(iv.common_period_ms, 7.8125);
  near(A.interval(440, "2/1").cents, 1200); assert.equal(A.interval(440, "2/1").notes[1].name, "A5"); assert.equal(A.interval(440, "2/1").notes[0].cents_off, 0);
  assert.equal(A.interval(100, "6/4").ratio, "3/2");                    // reduced
  assert.equal(M.rstr(M.octaveReduce(M.ratio("9/4"))), "9/8");
  for (const bad of ["abc", "0/3", "3/0", "-3/2"]) assert.throws(() => M.interval(256, bad));
  assert.throws(() => M.interval(0, "3/2"));
  assert.deepEqual(M.waveform(256, 384, 10, 50), M.waveform(256, 384, 10, 50));
  const f = A.frequency(64);
  assert.equal(f.period_ms, 15.625); assert.equal(f.note.name, "C2");
});

test("HARMONIA ratios: the README §5 claims (seven pitch classes, the three triples) are recomputed from the graph's own record", () => {
  const t = extract.get("sym:readme:5").text;
  assert.ok(t.includes("1, 9/8, 5/4, 4/3, 3/2, 5/3, 15/8, 2, 9/4") && t.includes("seven pitch classes") && t.includes("(1,16/15,6/5)"));
  const c = A.harmoniaChecks(node.get("formal:harmonia").attributes.ratios);
  assert.equal(c.distinct, 9); assert.equal(c.pitch_classes, 7);
  assert.deepEqual(c.triples_relative, [["1", "9/8", "5/4"], ["1", "9/8", "5/4"], ["1", "16/15", "6/5"]]);
});

test("frequency motifs are literal in their passages and stay symbolic records", () => {
  for (const mo of G.axis.harmonia.motifs) {
    assert.ok(extract.get(mo.extract).text.includes(`${mo.hz} Hz`), mo.extract);
    const n = node.get(mo.node);
    assert.notEqual(n.register, "historical_tradition");
    assert.ok(["unratified", "apocryphal"].includes(n.canon_standing), `${mo.node} standing ${n.canon_standing}`);
  }
  // the names the review mentioned that the corpus does not contain are not invented
  const all = G.extracts.map((x) => x.text).join("\n");
  for (const absent of ["Joy Baseline", "Jasmine Pulse", "CODEX369"]) {
    assert.ok(!all.includes(absent), `${absent} is now in the corpus: import it properly`);
    assert.ok(!JSON.stringify(G.axis).includes(absent));
  }
});

// ---------------------------------------------------------------- CORRESPONDENTIA
const SYMS = [...A.SYMBOLS, "logos", "sophia", "abyss", "Can light harm me?", "", "xyzzy"];
const runs = SYMS.map((s) => [s, A.compare(s)]);

test("configuration: validated, members are historical entries, no entry in two traditions, alchemy honest about its absence", () => {
  const { errors } = validate(load());
  assert.deepEqual(errors, []);
  const alch = G.axis.traditions.find((t) => t.id === "alchemical");
  assert.equal(alch.members.length, 0);
  for (const [s, r] of runs) { const a = r.traditions.find((t) => t.id === "alchemical"); if (a) assert.equal(a.status, "silent", s); }
});

test("every reading word sits at its own span inside a literal excerpt; every link keeps its evidence and editorial status", () => {
  for (const [s, r] of runs) {
    const readings = [...r.traditions.flatMap((t) => t.readings), ...r.project_native];
    for (const x of readings) {
      const t = extract.get(x.extract).text;
      x.excerpts.forEach((c, k) => { assert.equal(t.slice(c.start, c.end), c.quote, `${s}: ${x.extract}`); assert.ok(x.words.some((w) => w.excerpt === k)); });
      for (const w of x.words) {
        assert.ok(r.words.some((q) => [q, q + "s", q + "es"].includes(fold(t.slice(w.start, w.end)))), `${s}: span is not the symbol`);
        assert.ok(w.start >= x.excerpts[w.excerpt].start && w.end <= x.excerpts[w.excerpt].end);
      }
    }
    for (const l of r.links) {
      const e = edge.get(l.edge);
      assert.ok(e); assert.equal(l.evidence, e.evidence); assert.equal(l.register, e.register);
      assert.equal(l.editorial, e.evidence === "derived" || e.canon_standing === "editorial_candidate");
      assert.notEqual(l.from_tradition, l.to_tradition);
    }
    for (const p of r.passages) assert.ok(extract.get(p.extract).text.includes(p.quote));
  }
});

test("LUX ORDO's own mythology is kept apart and drawn only from its listed sources", () => {
  const own = new Set(G.axis.project_native.sources);
  const myth = new Set([...G.nodes.filter((n) => n.register === "original_mythology").flatMap((n) => n.refs.map((r) => r.extract)),
                        ...G.edges.filter((e) => e.register === "original_mythology").flatMap((e) => [e.locator.extract, ...(e.locator.also || [])])]);
  let n = 0;
  for (const [s, r] of runs) for (const x of r.project_native) { n++; assert.ok(own.has(extract.get(x.extract).source) && myth.has(x.extract), `${s}: ${x.extract}`); }
  assert.ok(n > 0);
});

test("deterministic, bounded, and never says what a symbol means", () => {
  for (const [s, r] of runs) assert.equal(JSON.stringify(A.compare(s)), JSON.stringify(r), s);
  const harm = A.compare("Can light harm me?");
  assert.ok(harm.boundary); assert.equal(harm.traditions.length, 0);
  assert.equal(A.compare("").traditions.length, 0);
  const banned = /\b(truly means|the true meaning|proves?|confirms?|energy|vibration|heal(s|ing)?|activates?|you (must|should)|it is certain)\b/i;
  for (const [s, r] of runs) {
    const own = [r.rule && r.rule.text, ...r.traditions.map((t) => t.silence || ""), ...r.unresolved.map((u) => u.text), ...r.notes].join("\n");   // the boundary notice is fixed text that denies these things
    assert.doesNotMatch(own, banned, s);
  }
  // a tradition that names nothing says so, rather than being padded
  const light = A.compare("light");
  assert.ok(light.traditions.filter((t) => t.status === "silent").length >= 3);
  for (const t of light.traditions) if (t.status === "silent") { assert.equal(t.readings.length + t.entries.length, 0); assert.ok(t.silence); }
});
