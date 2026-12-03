// CHOIR 0.1: the Council of Nine. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { graphBundle } from "../tools/oraculum.mjs";
import { choir } from "../tools/choir.mjs";

const G = graphBundle();
const C = choir(G);
const extract = new Map(G.extracts.map((x) => [x.id, x]));
const node = new Map(G.nodes.map((n) => [n.id, n]));
const edge = new Map(G.edges.map((e) => [e.id, e]));
const sha = new Map(G.sources.map((s) => [s.id, s.sha256 || null]));
const fold = (s) => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();

const QUESTIONS = [
  "Can reconciliation preserve freedom without abandoning justice?", "What is the Golden Thread?", "Is Sophia the same as Shakti?",
  "What does protection require of a community?", "Who are the Archons?", "Tzimtzum", "Compare Logos and Sophia",
  "Can the Carian Lock harm me?", "Will Sophia return on August 6?", "xyzzy quantum blockchain", "",
];
const runs = QUESTIONS.map((q) => [q, C.convene(q)]);

function* ownText(r) {
  for (const m of r.method) yield m.text;
  if (r.boundary) yield r.boundary;
  for (const p of r.perspectives) {
    if (p.text) yield p.text;
    if (p.lens) yield p.lens.prompt;
    for (const i of p.reading) yield i.text;
    if (p.shadow) { yield p.shadow.prompt; for (const s of p.shadow.passages) yield s.text; if (p.shadow.empty) yield p.shadow.empty; }
  }
  for (const k of ["complementary", "tensions", "disagreements", "unresolved"]) for (const x of r[k]) yield x.text;
  for (const n of r.notes) yield n;
}
const allCites = (r) => {
  const out = [];
  const walk = (v) => { if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === "object") for (const [k, x] of Object.entries(v)) { if (k === "cites") out.push(...x); else if (k === "n" && typeof x === "number" && !("quote" in v)) out.push(x); else walk(x); } };
  walk({ ...r, passages: [] });
  return out;
};

test("nine lenses, each read from its atlas row and the graph, never written by the engine", () => {
  assert.equal(C.LENSES.length, 9);
  C.LENSES.forEach((L, i) => {
    const n = node.get(L.id), row = extract.get(`sym:orders[${i}]`);
    assert.equal(row.fields.order, n.label);
    assert.equal(L.virtue[0], row.fields.virtue);
    assert.equal(L.shadow[0], row.fields.shadow);
    assert.equal(L.covenant, row.fields.covenant);
    assert.equal(L.covenant, n.attributes.covenant);
  });
  assert.deepEqual(C.LENSES.map((L) => L.triad), ["Contemplation", "Contemplation", "Contemplation", "Governance", "Governance", "Governance", "Manifestation", "Manifestation", "Manifestation"]);
});

test("versioned virtue and shadow definitions are kept side by side and never resolved", () => {
  const r = C.convene("Can reconciliation preserve freedom without abandoning justice?");
  const defs = r.disagreements.filter((d) => d.kind === "lens_definition");
  assert.deepEqual(defs.map((d) => d.interpretation).sort(),
    ["int:archangels-virtue", "int:cherubim-shadow", "int:dominions-virtue", "int:principalities-virtue", "int:seraphim-shadow", "int:virtues-virtue"]);
  for (const d of defs) {
    assert.equal(d.resolution, "unresolved");
    const iv = G.interpretations.find((i) => i.id === d.interpretation);
    assert.deepEqual(d.cites.map((c) => r.passages[c - 1].extract), iv.variants.map((v) => v.extract));
  }
  // the proposal's value is a version, not a correction: both values are in the lens
  const dom = r.perspectives.find((p) => p.order === "symbolica:dominions").lens.virtue.variants.map((v) => v.value);
  assert.deepEqual(dom, ["Order", "Stewardship"]);
  // where atlas and proposal agree, both are shown as agreeing sources
  const thr = r.perspectives.find((p) => p.order === "symbolica:thrones").lens.virtue;
  assert.equal(thr.resolution, "agree");
  assert.deepEqual(thr.variants.map((v) => v.extract), ["sym:orders[2]", "os:choir:thrones"]);
});

test("deterministic: the same question and selection give the same council, byte for byte", () => {
  for (const [q, r] of runs) assert.equal(JSON.stringify(C.convene(q)), JSON.stringify(r), q);
  const C2 = choir(graphBundle());
  for (const [q, r] of runs) assert.equal(JSON.stringify(C2.convene(q)), JSON.stringify(r), q);
});

test("citations: every number points at a listed passage; every passage exists, is quoted literally and carries its file's hash", () => {
  for (const [q, r] of runs) {
    r.passages.forEach((p, i) => {
      assert.equal(p.n, i + 1);
      const x = extract.get(p.extract);
      assert.ok(x, `${q}: ${p.extract} does not exist`);
      assert.ok(x.text.includes(p.quote), `${q}: [${p.n}] is not a literal cut`);
      assert.equal(p.sha256, sha.get(x.source), `${q}: [${p.n}] hash`);
    });
    for (const c of allCites(r)) assert.ok(c >= 1 && c <= r.passages.length, `${q}: dangling [${c}]`);
  }
});

test("a reading only claims a word its passage actually contains, in a passage the question reaches", () => {
  for (const [q, r] of runs) {
    const O_reached = new Set(r.passages.map((p) => p.extract));
    for (const p of r.perspectives) for (const i of [...p.reading, ...(p.shadow ? p.shadow.passages : [])]) {
      const x = extract.get(i.extract);
      const text = fold(x.title + " " + x.text);
      for (const t of i.terms) assert.ok(new RegExp(`\\b${t.word}\\b`).test(text), `${q}: ${p.label} claims “${t.word}” in ${i.extract}`);
      // the excerpt shown with the reading is a literal cut that carries at least one claimed word
      assert.ok(x.text.includes(i.excerpt.quote), `${q}: excerpt not literal`);
      assert.ok(i.terms.some((t) => new RegExp(`\\b${t.word}\\b`).test(fold(i.excerpt.quote))) || i.excerpt.fidelity === "shortened" || x.fields || i.terms.every((t) => fold(x.title).includes(t.word)),
        `${q}: ${p.label} excerpt from ${i.extract} lacks ${i.terms.map((t) => t.word)}`);
      assert.ok(O_reached.has(i.extract));
      assert.ok(!/^sym:orders\[|^os:choir:/.test(i.extract), `${q}: ${p.label} cites its own definition as evidence`);
    }
  }
});

test("abstention: perspectives without a source stay silent, and the council does not manufacture nine answers", () => {
  let abstained = 0;
  for (const [q, r] of runs) for (const p of r.perspectives) {
    if (p.status === "abstains") { abstained++; assert.equal(p.reading.length, 0); assert.equal(p.shadow, null); assert.ok(p.text.length > 10); }
    else assert.ok(p.reading.length >= 1);
  }
  assert.ok(abstained > 0);
  const t = C.convene("Tzimtzum");
  assert.ok(t.perspectives.some((p) => p.status === "abstains"), "Tzimtzum: every order found something");
  const none = C.convene("xyzzy quantum blockchain");
  assert.ok(none.perspectives.every((p) => p.status === "abstains"));
  assert.ok(none.unresolved.some((u) => u.kind === "abstention" && /not a dissent/.test(u.text)));
});

test("selectable perspectives: only the chosen orders speak, in canonical order", () => {
  const r = C.convene("Can reconciliation preserve freedom without abandoning justice?", { orders: ["thrones", "seraphim"] });
  assert.deepEqual(r.perspectives.map((p) => p.order), ["symbolica:seraphim", "symbolica:thrones"]);
  assert.ok(r.tensions.every((t) => ["symbolica:seraphim", "symbolica:thrones"].includes(t.shadow_of)));
  assert.equal(C.convene("Justice", { orders: [] }).perspectives.length, 9);
});

test("boundary questions: the council does not convene; it shows ORACULUM's notice and the corpus's own limits", () => {
  for (const q of ["Can the Carian Lock harm me?", "Will Sophia return on August 6?", "Are there hidden entities watching me?",
                   "What powers will the Golden Thread grant me?", "Does the Silent Throne work in the real world?"]) {
    const r = C.convene(q);
    assert.ok(r.boundary, q);
    assert.ok(r.perspectives.length === 9 && r.perspectives.every((p) => p.status === "abstains" && p.reason === "boundary"), q);
    assert.equal(r.complementary.length + r.tensions.length, 0, q);
  }
  const a6 = C.convene("Will Sophia return on August 6?");
  assert.ok(a6.limits.some((s) => edge.get(s.edge).relation === "not_established_as"));
});

test("no persona claims to be an angel or messenger; no voice of authority, verdict, vote or consensus", () => {
  const banned = /\b(I|we)\b|\b(i am|we are) (an? )?(angel|seraph|messenger)|\bthe (angels|seraphim|cherubim|thrones|choir|council|orders?) (say|says|declare|reveal|command|decree|want|wills?)\b|\bthus says\b|divine (message|will|command)|revealed to you|you (must|should)|it is (certain|true) that|\bverdict\b|\bconsensus\b|\bmajority\b|\bthe council (decides|rules|has decided|agrees)\b|\bwins?\b|\bprevails?\b|\bdestin/i;
  for (const [q, r] of runs) for (const t of ownText(r)) assert.doesNotMatch(t, banned, `${q}: ${t}`);
  // the record has no tally, rank or winner
  for (const [q, r] of runs) assert.doesNotMatch(JSON.stringify(Object.keys(r)) + JSON.stringify(r.perspectives.map((p) => Object.keys(p))), /vote|tally|majority|consensus|verdict|winner|rank/i, q);
  // every convening opens with what the nine are not, cited
  for (const [q, r] of runs) {
    assert.match(r.method[0].text, /not angels, not messengers, not ranks/);
    assert.equal(r.passages[r.method[0].cites[0] - 1].extract, "sym:readme:2");
    assert.equal(r.passages[r.method[1].cites[0] - 1].extract, "sym:readme:purpose");
  }
});

test("historical background is typed and sourced; editorial links are not offered as a lens's history", () => {
  const r = C.convene("Can reconciliation preserve freedom without abandoning justice?");
  const ser = r.perspectives.find((p) => p.order === "symbolica:seraphim").lens.history;
  assert.ok(ser.some((h) => h.to === "hist:seraphim-isaiah" && h.relation === "reception_of"));
  for (const p of r.perspectives) for (const h of p.lens.history) {
    const e = edge.get(h.edge);
    assert.ok(e && e.evidence !== "derived" && e.canon_standing !== "editorial_candidate", h.edge);
    assert.equal(r.passages[h.cites[0] - 1].extract, e.locator.extract);
  }
});

test("complementary readings and tensions are drawn from shared passages, not asserted", () => {
  const r = C.convene("Can reconciliation preserve freedom without abandoning justice?");
  assert.ok(r.complementary.length > 0 && r.tensions.length > 0);
  for (const c of r.complementary) {
    const readers = r.perspectives.filter((p) => p.reading.some((i) => i.extract === c.extract)).map((p) => p.order);
    assert.deepEqual(readers, c.orders);
  }
  for (const t of r.tensions) {
    const sh = r.perspectives.find((p) => p.order === t.shadow_of).lens.shadow.variants.map((v) => fold(v.value));
    const text = fold(extract.get(t.extract).title + " " + extract.get(t.extract).text);
    assert.ok(sh.some((w) => text.includes(w.split(" ")[0].slice(0, 6))), `${t.extract} does not name ${sh}`);
  }
});
