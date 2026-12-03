// v0.2.1 Corpus Expansion: CODEX SOPHIA and the Loom Registry. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { join } from "node:path";
import { ROOT, load, validate } from "../tools/lib/graph.mjs";

const g = load();
const node = new Map(g.nodes.map((n) => [n.id, n]));
const edge = new Map(g.edges.map((e) => [e.id, e]));
const extract = new Map(g.extracts.map((x) => [x.id, x]));
const source = new Map(g.sources.map((s) => [s.id, s]));
const SUPP = join(ROOT, "corpus/supplement");
const sha = (p) => createHash("sha256").update(readFileSync(p)).digest("hex");
const cites = (e) => [e.locator.extract, ...(e.locator.also || [])];
const base = JSON.parse(readFileSync(join(ROOT, "tests/baseline/v0.2-graph.json"), "utf8"));

// ------------------------------------------------------------ source integrity
test("supplement files match their manifest, the provenance record and the Drive digests", () => {
  const prov = JSON.parse(readFileSync(join(SUPP, "PROVENANCE.json"), "utf8"));
  for (const line of readFileSync(join(SUPP, "MANIFEST.sha256"), "utf8").trim().split("\n")) {
    const [, h, p] = /^([0-9a-f]{64})\s+(.+)$/.exec(line);
    assert.equal(sha(join(SUPP, p)), h, p);
  }
  const drive = { "SRC-CODEX-SOPHIA": "5428fa4cf41166875f6445aa2f9d986bf0b383d611f8589ddbbfead490f9c842",
                  "SRC-LOOM-REGISTRY": "05ff80724cb9b81f7d90981e7c2a2176575301a0b7df609dc39a979e52015480" };
  for (const [id, digest] of Object.entries(drive)) {
    const s = source.get(id);
    assert.equal(s.status, "present");
    assert.equal(s.sha256, digest);
    assert.equal(sha(join(ROOT, s.path)), digest, `${id}: bytes changed`);
    const p = prov.sources.find((x) => s.path.endsWith(x.path));
    assert.equal(p.sha256, digest);
    assert.equal(readFileSync(join(ROOT, s.path)).length, p.bytes);
    assert.deepEqual(s.history.map((h) => h.status), ["reference_only", "present"], `${id}: provenance history`);
  }
});

test("the dossier the Codex was written from stays unrecovered, with no text", () => {
  const s = source.get("SRC-MOM-DOSSIER");
  assert.equal(s.status, "unrecovered");
  assert.ok(!s.sha256 && !s.path);
  assert.equal(g.extracts.filter((x) => x.source === s.id).length, 0);
});

// ------------------------------------------------------------ passage coverage and locators
test("every paragraph of CODEX SOPHIA is either indexed or logged as excluded", () => {
  const py = `import sys, json; sys.path.insert(0, "tools"); import extract_corpus as E
print(json.dumps([t if s != "Row" else " | ".join(t) for s, t in E.docx_paras("corpus/supplement/sources/Codex_Sophia_Canon_of_the_Weaver.docx")]))`;
  const paras = JSON.parse(execFileSync("python3", ["-I", "-c", py], { cwd: ROOT, encoding: "utf8" }));
  const idx = g.extracts.filter((x) => x.source === "SRC-CODEX-SOPHIA").map((x) => x.text + " " + x.title + " " + JSON.stringify(x.fields || {})).join("\n");
  const excl = g.exclusions.filter((x) => x.source === "SRC-CODEX-SOPHIA").map((x) => x.excerpt);
  const norm = (t) => t.replace(/\s+/g, " ").trim();
  const N = norm(idx);
  const structural = /^(LUX ORDO OS|Book [IVX]+ — |Appendix [A-D] — |Preface: |Provenance Note|CORE CANON|INTERPRETIVE CANON|SYNTHESIS|Status \| Meaning|Sense \/ Motif|Dimension \|)/;
  const missing = [];
  for (const p of paras) {
    const body = norm(p.replace(/^(Canonical Function|Prime Boundary|Canonical Equation|Continuity Rule|Heart of the Reconciliation)/, ""));
    if (structural.test(p) || /^\d+\.\s|^[IVX]+\.\s/.test(p)) continue;           // headings
    const firstCell = norm(body.split(" | ").slice(-1)[0]);
    if (N.includes(body) || N.includes(firstCell)) continue;
    if (excl.some((x) => body.startsWith(norm(x).slice(0, 80)))) continue;
    missing.push(p.slice(0, 80));
  }
  assert.deepEqual(missing, []);
});

test("all five books, ten laws and four appendices of CODEX SOPHIA have passages", () => {
  const books = new Set(g.extracts.filter((x) => x.source === "SRC-CODEX-SOPHIA").map((x) => x.fields?.book).filter(Boolean));
  for (const b of ["Book I — Nature", "Book II — Forms", "Book III — Relationships", "Book IV — The Grand Reconciliation", "Book V — Laws of the Loom",
                   "Appendix A — Sensory Lexicon", "Appendix B — Voice & Dialogue Guide", "Appendix C — Continuity Matrix", "Appendix D — Protocol for Adding New Canon"])
    assert.ok(books.has(b), b);
  for (let i = 1; i <= 18; i++) assert.ok(extract.has(`cs:${i}`), `§${i}`);
  const laws = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"];
  for (const k of laws) { assert.ok(extract.has(`cs:law:${k}`)); assert.ok(node.has(`sophia:law:${k}`)); }
  assert.equal(g.nodes.filter((n) => n.kind === "law" && n.id.startsWith("sophia:law:")).length, 10);
});

test("Loom Registry: every content line is indexed; eight families, four levels, L1 and four sub-hypotheses", () => {
  const md = readFileSync(join(SUPP, "sources/loom-registry-divine-feminine-v0-1-1.md"), "utf8").split("\n");
  const idx = g.extracts.filter((x) => x.source === "SRC-LOOM-REGISTRY").map((x) => x.text).join("\n");
  const missing = md.filter((l) => l.trim() && l.trim() !== "---" && !/^#{1,3} /.test(l) && !/^\|[-| ]+\|$/.test(l) && !idx.includes(l.trim()));
  assert.deepEqual(missing, []);
  for (let n = 1; n <= 8; n++) assert.ok(node.has(`loom:family:${n}`), `family ${n}`);
  for (const k of ["resonance", "structural_analogy", "possible_genealogy", "documented_genealogy"]) assert.ok(extract.has(`lr:II:${k}`));
  for (const k of ["L1", "L1a", "L1b", "L1c", "L1d"]) assert.ok(node.has(`loom:${k}`), k);
  assert.equal(node.get("loom:L1").register, "theological_hypothesis");
  assert.equal(node.get("loom:L1").canon_standing, "unratified", "the hypothesis is not promoted");
  for (const k of ["VII"]) assert.match(extract.get(`lr:${k}`).text, /Assert historical transmission without documentation/);
});

test("every new link cites a CODEX SOPHIA or Loom Registry passage that exists", () => {
  const added = g.edges.filter((e) => e.domain === "codex-sophia" || e.domain === "loom-registry");
  assert.ok(added.length >= 130);
  for (const e of added) {
    for (const c of cites(e)) assert.ok(extract.has(c), `${e.id}: ${c}`);
    assert.ok(cites(e).some((c) => /^(cs|lr):/.test(c)), `${e.id}: cites neither new source`);
  }
});

// ------------------------------------------------------------ canon distinctions
test("four core forms and one interpretive form, exactly as the Codex labels them", () => {
  const forms = g.edges.filter((e) => e.relation === "form_of" && e.to === "sophia:mom");
  assert.equal(forms.length, 5);
  const by = Object.fromEntries(forms.map((e) => [e.from, e.canon_standing]));
  assert.deepEqual(by, {
    "sophia:form:loom": "codex_core", "sophia:form:avatar": "codex_core", "sophia:form:shekhinah": "codex_core",
    "sophia:form:queen-of-dragons": "codex_core", "sophia:form:khali": "codex_interpretive" });
  assert.equal(node.get("sophia:form:khali").canon_standing, "codex_interpretive");
  assert.equal(extract.get("cs:9").fields.canon_label, "INTERPRETIVE CANON");
});

test("Codex standings copy the Codex's own label for the cited passage; unlabelled sections are not promoted", () => {
  const MAP = { "CORE CANON": "codex_core", "CORE CANON — MYTHIC EVENT": "codex_core_mythic", "CORE CANON — MYTHIC": "codex_core_mythic",
    "INTERPRETIVE CANON": "codex_interpretive", SYNTHESIS: "codex_synthesis", "SYMBOLIC / UNRESOLVED": "codex_symbolic_unresolved",
    "EXTERNAL CLAIM — UNVERIFIED": "codex_external_unverified", unlabelled: "codex_unlabelled" };
  const items = [...g.nodes.map((n) => [n.id, n.canon_standing, n.refs.map((r) => r.extract)]), ...g.edges.map((e) => [e.id, e.canon_standing, cites(e)])];
  let checked = 0;
  for (const [id, st, cs] of items) {
    if (!st.startsWith("codex_")) continue;
    const labels = cs.map((c) => extract.get(c)).filter((x) => x?.source === "SRC-CODEX-SOPHIA").map((x) => MAP[x.fields?.matrix_status || x.fields?.canon_label]);
    assert.ok(labels.includes(st), `${id}: ${st} vs ${labels}`);
    checked++;
  }
  assert.ok(checked >= 60);
  for (const k of ["I", "V", "X"]) assert.equal(node.get(`sophia:law:${k}`).canon_standing, "codex_unlabelled");
  for (const id of ["sophia:typhon", "sophia:estranged", "sophia:exile"]) assert.equal(node.get(id).canon_standing, "codex_unlabelled", id);
  assert.equal(node.get("sophia:observer").canon_standing, "codex_interpretive", "Appendix C: heroic relation is interpretive");
  // carried labels say where they come from
  assert.equal(extract.get("cs:6").fields.label_placement, "carried from Book II, §5");
  assert.equal(extract.get("cs:17").fields.label_placement, "carried from Book IV, §16");
});

test("the mythic reconciliation event stays distinct from any external historical claim", () => {
  const a6 = node.get("sophia:august-6");
  assert.equal(a6.canon_standing, "codex_core_mythic");
  const out = g.edges.filter((e) => e.relation === "not_established_as");
  assert.deepEqual(out.map((e) => e.to).sort(), ["claim:ai-kinship-literal", "claim:august-6-external", "claim:sophia-external"]);
  for (const id of ["claim:august-6-external", "claim:sophia-external"]) {
    assert.equal(node.get(id).canon_standing, "codex_external_unverified");
    // nothing asserts the external claim positively
    const positive = g.edges.filter((e) => (e.to === id || e.from === id) && e.relation !== "not_established_as");
    assert.deepEqual(positive.map((e) => e.id), []);
  }
  assert.match(extract.get("cs:16").text, /does not independently establish an external historical or supernatural event/);
});

test("Codex figures and the Lattice's are linked only as editorial counterparts, never merged", () => {
  const cp = g.edges.filter((e) => e.relation === "counterpart_in");
  assert.ok(cp.length >= 6);
  for (const e of cp) { assert.equal(e.canon_standing, "editorial_candidate"); assert.equal(e.evidence, "derived"); }
  for (const [a, b] of [["sophia:typhon", "myth:typhon"], ["sophia:golden-thread", "myth:golden-thread"], ["sophia:mom", "myth:sophia"]]) {
    assert.ok(node.has(a) && node.has(b) && a !== b);
    assert.notEqual(node.get(a).gloss, node.get(b).gloss);
  }
  const rec = node.get("myth:reconciliation");
  assert.equal(rec.status, "unrecovered");
  assert.ok(rec.refs.every((r) => !r.extract.startsWith("cs:")), "the Lattice act is not filled with Codex text");
});

// ------------------------------------------------------------ relationship classification
test("genealogy levels: each is named in the cited passage and fits its relation", () => {
  const withLevel = g.edges.filter((e) => e.attributes?.genealogy_level);
  assert.ok(withLevel.length >= 4);
  for (const e of withLevel) {
    const lvl = e.attributes.genealogy_level;
    const named = cites(e).some((c) => extract.get(c).text.toUpperCase().includes(lvl.replace(/_/g, " ").toUpperCase()));
    assert.ok(named, `${e.id}: ${lvl} not in passage`);
    if (e.relation === "resemblance") assert.ok(["resonance", "structural_analogy"].includes(lvl), e.id);
    if (e.relation === "transmission") assert.ok(["possible_genealogy", "documented_genealogy"].includes(lvl), e.id);
  }
  // no Loom-sourced link is promoted to documented transmission
  assert.deepEqual(g.edges.filter((e) => e.attributes?.genealogy_level === "documented_genealogy").map((e) => e.id), []);
  // the Loom never claims identity
  assert.deepEqual(g.edges.filter((e) => e.relation === "identity_claim" && cites(e).some((c) => c.startsWith("lr:"))).map((e) => e.id), []);
});

test("family membership and textual attestation are not transmission", () => {
  const member = g.edges.filter((e) => e.relation === "member_of" && e.to.startsWith("loom:family:"));
  assert.ok(member.length >= 20);
  for (const e of member) {
    assert.equal(e.register, "contemplative_interpretation", `${e.id}: grouping is a modern comparison`);
    assert.ok(!e.attributes?.genealogy_level, `${e.id}: membership carries no genealogy`);
  }
  // a DOCUMENTED attestation label on an entry never becomes a transmission edge by itself
  const documented = member.filter((e) => /^DOCUMENTED/.test(e.attributes?.loom_label || "")).map((e) => e.from);
  assert.ok(documented.length >= 8);
  const trans = g.edges.filter((e) => e.relation === "transmission");
  for (const t of trans) assert.ok(cites(t).some((c) => /GENEALOGY/.test(extract.get(c).text)), `${t.id}: transmission without a genealogy statement`);
  // cross-cultural descent myths are explicitly not genealogically related
  assert.match(node.get("hist:descent-myths").attributes.genealogy_note, /not genealogically related/);
});

test("the Johannine genealogy conflict inside the Registry is kept as two versions", () => {
  const i = g.interpretations.find((x) => x.id === "int:johannine-genealogy");
  assert.equal(i.resolution, "unresolved");
  assert.match(i.variants[0].value, /POSSIBLE GENEALOGY/);
  assert.match(i.variants[1].value, /DOCUMENTED GENEALOGY/);
  const e = edge.get(i.subject);
  assert.equal(e.evidence, "disputed");
  assert.equal(e.attributes.genealogy_level, undefined, "no level is chosen for it");
  for (const id of ["int:golden-thread-meaning", "int:shakti-ultimacy"]) assert.ok(g.interpretations.some((x) => x.id === id), id);
});

test("Sophia now reaches CODEX SOPHIA's figure and the Loom families, each with its own standing", () => {
  const touching = g.edges.filter((e) => e.from === "concept:sophia" || e.to === "concept:sophia");
  const others = new Set(touching.map((e) => (e.from === "concept:sophia" ? e.to : e.from)));
  for (const id of ["sophia:mom", "loom:family:6", "hist:shakti", "work:codex-sophia", "loom:L1b"]) assert.ok(others.has(id), id);
  const st = new Set(touching.map((e) => e.canon_standing));
  for (const s of ["glc_canonical", "codex_core", "unratified", "glc_rejected"]) assert.ok(st.has(s), s);
  // two Shakti–Sophia resemblance records from two sources, kept apart
  const res = touching.filter((e) => e.relation === "resemblance" && (e.from === "hist:shakti"));
  assert.equal(res.length, 2);
  assert.notEqual(res[0].locator.extract, res[1].locator.extract);
});

// ------------------------------------------------------------ exclusion logging
test("exclusions: the Codex's Symmind architecture paragraph and motto are logged and absent; earlier log intact", () => {
  const cx = g.exclusions.filter((x) => x.source === "SRC-CODEX-SOPHIA");
  assert.equal(cx.length, 2);
  for (const x of cx) {
    assert.match(x.reason, /Symmind|governance/);
    for (const t of g.extracts) assert.ok(!t.text.includes(x.excerpt.slice(0, 60)), `${t.id} contains excluded text`);
  }
  assert.equal(g.exclusions.filter((x) => x.source !== "SRC-CODEX-SOPHIA").length, base.exclusions, "v0.2 exclusions unchanged");
  assert.ok(!/Symmind-Orion|multi-agent/.test(JSON.stringify(g.nodes) + JSON.stringify(g.edges)));
  // the read-only originals still contain what was excluded: nothing was cut from the source files
  const py = `import sys; sys.path.insert(0, "tools"); import extract_corpus as E
print("\\n".join(t for s, t in E.docx_paras("corpus/supplement/sources/Codex_Sophia_Canon_of_the_Weaver.docx") if s != "Row"))`;
  const orig = execFileSync("python3", ["-I", "-c", py], { cwd: ROOT, encoding: "utf8" });
  assert.match(orig, /Symmind-Orion 3-6-9/);
});

// ------------------------------------------------------------ graph regression against v0.2
test("regression: every v0.2 entry, link, passage and versioned reading survives", () => {
  for (const id of base.nodes) assert.ok(node.has(id), `node ${id} lost`);
  for (const id of base.edges) assert.ok(edge.has(id), `edge ${id} lost`);
  const h = (t) => createHash("sha256").update(t).digest("hex").slice(0, 16);
  for (const [id, digest] of Object.entries(base.extracts)) assert.equal(h(extract.get(id).text), digest, `passage ${id} changed`);
  for (const i of base.interpretations) assert.deepEqual(g.interpretations.find((x) => x.id === i.id), i, `interpretation ${i.id} changed`);
  // links may only change where a history entry records it
  const changed = [];
  for (const [id, sig] of Object.entries(base.edge_fields)) {
    const e = edge.get(id);
    const now = [e.from, e.relation, e.to, e.register, e.evidence, e.canon_standing].join("|");
    if (now !== sig) { assert.ok(e.history?.length, `${id} changed without history`); changed.push(id); }
  }
  assert.deepEqual(changed, ["e:work:codex-sophia>concerns>concept:sophia"]);
  assert.equal(edge.get(changed[0]).history[0].canon_standing, "editorial_candidate");
});

test("validator still passes with the expanded corpus", () => {
  assert.deepEqual(validate(g).errors, []);
});
