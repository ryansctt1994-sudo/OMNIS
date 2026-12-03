/* SANCTUARY · private vault engine. Pure: no DOM, no storage, no network, no graph.
   The vault lives in memory for one page session. It leaves only when the person exports it to a file they choose.
   It never receives the knowledge graph: references to library entries and passages are kept as plain identifiers,
   checked against a `knows(kind, id)` function the caller supplies, so nothing written here can reach the graph.
   Imported files are untrusted data: size, shape, every field's type and length, identifiers and dates are checked,
   unknown fields are refused, and a malformed record is rejected with a reason rather than repaired.
   Runs in the browser (window.LUX_VAULT) and in Node (module.exports). */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.LUX_VAULT = factory;
})(typeof self !== "undefined" ? self : this, function createVault(opts) {
  "use strict";
  opts = opts || {};
  const knows = typeof opts.knows === "function" ? opts.knows : () => true;
  const now = typeof opts.now === "function" ? opts.now : () => new Date().toISOString();
  const rand = typeof opts.random === "function" ? opts.random : () => {
    const c = typeof crypto !== "undefined" && crypto.getRandomValues ? crypto.getRandomValues(new Uint8Array(8)) : Array.from({ length: 8 }, () => Math.floor(Math.random() * 256));
    return Array.from(c, (b) => b.toString(16).padStart(2, "0")).join("");
  };

  const FORMAT = "lux-ordo-sanctuary-vault", VERSION = 1;
  const LIMITS = { file_bytes: 5 * 1024 * 1024, entries: 5000, bookmarks: 5000, title: 200, body: 100000, note: 20000, tag: 40, tags: 30, associations: 50, query: 200 };
  const KINDS = ["chronicle", "dream", "work", "peniel"];
  const STAGES = ["nigredo", "albedo", "citrinitas", "rubedo"];
  const THEMES = ["boundaries", "responsibility", "repair", "reconciliation"];
  const NOTICE = "LUX ORDO Sanctuary vault. Plain, unencrypted JSON: anyone who can open this file can read it.";
  const ID = { entry: /^ent-[0-9a-f]{16}$/, bookmark: /^bm-[0-9a-f]{16}$/ };
  const REF = /^[A-Za-z0-9][A-Za-z0-9:._\-]{0,159}$/;                       // graph identifiers: node or passage ids
  const DATE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,3})?Z$/;
  const CONTROL = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/;           // tab, newline and carriage return are allowed

  const entries = new Map(), bookmarks = new Map();
  let dirty = false;

  // ---------------------------------------------------------------- field checks (shared by editing and import)
  const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  const isObj = (o) => o !== null && typeof o === "object" && !Array.isArray(o);
  function str(v, name, max, required) {
    if (v === undefined || v === null || v === "") { if (required) throw new Error(`${name} is required`); return ""; }
    if (typeof v !== "string") throw new Error(`${name} must be text`);
    if (v.length > max) throw new Error(`${name} is longer than ${max} characters`);
    if (CONTROL.test(v)) throw new Error(`${name} contains a control character`);
    return v;
  }
  function date(v, name) {
    if (typeof v !== "string" || !DATE.test(v) || Number.isNaN(Date.parse(v))) throw new Error(`${name} must be an ISO 8601 UTC time`);
    const input = v.slice(0, 19) + "." + (v.slice(19, -1).slice(1)).padEnd(3, "0") + "Z";
    if (new Date(v).toISOString() !== input) throw new Error(`${name} must be a valid ISO 8601 UTC calendar time`);
    return v;
  }
  function onlyKeys(o, allowed, what) {
    const extra = Object.keys(o).filter((k) => !allowed.includes(k));
    if (extra.length) throw new Error(`${what} has unknown field${extra.length > 1 ? "s" : ""}: ${extra.map((k) => JSON.stringify(k)).join(", ")}`);
  }
  function tags(v) {
    if (v === undefined) return [];
    if (!Array.isArray(v)) throw new Error("tags must be a list");
    if (v.length > LIMITS.tags) throw new Error(`more than ${LIMITS.tags} tags`);
    const out = [];
    for (const t of v) { const s = str(t, "tag", LIMITS.tag, true).trim(); if (!s) throw new Error("empty tag"); if (!out.includes(s)) out.push(s); }
    return out;
  }
  function associations(v, warn) {
    if (v === undefined) return [];
    if (!Array.isArray(v)) throw new Error("associations must be a list");
    if (v.length > LIMITS.associations) throw new Error(`more than ${LIMITS.associations} associations`);
    const out = [], seen = new Set();
    for (const a of v) {
      if (!isObj(a)) throw new Error("each association must be an object");
      onlyKeys(a, ["node", "note"], "association");
      const node = str(a.node, "association node", 160, true);
      if (!REF.test(node)) throw new Error(`association node is not an identifier: ${JSON.stringify(node.slice(0, 40))}`);
      if (seen.has(node)) throw new Error(`association repeated: ${node}`);
      seen.add(node);
      if (!knows("node", node) && warn) warn(`association to ${node}, which is not in this library version (kept as written)`);
      out.push({ node, note: str(a.note, "association note", LIMITS.note, false) });
    }
    return out;
  }
  // canonical record shapes: fixed key order, so export → import → export is byte-identical
  function entryRecord(r, warn) {
    if (!isObj(r)) throw new Error("not an object");
    onlyKeys(r, ["id", "kind", "title", "body", "tags", "created", "updated", "stage", "theme", "associations"], "entry");
    if (typeof r.id !== "string" || !ID.entry.test(r.id)) throw new Error("id must look like ent- followed by 16 hex digits");
    if (!KINDS.includes(r.kind)) throw new Error(`kind must be one of ${KINDS.join(", ")}`);
    const out = { id: r.id, kind: r.kind, title: str(r.title, "title", LIMITS.title, false), body: str(r.body, "body", LIMITS.body, false),
                  tags: tags(r.tags), created: date(r.created, "created"), updated: date(r.updated, "updated") };
    if (!out.title && !out.body) throw new Error("an entry needs a title or some text");
    if (Date.parse(out.updated) < Date.parse(out.created)) throw new Error("updated is earlier than created");
    if (r.kind === "work") { if (r.stage !== undefined && r.stage !== null && !STAGES.includes(r.stage)) throw new Error(`stage must be one of ${STAGES.join(", ")} or absent`); out.stage = r.stage || null; }
    else if (own(r, "stage")) throw new Error("only Great Work entries have a stage");
    if (r.kind === "peniel") { if (r.theme !== undefined && r.theme !== null && !THEMES.includes(r.theme)) throw new Error(`theme must be one of ${THEMES.join(", ")} or absent`); out.theme = r.theme || null; }
    else if (own(r, "theme")) throw new Error("only PENIEL entries have a theme");
    if (r.kind === "dream") out.associations = associations(r.associations, warn);
    else if (own(r, "associations")) throw new Error("only dream entries have associations");
    return out;
  }
  function bookmarkRecord(r, warn) {
    if (!isObj(r)) throw new Error("not an object");
    onlyKeys(r, ["id", "ref", "note", "created", "updated"], "bookmark");
    if (typeof r.id !== "string" || !ID.bookmark.test(r.id)) throw new Error("id must look like bm- followed by 16 hex digits");
    if (!isObj(r.ref)) throw new Error("ref must be an object");
    onlyKeys(r.ref, ["type", "id"], "ref");
    if (r.ref.type !== "passage" && r.ref.type !== "entry") throw new Error("ref type must be passage or entry");
    if (typeof r.ref.id !== "string" || !REF.test(r.ref.id)) throw new Error("ref id is not an identifier");
    if (!knows(r.ref.type, r.ref.id) && warn) warn(`bookmark to ${r.ref.type} ${r.ref.id}, which is not in this library version (kept as written)`);
    const out = { id: r.id, ref: { type: r.ref.type, id: r.ref.id }, note: str(r.note, "note", LIMITS.note, false), created: date(r.created, "created"), updated: date(r.updated, "updated") };
    if (Date.parse(out.updated) < Date.parse(out.created)) throw new Error("updated is earlier than created");
    return out;
  }

  // ---------------------------------------------------------------- editing
  const newId = (prefix, map) => { for (;;) { const id = `${prefix}-${rand()}`; if (!map.has(id)) return id; } };
  function create(kind, fields) {
    if (entries.size >= LIMITS.entries) throw new Error(`the vault holds at most ${LIMITS.entries} entries`);
    const t = now();
    const r = entryRecord({ ...pick(fields, kind), id: newId("ent", entries), kind, created: t, updated: t });
    store(entries, r); return clone(r);
  }
  function update(id, fields) {
    const old = entries.get(id); if (!old) throw new Error("no such entry");
    const r = entryRecord({ ...strip(old), ...pick(fields, old.kind), id, kind: old.kind, created: old.created, updated: later(old.updated) });
    store(entries, r); return clone(r);
  }
  function remove(id) { const had = entries.delete(id); if (had) dirty = true; return had; }
  function addBookmark(type, refId, note) {
    if (bookmarks.size >= LIMITS.bookmarks) throw new Error(`the vault holds at most ${LIMITS.bookmarks} bookmarks`);
    if (!knows(type, refId)) throw new Error(`${type} ${refId} is not in the library`);
    const t = now();
    const r = bookmarkRecord({ id: newId("bm", bookmarks), ref: { type, id: refId }, note: note || "", created: t, updated: t });
    store(bookmarks, r); return clone(r);
  }
  function annotate(id, note) {
    const old = bookmarks.get(id); if (!old) throw new Error("no such bookmark");
    const r = bookmarkRecord({ ...old, note, updated: later(old.updated) }); store(bookmarks, r); return clone(r);
  }
  function unbookmark(id) { const had = bookmarks.delete(id); if (had) dirty = true; return had; }
  function clear() { entries.clear(); bookmarks.clear(); dirty = false; }
  // only the fields a person edits; identity, kind and times are the engine's
  function pick(f, kind) {
    f = f || {}; const o = {};
    for (const k of ["title", "body", "tags"]) if (own(f, k)) o[k] = f[k];
    if (kind === "work" && own(f, "stage")) o.stage = f.stage;
    if (kind === "peniel" && own(f, "theme")) o.theme = f.theme;
    if (kind === "dream" && own(f, "associations")) o.associations = f.associations;
    return o;
  }
  const strip = (r) => { const o = { ...r }; if (o.stage === null) delete o.stage; if (o.theme === null) delete o.theme; return o; };
  const later = (prev) => { const t = now(); return Date.parse(t) < Date.parse(prev) ? prev : t; };
  const clone = (r) => JSON.parse(JSON.stringify(r));

  // ---------------------------------------------------------------- reading
  const fold = (s) => String(s).normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const order = (a, b) => (a.created < b.created ? -1 : a.created > b.created ? 1 : a.id < b.id ? -1 : 1);
  function list(kind) { return [...entries.values()].filter((r) => !kind || r.kind === kind).sort(order).map(clone); }
  function search(q, kind) {
    const words = fold(str(q, "search", LIMITS.query, false)).split(/\s+/).filter(Boolean);
    if (!words.length) return list(kind);
    return list(kind).filter((r) => { const hay = fold([r.title, r.body, ...r.tags, ...(r.associations || []).map((a) => a.note)].join("\n")); return words.every((w) => hay.includes(w)); });
  }
  const get = (id) => (entries.has(id) ? clone(entries.get(id)) : null);
  const listBookmarks = () => [...bookmarks.values()].sort(order).map(clone);

  // ---------------------------------------------------------------- export and import
  const encoder = new TextEncoder();
  const bytes = (text) => encoder.encode(text).length;
  const budgetTimestamp = "2000-01-01T00:00:00.000Z";
  const serialize = (exported, entries, bookmarks) =>
    JSON.stringify({ format: FORMAT, version: VERSION, notice: NOTICE, exported, entries, bookmarks }) + "\n";
  function checkBudget(nextEntries, nextBookmarks) {
    if (bytes(serialize(budgetTimestamp, nextEntries, nextBookmarks)) > LIMITS.file_bytes) {
      throw new Error("The vault would exceed the 5 MiB export limit");
    }
  }
  function store(map, record) {
    const next = new Map(map).set(record.id, record);
    checkBudget([...(map === entries ? next : entries).values()], [...(map === bookmarks ? next : bookmarks).values()]);
    map.set(record.id, record);
    dirty = true;
  }
  function exportText(at = now()) {
    return serialize(date(at, "exported"), list(), listBookmarks());
  }
  function markSaved() { dirty = false; }
  // parse never touches the vault; load() replaces the vault with a parse result
  function parse(text) {
    const res = { ok: false, error: null, entries: [], bookmarks: [], rejected: [], warnings: [] };
    if (typeof text !== "string") { res.error = "The file could not be read as text."; return res; }
    if (bytes(text) > LIMITS.file_bytes) { res.error = `The file is larger than ${LIMITS.file_bytes / 1024 / 1024} MB.`; return res; }
    let doc;
    try { doc = JSON.parse(text.replace(/^﻿/, "")); } catch (e) { res.error = "The file is not valid JSON."; return res; }
    if (!isObj(doc) || doc.format !== FORMAT) { res.error = "This is not a LUX ORDO Sanctuary vault file."; return res; }
    if (doc.version !== VERSION) { res.error = `Vault format version ${JSON.stringify(doc.version)} is not supported (this release reads version ${VERSION}).`; return res; }
    try {
      onlyKeys(doc, ["format", "version", "notice", "exported", "entries", "bookmarks"], "vault");
      date(doc.exported, "exported");
    } catch (e) { res.error = e.message + "."; return res; }
    if (!Array.isArray(doc.entries) || !Array.isArray(doc.bookmarks)) { res.error = "The vault must contain an entries list and a bookmarks list."; return res; }
    if (doc.entries.length > LIMITS.entries || doc.bookmarks.length > LIMITS.bookmarks) { res.error = `The vault holds more than ${LIMITS.entries} entries or bookmarks.`; return res; }
    const take = (arr, kind, fn, out) => {
      const ids = new Set();
      arr.forEach((r, i) => {
        const warns = [];
        try {
          const rec = fn(r, (w) => warns.push(w));
          if (ids.has(rec.id)) throw new Error(`id ${rec.id} appears twice`);
          ids.add(rec.id); out.push(rec); res.warnings.push(...warns.map((w) => `${kind} ${i + 1}: ${w}`));
        } catch (e) { res.rejected.push({ kind, index: i, reason: e.message }); }
      });
    };
    take(doc.entries, "entry", entryRecord, res.entries);
    take(doc.bookmarks, "bookmark", bookmarkRecord, res.bookmarks);
    try { checkBudget(res.entries, res.bookmarks); } catch (e) { res.error = e.message; return res; }
    res.ok = true; return res;
  }
  function load(parsed) {
    if (!parsed || !parsed.ok) throw new Error("nothing valid to load");
    const nextEntries = parsed.entries.map((r) => entryRecord(r));
    const nextBookmarks = parsed.bookmarks.map((r) => bookmarkRecord(r));
    checkBudget(nextEntries, nextBookmarks);
    clear();
    for (const r of nextEntries) entries.set(r.id, r);
    for (const r of nextBookmarks) bookmarks.set(r.id, r);
    dirty = Boolean(parsed.rejected?.length);
    return { entries: entries.size, bookmarks: bookmarks.size };
  }

  return { FORMAT, VERSION, LIMITS, KINDS, STAGES, THEMES, NOTICE,
           create, update, remove, get, list, search, addBookmark, annotate, unbookmark, listBookmarks, clear,
           exportText, parse, load, markSaved,
           get dirty() { return dirty; }, get size() { return entries.size + bookmarks.size; } };
});
