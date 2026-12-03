// v0.6 SANCTUARY: the private vault engine, import/export, malformed input, and separation from the public graph. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { loadFactory, plain } from "../tools/lib/engines.mjs";
import { graphBundle } from "../tools/oraculum.mjs";
import { load, validate } from "../tools/lib/graph.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const JS = join(ROOT, "app", "src", "js");
const G = graphBundle();
const N = new Set(G.nodes.map((n) => n.id)), X = new Set(G.extracts.map((x) => x.id));
const createVault = loadFactory("80-vault-engine.js", { TextEncoder });
// deterministic clock and ids for tests: each call advances one second
function fresh(start = Date.UTC(2026, 11, 3, 9, 0, 0)) {
  let t = start, k = 0;
  const V = createVault({
    knows: (type, id) => (type === "passage" ? X.has(id) : N.has(id)),
    now: () => new Date((t += 1000)).toISOString(),
    random: () => (++k).toString(16).padStart(16, "0"),
  });
  // results cross back from the vm realm as plain data, so deepEqual compares values, not realms
  const out = { get dirty() { return V.dirty; }, get size() { return V.size; } };
  for (const [key, v] of Object.entries(V)) {
    if (key === "dirty" || key === "size") continue;
    out[key] = typeof v === "function" ? (...a) => { const r = v(...a); return r === undefined || typeof r !== "object" ? r : JSON.parse(JSON.stringify(r)); } : JSON.parse(JSON.stringify(v));
  }
  return out;
}
const MARK = "QX7-private-marker-Ω";

test("vault: create, edit, search and delete entries of every kind; kind-specific fields are enforced", () => {
  const V = fresh();
  const a = V.create("chronicle", { title: "Morning", body: `First light over the water. ${MARK}`, tags: ["light", "light", " water "] });
  assert.match(a.id, /^ent-[0-9a-f]{16}$/);
  assert.deepEqual(a.tags, ["light", "water"]);
  assert.equal(a.created, a.updated);
  const b = V.create("dream", { body: "A serpent in a garden.", associations: [{ node: "concept:sophia", note: "mine" }] });
  const w = V.create("work", { title: "Confronting", stage: "nigredo" });
  const p = V.create("peniel", { body: "What repair would ask.", theme: "repair" });
  assert.equal(w.stage, "nigredo"); assert.equal(p.theme, "repair"); assert.equal(b.associations[0].node, "concept:sophia");
  assert.equal(V.list().length, 4); assert.equal(V.list("dream").length, 1);
  assert.ok(V.dirty);
  // edit keeps identity and creation time, advances update time
  const a2 = V.update(a.id, { body: "Changed." });
  assert.equal(a2.id, a.id); assert.equal(a2.created, a.created); assert.ok(a2.updated > a.updated); assert.equal(a2.title, "Morning");
  // search: every word must appear (case and accents folded); scoped by kind
  assert.deepEqual(V.search("SERPENT garden").map((r) => r.id), [b.id]);
  assert.deepEqual(V.search("repair", "chronicle"), []);
  assert.deepEqual(V.search("mine", "dream").map((r) => r.id), [b.id]);          // association notes are searchable
  // delete
  assert.ok(V.remove(a.id)); assert.equal(V.get(a.id), null); assert.equal(V.remove(a.id), false);
  // constraints
  assert.throws(() => V.create("chronicle", {}), /title or some text/);
  assert.throws(() => V.create("oracle", { body: "x" }), /kind must be/);
  assert.throws(() => V.create("work", { body: "x", stage: "gold" }), /stage must be/);
  assert.throws(() => V.create("peniel", { body: "x", theme: "absolution" }), /theme must be/);
  assert.throws(() => V.create("chronicle", { body: "x\u0000y" }), /control character/);
  assert.throws(() => V.create("chronicle", { body: "x".repeat(100001) }), /longer than/);
  assert.throws(() => V.create("dream", { body: "x", associations: [{ node: "concept:sophia" }, { node: "concept:sophia" }] }), /repeated/);
  // fields a kind does not have are ignored on edit, never stored
  const c = V.create("chronicle", { body: "y", stage: "rubedo", theme: "repair", associations: [{ node: "concept:sophia" }] });
  assert.equal(c.stage, undefined); assert.equal(c.theme, undefined); assert.equal(c.associations, undefined);
});

test("vault: bookmarks point at the library by identifier only; notes are kept apart; missing references are refused", () => {
  const V = fresh();
  const x = G.extracts[0].id;
  const b = V.addBookmark("passage", x, "a note");
  assert.match(b.id, /^bm-[0-9a-f]{16}$/);
  assert.deepEqual(b.ref, { type: "passage", id: x });
  assert.ok(!JSON.stringify(b).includes(G.extracts[0].text.slice(0, 40)), "a bookmark stores no copy of the source text");
  V.addBookmark("entry", "concept:sophia");
  assert.throws(() => V.addBookmark("passage", "no:such:passage"), /not in the library/);
  assert.throws(() => V.addBookmark("entry", "no:such:entry"), /not in the library/);
  const b2 = V.annotate(b.id, "changed note");
  assert.equal(b2.note, "changed note"); assert.equal(b2.created, b.created);
  assert.ok(V.unbookmark(b.id)); assert.equal(V.listBookmarks().length, 1);
});

test("export → import → export is byte-identical, and preserves every record exactly", () => {
  const V = fresh();
  V.create("chronicle", { title: "Ünïcödé · “quotes” · <b>tags</b> & 'apostrophes'", body: "Line one\nLine two\ttabbed\r\nEnd 🜂", tags: ["a", "b"] });
  V.create("dream", { body: "Water", associations: [{ node: "concept:sophia", note: "" }, { node: "lux:cathedral", note: "n" }] });
  V.create("work", { body: "No theme" });
  V.create("work", { body: "Theme", stage: "albedo" });
  V.create("peniel", { title: "Gates", theme: null });
  V.addBookmark("passage", G.extracts[5].id, "kept");
  const t1 = V.exportText("2026-12-03T10:00:00.000Z");
  const doc = JSON.parse(t1);
  assert.equal(doc.format, "lux-ordo-sanctuary-vault"); assert.equal(doc.version, 1);
  assert.match(doc.notice, /unencrypted/);
  const W = fresh(Date.UTC(2030, 0, 1));
  const res = W.parse(t1);
  assert.ok(res.ok); assert.deepEqual(res.rejected, []); assert.deepEqual(res.warnings, []);
  W.load(res);
  assert.equal(W.dirty, false, "a freshly imported vault has nothing unexported");
  assert.equal(W.exportText("2026-12-03T10:00:00.000Z"), t1);
  assert.deepEqual(plain(() => W.list())(), plain(() => V.list())());
  assert.deepEqual(plain(() => W.listBookmarks())(), plain(() => V.listBookmarks())());
  // a UTF-8 byte-order mark is tolerated
  assert.ok(W.parse("﻿" + t1).ok);
});

test("import rejects malformed files whole, and malformed records one by one, with reasons; the vault is untouched until load", () => {
  const V = fresh();
  V.create("chronicle", { body: "keep me" });
  const good = JSON.parse(V.exportText("2026-12-03T10:00:00.000Z"));
  const e0 = good.entries[0];
  const file = (o) => JSON.stringify(o);
  const whole = [
    ["not json", "{", /not valid JSON/],
    ["not a vault", file({ hello: 1 }), /not a LUX ORDO Sanctuary vault/],
    ["array", "[]", /not a LUX ORDO Sanctuary vault/],
    ["future version", file({ ...good, version: 2 }), /version 2 is not supported/],
    ["unknown top-level field", file({ ...good, extra: 1 }), /unknown field/],
    ["entries not a list", file({ ...good, entries: {} }), /entries list/],
    ["too large", " ".repeat(5 * 1024 * 1024 + 1), /larger than 5 MB/],
    ["too many", file({ ...good, entries: Array(5001).fill(e0) }), /more than 5000/],
  ];
  for (const [name, text, re] of whole) {
    const r = V.parse(text);
    assert.equal(r.ok, false, name); assert.match(r.error, re, name);
  }
  assert.equal(V.parse(42).ok, false);
  const bad = [
    [{ ...e0, id: "ent-1" }, /id must look like/],
    [{ ...e0, kind: "prophecy" }, /kind must be/],
    [{ ...e0, body: 7 }, /body must be text/],
    [{ ...e0, body: "x".repeat(100001) }, /longer than 100000/],
    [{ ...e0, title: "a\u0007b" }, /control character/],
    [{ ...e0, created: "yesterday" }, /ISO 8601/],
    [{ ...e0, created: "2026-12-03T10:00:00Z", updated: "2026-12-02T10:00:00Z" }, /earlier than created/],
    [{ ...e0, score: 10 }, /unknown field/],
    [{ ...e0, stage: "rubedo" }, /only Great Work entries/],
    [{ ...e0, kind: "dream", associations: "serpent" }, /associations must be a list/],
    [{ ...e0, kind: "dream", associations: [{ node: "<script>" }] }, /not an identifier/],
    [{ ...e0, tags: ["x".repeat(41)] }, /longer than 40/],
    [{ ...e0, title: "", body: "" }, /title or some text/],
    ["a string", /not an object/],
    [null, /not an object/],
  ];
  const mixed = { ...good, entries: [e0, ...bad.map(([r]) => r), { ...e0 }],
                  bookmarks: [{ id: "bm-0000000000000001", ref: { type: "passage", id: "no:such" }, note: "", created: e0.created, updated: e0.created },
                              { id: "bm-0000000000000002", ref: { type: "url", id: "x" }, note: "", created: e0.created, updated: e0.created }] };
  const r = V.parse(file(mixed));
  assert.ok(r.ok);
  assert.equal(r.entries.length, 1, "only the first copy of the good entry");
  const reasons = r.rejected.filter((x) => x.kind === "entry").map((x) => x.reason);
  bad.forEach(([, re], i) => assert.match(reasons[i], re, `bad record ${i}`));
  assert.match(reasons.at(-1), /appears twice/);
  // a bookmark to something not in this library version is kept and flagged; an unknown ref type is rejected
  assert.equal(r.bookmarks.length, 1); assert.match(r.warnings.join("\n"), /not in this library version/);
  assert.match(r.rejected.find((x) => x.kind === "bookmark").reason, /passage or entry/);
  assert.equal(V.list()[0].body, "keep me", "parse alone never changes the vault");
});

test("import refuses prototype-pollution keys and never modifies Object.prototype", () => {
  const V = fresh();
  V.create("chronicle", { body: "x" });
  const good = JSON.parse(V.exportText("2026-12-03T10:00:00.000Z"));
  const evil = JSON.stringify(good).replace('"entries":[{', '"entries":[{"__proto__":{"polluted":true},"constructor":{"prototype":{"polluted":true}},');
  const r = V.parse(evil);
  assert.ok(r.ok); assert.equal(r.entries.length, 0);
  assert.match(r.rejected[0].reason, /unknown fields?: "__proto__"/);
  assert.equal({}.polluted, undefined); assert.equal(Object.prototype.polluted, undefined);
  const top = JSON.stringify(good).replace("{", '{"__proto__":{"polluted":true},');
  assert.equal(V.parse(top).ok, false);
});

test("separation: the vault engine never sees the graph; no Sanctuary code stores, sends or publishes anything", () => {
  const src = (f) => readFileSync(join(JS, f), "utf8");
  const vault = src("80-vault-engine.js"), sanct = src("85-sanctuary.js");
  for (const [name, s] of [["vault engine", vault], ["sanctuary", sanct]]) {
    for (const re of [/\bfetch\s*\(/, /XMLHttpRequest/, /sendBeacon/, /WebSocket/, /EventSource/, /localStorage/, /sessionStorage/, /indexedDB/,
                      /document\.cookie/, /history\.(push|replace)State/, /postMessage/, /\beval\s*\(/, /new Function\b/, /importScripts/, /navigator\.share/])
      assert.ok(!re.test(s), `${name} uses ${re}`);
  }
  assert.ok(!/LUX_GRAPH|LUX\.G\b|\bG\.(nodes|edges|extracts)/.test(vault), "the vault engine has no reference to the graph");
  assert.ok(!/LUX\.(oraculum|axis)\.\w+\s*\(\s*[^)]*\b(V\.|st\.|\$\("#ent-|body)/.test(sanct), "no vault text is passed to an engine");
  // nothing outside the Sanctuary can reach the vault: only keep() and a dirty flag are exposed
  assert.match(sanct, /LUX\.sanctuary = \{ keep: \(type, id\) => keep\(type, id\), get dirty\(\) \{ return V\.dirty; \} \};/);
  for (const f of readdirSync(JS).filter((f) => !/^8[05]-/.test(f))) {
    const s = src(f);
    assert.ok(!/LUX_VAULT|exportText|listBookmarks/.test(s), `${f} reaches into the vault`);
    const uses = [...s.matchAll(/LUX\.sanctuary\.(\w+)/g)].map((m) => m[1]);
    assert.ok(uses.every((u) => u === "keep"), `${f} uses LUX.sanctuary.${uses.join(",")}`);
  }
  // the research export builds only from the graph
  assert.ok(!/sanctuary|vault/i.test(src("50-export.js").replace(/LUX\.canSave|LUX\.saveFile/g, "")));
});

test("separation: the published graph holds no personal fields; the Sanctuary configuration holds only pointers and labelled prompts", () => {
  const g = load();
  const { errors } = validate(g);
  assert.deepEqual(errors, []);
  const s = JSON.stringify(G);
  for (const k of ["entries", "bookmarks", "lux-ordo-sanctuary-vault", "associations"]) assert.ok(!s.includes(`"${k}"`), `graph bundle carries ${k}`);
  const SA = G.sanctuary;
  assert.equal(SA.chambers.length, 6);
  for (const c of SA.chambers) { c.nodes.forEach((n) => assert.ok(N.has(n), n)); c.extracts.forEach((x) => assert.ok(X.has(x), x)); }
  const ex = new Map(G.extracts.map((x) => [x.id, x]));
  for (const st of SA.great_work) assert.ok(ex.get(st.extract).text.includes(st.proposal_label), st.id);
  assert.deepEqual(SA.great_work.filter((s) => s.proposal_label !== s.brief_label).map((s) => s.id), ["nigredo", "citrinitas"], "both namings kept where they differ");
  assert.match(SA.prompts_label, /not a source/);
  assert.match(SA.privacy.export, /unencrypted/); assert.match(SA.privacy.deletion, /not a secure erase/);
  // no progression, scoring, initiation or diagnosis anywhere in the vault's shape or the chamber code's logic
  const vaultV = fresh();
  const rec = vaultV.create("work", { body: "x", stage: "rubedo" });
  assert.deepEqual(Object.keys(rec).sort(), ["body", "created", "id", "kind", "stage", "tags", "title", "updated"]);
  const sanct = readFileSync(join(JS, "85-sanctuary.js"), "utf8");
  assert.ok(!/\b(score|level|rank|progress|xp|unlock|initiat\w*|diagnos\w*)\s*[:=+(]/i.test(sanct));
  // the prompts invite reflection; none predicts, diagnoses or claims contact with a being
  const prompts = [...SA.great_work, ...SA.peniel].map((p) => p.prompt).join(" ");
  assert.ok(!/\b(will happen|destiny|prophe|diagnos|disorder|angel says|spirit tells|message from)\b/i.test(prompts));
});

test("the knowledge graph is unchanged by v0.6: no entry, link, passage or reading added or altered", () => {
  const base = JSON.parse(readFileSync(join(ROOT, "tests", "baseline", "v0.4-graph.json"), "utf8"));
  assert.equal(G.nodes.length, 295); assert.equal(G.edges.length, 462); assert.equal(G.extracts.length, 405);
  assert.ok(base, "the v0.4 record hashes are checked record by record in regression-v04.test.mjs");
});

test("vault: exact UTF-8 export budget includes Unicode, JSON escaping and bookmark notes", () => {
  const V = fresh(), at = "2026-12-03T10:00:00.000Z";
  const body = '界"\\\n'.repeat(25000);
  const max = V.LIMITS.file_bytes;
  const size = () => Buffer.byteLength(V.exportText(at));
  const bm = V.addBookmark("entry", "concept:sophia", "");
  do {
    V.create("chronicle", { body });
  } while (max - size() > 350000);
  const entry = V.create("chronicle", { title: "boundary" });
  let remaining = max - size();
  while (remaining > 65000) {
    V.create("chronicle", { body: "x".repeat(Math.min(100000, remaining - 1000)) });
    remaining = max - size();
  }
  V.update(entry.id, { body: "x".repeat(remaining - 1) });
  assert.equal(size(), max - 1);
  V.annotate(bm.id, "x");
  const exact = V.exportText(at);
  assert.equal(Buffer.byteLength(exact), max);
  const W = fresh();
  W.load(W.parse(exact));
  assert.equal(W.exportText(at), exact);
  assert.match(W.parse(exact + " ").error, /larger than 5 MB/);
  for (const mutate of [
    () => V.create("chronicle", { title: "too large" }),
    () => V.update(entry.id, { title: "boundary!" }),
    () => V.addBookmark("entry", "concept:sophia", ""),
    () => V.annotate(bm.id, "xx"),
  ]) {
    V.markSaved();
    assert.throws(mutate, /5 MiB export limit/);
    assert.equal(V.exportText(at), exact);
    assert.equal(V.dirty, false);
  }
});

test("vault: canonical budget rejects a compact import that would expand past the limit", () => {
  const V = fresh();
  const current = V.create("chronicle", { body: "keep this" });
  const doc = JSON.parse(V.exportText());
  doc.entries = Array.from({ length: 53 }, (_, i) => ({
    id: "ent-" + i.toString(16).padStart(16, "0"), kind: "chronicle",
    created: doc.exported, updated: doc.exported, body: "x".repeat(i === 52 ? 0 : 100000),
    title: "entry",
  }));
  const raw = JSON.stringify(doc);
  doc.entries.at(-1).body = "x".repeat(V.LIMITS.file_bytes - Buffer.byteLength(raw));
  doc.notice = "x";
  // Fill the input exactly while leaving normalization overhead for the mandatory notice and tags.
  const input = JSON.stringify(doc);
  doc.entries.at(-1).body += "x".repeat(V.LIMITS.file_bytes - Buffer.byteLength(input));
  const result = V.parse(JSON.stringify(doc));
  assert.equal(result.ok, false);
  assert.match(result.error, /export limit/);
  assert.deepEqual(V.list(), [current]);
});

test("vault: validates real UTC calendar dates in the envelope, entries and bookmarks", () => {
  const V = fresh();
  V.create("chronicle", { title: "calendar" });
  V.addBookmark("entry", "concept:sophia", "");
  const doc = JSON.parse(V.exportText());
  for (const bad of ["2026-02-30T00:00:00Z", "1900-02-29T00:00:00Z", "2024-04-31T00:00:00Z", "2024-01-01T24:00:00Z", "2024-01-01T01:60:00Z", "2024-01-01T01:00:60Z"]) {
    assert.equal(V.parse(JSON.stringify({ ...doc, exported: bad })).ok, false, bad);
    const records = {
      ...doc, entries: [{ ...doc.entries[0], created: bad }],
      bookmarks: [{ ...doc.bookmarks[0], updated: bad }],
    };
    assert.equal(V.parse(JSON.stringify(records)).rejected.length, 2, bad);
    assert.throws(() => V.exportText(bad), /ISO 8601/);
  }
  for (const good of ["0000-01-01T00:00:00Z", "2000-02-29T23:59:59.1Z", "2024-02-29T00:00:00.01Z", "9999-12-31T23:59:59.999Z"]) {
    assert.equal(V.parse(V.exportText(good)).ok, true, good);
  }
});
