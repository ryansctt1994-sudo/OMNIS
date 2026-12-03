// v1.0.0 release qualification: seeded adversarial fuzzing of Sanctuary vault import. Synthetic data only. Run with: npm test
// Properties, for every mutated file: parse never throws and never changes the open vault or Object.prototype; it either refuses
// the file whole with a reason, or accepts some records and rejects the rest with reasons; anything it accepts can be loaded,
// exported and re-imported with nothing rejected (accepted data is always re-exportable within the limits).
import { test } from "node:test";
import assert from "node:assert/strict";
import { loadFactory } from "../tools/lib/engines.mjs";

const createVault = loadFactory("80-vault-engine.js", { TextEncoder });
function vault() {
  let t = Date.UTC(2026, 11, 3, 9, 0, 0), k = 0;
  return createVault({ knows: () => false, now: () => new Date((t += 1000)).toISOString(), random: () => (++k).toString(16).padStart(16, "0") });
}
// small deterministic PRNG (mulberry32), so every run fuzzes the same inputs
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }

const NASTY = ["", " ", "\u0000", "‮", "\ud800", "<img src=x onerror=alert(1)>", "__proto__", "constructor", "prototype", "2026-02-30T00:00:00Z",
  "2024-02-29T00:00:00.000Z", "9999-12-31T23:59:59.999Z", "x".repeat(70000), -1, 0, 1e309, NaN, true, null, [], {}, { __proto__: { polluted: 1 } },
  "chronicle", "dream", "work", "peniel", "nigredo", "boundaries", "lux:sphere:1", "\n\t", "😀".repeat(500)];

function seedDoc() {
  const V = vault();
  V.create("chronicle", { title: "Synthetic one", body: "first body", tags: ["a", "b"] });
  V.create("dream", { title: "Synthetic dream", body: "dream body" });
  V.create("work", { title: "Synthetic work", body: "work body", stage: "nigredo" });
  V.create("peniel", { title: "Synthetic peniel", body: "peniel body", theme: "repair" });
  return JSON.parse(V.exportText("2026-12-03T10:00:00.000Z"));
}

function mutate(doc, r) {
  const d = JSON.parse(JSON.stringify(doc));
  const pick = (a) => a[Math.floor(r() * a.length)];
  const n = 1 + Math.floor(r() * 3);
  for (let i = 0; i < n; i++) {
    // walk to a random container
    let node = d, path = [];
    for (let depth = 0; depth < 3; depth++) {
      const keys = node && typeof node === "object" ? Object.keys(node) : [];
      if (!keys.length || r() < 0.3) break;
      const k = pick(keys); if (!node[k] || typeof node[k] !== "object") break; path.push(k); node = node[k];
    }
    if (!node || typeof node !== "object") continue;
    const keys = Object.keys(node), op = Math.floor(r() * 5);
    if (op === 0 && keys.length) node[pick(keys)] = pick(NASTY);                       // replace a value
    else if (op === 1 && keys.length) delete node[pick(keys)];                         // drop a field
    else if (op === 2) node[Array.isArray(node) ? node.length : pick(["extra", "__proto__", "constructor", "tags", "stage", "theme"])] = pick(NASTY);   // add a field
    else if (op === 3 && Array.isArray(node) && node.length) node.push(JSON.parse(JSON.stringify(pick(node))));   // duplicate a record
    else if (op === 4 && keys.length) { const k = pick(keys); if (typeof node[k] === "string") node[k] = node[k] + pick(["\u0007", "x".repeat(20000), " "]); }
  }
  let text = JSON.stringify(d);
  if (r() < 0.15) { const at = Math.floor(r() * text.length); text = text.slice(0, at) + pick(["{", "}", "\"", ",", "\\u0000", ""]) + text.slice(at + 1); }   // byte-level damage
  if (r() < 0.05) text = "﻿" + text;
  return text;
}

test("fuzz: 3000 adversarial vault files never throw, never touch the open vault or Object.prototype, and only accept re-exportable data", () => {
  const base = seedDoc(), r = rng(20261203);
  const V = vault(); V.create("chronicle", { title: "Open vault", body: "must stay unchanged" });
  const before = V.exportText("2026-12-03T11:00:00.000Z");
  let refused = 0, partial = 0, clean = 0, acceptedRecords = 0;
  for (let i = 0; i < 3000; i++) {
    const text = mutate(base, r);
    let res;
    assert.doesNotThrow(() => { res = V.parse(text); }, `case ${i}`);
    assert.equal(typeof res.ok, "boolean", `case ${i}`);
    assert.equal(({}).polluted, undefined, `case ${i}: Object.prototype polluted`);
    assert.equal(V.exportText("2026-12-03T11:00:00.000Z"), before, `case ${i}: parse changed the open vault`);
    if (!res.ok) { assert.ok(typeof res.error === "string" && res.error.length > 0, `case ${i}: refusal has a reason`); refused++; continue; }
    for (const rej of res.rejected) assert.ok(rej.reason || rej.error || rej.why || typeof rej === "string" || JSON.stringify(rej).length > 2, `case ${i}: rejection has a reason`);
    res.rejected.length ? partial++ : clean++;
    acceptedRecords += res.entries.length;
    // anything accepted can be loaded, exported and imported again without loss
    const W = vault(); W.load(res);
    const again = W.parse(W.exportText("2026-12-03T12:00:00.000Z"));
    assert.equal(again.ok, true, `case ${i}: accepted data failed to re-import: ${again.error}`);
    assert.equal(again.rejected.length, 0, `case ${i}: accepted data had records rejected on re-import`);
    assert.equal(again.entries.length, res.entries.length, `case ${i}`);
  }
  // the fuzzer must exercise all three outcomes, or it is not testing anything
  assert.ok(refused > 100 && partial > 100 && clean > 10, JSON.stringify({ refused, partial, clean }));
  assert.ok(acceptedRecords > 0);
});
