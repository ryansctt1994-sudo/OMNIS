// v0.5.1: regression tests for the three mathematical findings of the independent v0.5 examination.
// Each test recomputes the reviewer's observation from scratch, with its own geometry, rather than trusting the engine's counters.
import { test } from "node:test";
import assert from "node:assert/strict";
import { graphBundle } from "../tools/oraculum.mjs";
import { axis } from "../tools/axis.mjs";

const A = axis(graphBundle());
const M = A.math;
const row = (c, prefix) => {
  const r = c.measurements.find((m) => m.name.startsWith(prefix));
  assert.ok(r, `no measurement starting “${prefix}” in ${c.id}`);
  return r;
};

test("Flower of Life: six circumferences pass through a fully surrounded centre; seven closed discs contain it", () => {
  for (let rings = 1; rings <= 4; rings++) {
    const c = M.constructions.flower(rings);
    const centres = c.shapes.filter((s) => s.circle && s.circle[1] === 1).map((s) => s.circle[0]);
    const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
    const surrounded = centres.filter((p) => centres.filter((q) => Math.abs(d(p, q) - 1) < 1e-9).length === 6);
    assert.equal(surrounded.length, 1 + 3 * (rings - 1) * rings, `rings=${rings}`);
    for (const p of surrounded) {
      assert.equal(centres.filter((q) => Math.abs(d(p, q) - 1) < 1e-9).length, 6);   // circumference incidence
      assert.equal(centres.filter((q) => d(p, q) <= 1 + 1e-9).length, 7);              // closed-disc containment
    }
    assert.equal(row(c, "Circumferences passing through").value, 6);
    assert.equal(row(c, "Closed discs containing").value, 7);
    assert.equal(row(c, "Fully surrounded centres").value, surrounded.length);
    // the v0.5 wording, which conflated the two, is gone
    assert.ok(!c.measurements.some((m) => /^Circles through each inner centre/.test(m.name)));
    assert.ok(!c.measurements.some((m) => m.value === 7 && /through/i.test(m.name)));
  }
});

test("144-point mandala: D144 (288) for the unmarked points, D12 (24) for the construction as drawn", () => {
  const c = A.construct["mandala-144"]();
  // independent enumeration over rotations and reflections of 144 indices
  const n = 144, marked = new Set(Array.from({ length: 12 }, (_, i) => 12 * i));
  const els = [];
  for (let k = 0; k < n; k++) { els.push((i) => (i + k) % n); els.push((i) => (((k - i) % n) + n) % n); }
  const all = els.filter((f) => new Set(Array.from({ length: n }, (_, i) => f(i))).size === n).length;
  const keep = els.filter((f) => [...marked].every((i) => marked.has(f(i)))).length;
  const star = new Set([...marked].map((v) => [v, (v + 60) % n].sort((a, b) => a - b).join("-")));
  const keepStar = els.filter((f) => [...marked].every((i) => marked.has(f(i))) &&
    [...star].every((e) => star.has(e.split("-").map((v) => f(+v)).sort((a, b) => a - b).join("-")))).length;
  assert.deepEqual([all, keep, keepStar], [288, 24, 24]);
  assert.equal(row(c, "Symmetries of the 144 points, unmarked").value, 288);
  assert.equal(row(c, "…that also keep the 12 marked points").value, 24);
  assert.equal(row(c, "…that also keep the {12/5} star").value, 24);
  assert.deepEqual(c.symmetry, { group: "D12", order: 24, of: "the construction as drawn: 12 marked points and the {12/5} star" });
  // the drawing really does mark exactly every twelfth point, larger than the rest
  const dots = c.shapes.filter((s) => s.dot);
  assert.equal(dots.length, 144);
  assert.deepEqual(dots.map((s, k) => (s.dot[1] > 0.01 ? k : -1)).filter((k) => k >= 0), [...marked]);
});

test("HARMONIA: nonfinite, zero, negative and non-number frequencies are rejected at the engine boundary", () => {
  const bad = [0, -0, -1, -440, NaN, Infinity, -Infinity, "440", null, undefined, {}, [440], true];
  for (const f of bad) {
    assert.throws(() => M.frequency(f), /hertz|greater than 0/, `frequency(${String(f)})`);
    assert.throws(() => M.interval(f, "3/2"), /fundamental/, `interval(${String(f)})`);
    assert.throws(() => M.waveform(f, 440, 10), /hertz|greater than 0/);
    assert.throws(() => M.waveform(440, f, 10), /hertz|greater than 0/);
  }
  assert.throws(() => M.interval(20001, "3/2"), /at most 20000/);
  assert.throws(() => M.interval(0.5, "3/2"), /between 1 and 20000/);
  for (const r of [[0, 1], [3, 0], [-3, 2], [1.5, 1], [NaN, 1], [3], "x"]) assert.throws(() => M.interval(256, r), /not a ratio/);
  for (const a4 of [0, -440, NaN, Infinity]) assert.throws(() => M.frequency(440, { a4 }), /reference A4/);
  assert.throws(() => M.waveform(440, 660, 0), /duration/);
  assert.throws(() => M.waveform(440, 660, 10, 1), /sample count/);
  // valid input still produces finite, non-null numbers everywhere
  const finite = (o) => JSON.stringify(o, (k, v) => { if (typeof v === "number") assert.ok(Number.isFinite(v), `${k}=${v}`); assert.notEqual(v, null, k); return v; });
  for (const f of [0.5, 1, 64, 432, 963, 20000, 1e6]) finite(M.frequency(f));
  for (const f of [1, 256, 20000]) finite(M.interval(f, "3/2"));
  assert.equal(M.frequency(440, { a4: 432 }).note.name, "A4");
});
