// Graph integrity and provenance tests. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { ROOT, GOVERNANCE, GOVERNANCE_ALLOW, SEED_PATH, load, validate, neighbourhood, bundle, importSeed } from "../tools/lib/graph.mjs";

const g = load();
const node = new Map(g.nodes.map((n) => [n.id, n]));
const extract = new Map(g.extracts.map((x) => [x.id, x]));
const source = new Map(g.sources.map((s) => [s.id, s]));
const read = (p) => JSON.parse(readFileSync(join(ROOT, p), "utf8"));

test("validator reports no errors", () => {
  const { errors } = validate(g);
  assert.deepEqual(errors, []);
});

test("ids are unique and every edge endpoint exists", () => {
  for (const list of [g.nodes, g.edges, g.extracts, g.sources, g.interpretations]) {
    const ids = list.map((x) => x.id);
    assert.equal(new Set(ids).size, ids.length);
  }
  for (const e of g.edges) {
    assert.ok(node.has(e.from), `${e.id}: missing from`);
    assert.ok(node.has(e.to), `${e.id}: missing to`);
  }
});

test("every correspondence has locator, register, relationship and evidence, each from its own vocabulary", () => {
  const V = (k) => new Set(Object.keys(g.vocab[k]));
  const reg = V("register"), rel = V("relation"), ev = V("evidence"), st = V("canon_standing");
  for (const e of g.edges) {
    assert.ok(reg.has(e.register), `${e.id}: register ${e.register}`);
    assert.ok(rel.has(e.relation), `${e.id}: relation ${e.relation}`);
    assert.ok(ev.has(e.evidence), `${e.id}: evidence ${e.evidence}`);
    assert.ok(st.has(e.canon_standing), `${e.id}: standing ${e.canon_standing}`);
    assert.ok(e.locator && extract.has(e.locator.extract), `${e.id}: locator ${e.locator && e.locator.extract}`);
    for (const a of e.locator.also || []) assert.ok(extract.has(a), `${e.id}: also ${a}`);
  }
});

test("the four classifications vary independently (no field is derived from another)", () => {
  // If register determined evidence (or vice versa) every register would map to one evidence value.
  const pairs = (a, b) => {
    const m = new Map();
    for (const e of g.edges) (m.get(e[a]) || m.set(e[a], new Set()).get(e[a])).add(e[b]);
    return [...m.values()].some((s) => s.size > 1);
  };
  assert.ok(pairs("register", "evidence"));
  assert.ok(pairs("evidence", "canon_standing"));
  assert.ok(pairs("relation", "register"));
});

test("source files in hand match the handoff manifest hashes", () => {
  const manifest = new Map(readFileSync(join(ROOT, "corpus/handoff/MANIFEST.sha256"), "utf8").trim().split("\n")
    .map((l) => /^([0-9a-f]{64})\s+\*?(.+)$/.exec(l.trim())).map(([, h, p]) => [p.replace(/^\.\//, ""), h]));
  let checked = 0;
  for (const s of g.sources.filter((s) => s.status === "present" && s.sha256)) {
    const buf = readFileSync(join(ROOT, s.path));
    assert.equal(createHash("sha256").update(buf).digest("hex"), s.sha256, s.id);
    const rel = s.path.replace(/^corpus\/handoff\//, "");
    if (manifest.has(rel)) { assert.equal(manifest.get(rel), s.sha256, `${s.id} vs manifest`); checked++; }
  }
  assert.ok(checked >= 14, `only ${checked} sources matched against the manifest`);
});

test("missing manuscripts stay missing: no text from unrecovered or unsupplied sources", () => {
  const absent = g.sources.filter((s) => ["unrecovered", "not_supplied", "reference_only"].includes(s.status));
  assert.ok(absent.length >= 16);
  for (const s of absent) {
    assert.equal(g.extracts.filter((x) => x.source === s.id).length, 0, `${s.id} has passages`);
    assert.ok(!s.sha256, `${s.id} claims a hash`);
  }
  for (const id of ["work:silent-throne", "work:atlantis-prime", "work:codex-delegost", "work:aet", "work:grand-cosmic-loom"])
    assert.equal(node.get(id).status, "unrecovered", id);
  for (const id of ["myth:act:III", "myth:act:IV", "myth:act:V"]) {
    assert.equal(node.get(id).status, "unrecovered", id);
    // only the surviving one-line beat may be cited
    for (const r of node.get(id).refs) assert.ok(extract.get(r.extract).text.length < 400, `${id} cites long text`);
  }
  // v0.2.1: CODEX SOPHIA and the Loom Registry were recovered; their earlier standing stays on record
  for (const id of ["work:codex-sophia", "work:loom-registry"]) {
    const n = node.get(id);
    assert.equal(n.status, "present");
    assert.equal(n.history[0].status, "reference_only", `${id}: v0.2 standing kept in history`);
  }
  assert.equal(node.get("myth:reconciliation").status, "unrecovered", "Lattice Act V is not filled from the Codex");
  assert.equal(source.get("SRC-MOM-DOSSIER").status, "unrecovered");
});

test("the SYMBOLICA seed is imported faithfully: 12 nodes, 9 edges, atlas values unchanged", () => {
  const seed = read(SEED_PATH);
  assert.equal(seed.nodes.length, 12);
  assert.equal(seed.edges.length, 9);
  const atlas = read("corpus/handoff/sources/SYMBOLICA_1_0/atlas.json");
  for (const s of seed.nodes) {
    const n = node.get(s.id);
    assert.ok(n, s.id);
    assert.equal(n.label, s.label);
    assert.equal(n.attributes.seed_register, s.register);
    assert.equal(n.attributes.seed_canon_status, s.canon_status);
    assert.equal(n.canon_standing, "unratified", "import must not promote a source");
    for (const [k, v] of Object.entries(s.attributes || {})) assert.equal(n.attributes[k], v, `${s.id}.${k}`);
    const m = /^orders\[(\d+)\]/.exec(s.source.locator);
    if (m) {
      const order = atlas.orders[+m[1]];
      assert.equal(order.shadow, s.attributes.shadow, `${s.id} shadow differs from the atlas`);
    }
  }
  for (const s of seed.edges) {
    const e = g.edges.find((x) => x.id === s.id);
    assert.ok(e, s.id);
    assert.equal(e.from, s.source_id);
    assert.equal(e.to, s.target_id);
    assert.equal(e.relation, s.relation);
  }
  assert.equal(node.get("symbolica:seraphim").attributes.shadow, "Fanaticism");
  assert.equal(node.get("symbolica:cherubim").attributes.shadow, "Arrogance");
  assert.deepEqual(importSeed().nodes.length, 12);
});

test("conflicting readings are kept as versions, never reconciled", () => {
  assert.ok(g.interpretations.length >= 10);
  for (const i of g.interpretations) {
    assert.ok(i.variants.length >= 2, i.id);
    assert.ok(i.variants.every((v) => v.version && extract.has(v.extract)), i.id);
    assert.equal(new Set(i.variants.map((v) => v.version)).size, i.variants.length, `${i.id}: duplicate versions`);
    assert.doesNotMatch(String(i.resolution), /^(resolved|reconciled)$/i);
    assert.ok(node.has(i.subject) || g.edges.some((e) => e.id === i.subject), `${i.id}: subject`);
  }
  const sh = g.interpretations.find((i) => i.id === "int:seraphim-shadow");
  assert.deepEqual(sh.variants.map((v) => v.value), ["Fanaticism", "Paternalism"]);
  assert.equal(sh.variants[1].evidence, "reported");
  const ch = g.interpretations.find((i) => i.id === "int:cherubim-shadow");
  assert.deepEqual(ch.variants.map((v) => v.value), ["Arrogance", "Dogmatism"]);
});

test("rejected identity claims stay rejected", () => {
  const ids = g.edges.filter((e) => e.relation === "identity_claim");
  assert.ok(ids.length >= 3);
  for (const e of ids) assert.ok(["rejected", "unsupported", "disputed", "reported"].includes(e.evidence), e.id);
  const shakti = g.edges.find((e) => e.id === "e:hist:shakti>identity_claim>concept:sophia");
  assert.equal(shakti.evidence, "rejected");
  assert.equal(shakti.canon_standing, "glc_rejected");
});

test("editorial links are marked as such", () => {
  const ed = g.edges.filter((e) => e.canon_standing === "editorial_candidate");
  assert.ok(ed.length > 0);
  for (const e of ed) assert.ok(["derived", "interpretive"].includes(e.evidence), e.id);
});

test("governance material does not leak into the library or the published bundle", () => {
  const b = bundle(g);
  // Line by line, as the validator does. The allow-list holds the canon's own mythic
  // reframings (e.g. Archons "as enforcement systems"), which are sacred-library text.
  const leaks = (t) => t.split("\n").filter((l) => GOVERNANCE.test(l) && !GOVERNANCE_ALLOW.test(l));
  for (const x of b.extracts) assert.deepEqual(leaks(x.text), [], x.id);
  for (const n of b.nodes) assert.doesNotMatch(`${n.label} ${n.gloss || ""}`, GOVERNANCE, n.id);
  for (const e of b.edges) assert.doesNotMatch(e.note || "", GOVERNANCE, e.id);
  assert.ok(!("exclusions" in b), "the excluded layer must not ship");
  assert.ok(g.exclusions.length > 0 && g.exclusions.every((x) => x.source && x.reason), "every exclusion is logged with a reason");
  for (const id of ["glc:GLC-003", "glc:GLC-020", "glc:GLC-036", "glc:GLC-037", "glc:GLC-039", "glc:Q-13", "glc:Q-14"])
    assert.ok(!extract.has(id), `${id} should be excluded`);
});

test("no private or journal data in the graph", () => {
  const text = JSON.stringify(bundle(g));
  assert.doesNotMatch(text, /"(journal|dream_entry|private_note)[a-z_]*"\s*:/i);
});

test("the v0.1 unsourced entries are quarantined", () => {
  const q = g.nodes.filter((n) => n.status === "unsourced_v0_1");
  assert.equal(q.length, 4);
  for (const n of q) {
    assert.equal(n.refs.length, 0);
    assert.ok(!g.edges.some((e) => e.from === n.id || e.to === n.id), n.id);
  }
});

test("navigation: Sophia reaches each sense with its own status, and the Golden Thread", () => {
  const one = neighbourhood(g, "concept:sophia", 1).nodes;
  for (const id of ["hist:wisdom-jewish", "hist:sophia-gnostic", "work:codex-sophia", "loom:sophia-weaver", "hist:shakti"])
    assert.ok(one.includes(id), id);
  assert.ok(neighbourhood(g, "concept:sophia", 3).nodes.includes("myth:golden-thread"));
  // each sense keeps its own register
  const regs = new Set(one.map((id) => node.get(id).register));
  assert.ok(regs.size >= 3, [...regs].join());
  // the comparative link to Shakti is a resemblance, while the identity claim is rejected
  const rels = g.edges.filter((e) => [e.from, e.to].includes("hist:shakti") && [e.from, e.to].includes("concept:sophia")).map((e) => e.relation + ":" + e.evidence);
  assert.ok(rels.includes("identity_claim:rejected"));
  assert.ok(rels.some((r) => r.startsWith("resemblance")));
});

test("the gnostic sense of Sophia is anchored in the canon, with SYMBOLICA as a secondary locator", () => {
  const e = g.edges.find((x) => x.id === "e:hist:sophia-gnostic>sense_of>concept:sophia");
  assert.equal(e.locator.extract, "glc:2.4");
  assert.match(extract.get("glc:2.4").text, /Gnostic Sophia/);
});

test("passages come from the right file and carry their source's status", () => {
  for (const x of g.extracts) {
    const s = source.get(x.source);
    assert.ok(s, `${x.id}: unknown source`);
    assert.ok(["present", "transcribed"].includes(s.status), `${x.id} from ${s.status} source`);
    if (s.path) assert.ok(existsSync(join(ROOT, s.path)), s.path);
  }
});

test("Geometria constants: 9 points give 36 chords and 40 degree steps", () => {
  const n = 9;
  assert.equal((n * (n - 1)) / 2, 36);
  assert.equal(360 / n, 40);
});

test("export CLI writes a neighbourhood with its passages and sources", async () => {
  const { execFileSync } = await import("node:child_process");
  const out = execFileSync(process.execPath, [join(ROOT, "tools/export.mjs"), "--node", "concept:sophia", "--depth", "1"], { encoding: "utf8" });
  const d = JSON.parse(out);
  assert.equal(d.focus, "concept:sophia");
  const xs = new Set(d.extracts.map((x) => x.id)), ss = new Set(d.sources.map((s) => s.id));
  for (const e of d.edges) assert.ok(xs.has(e.locator.extract), e.id);
  for (const x of d.extracts) assert.ok(ss.has(x.source), x.id);
  assert.ok(d.interpretations.every((i) => i.variants.length >= 2));
});
