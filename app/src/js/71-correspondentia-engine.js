/* CORRESPONDENTIA 0.1 — one symbol, read across six traditions, from the Golden Thread graph only.

   symbol → for each tradition: its entries (an editorial grouping of existing historical entries, data/schema/hermetic-axis.json),
            the passages those entries stand on that name the symbol (each word at its own span), and the tradition's
            own lens prompts where HERMETIC supplies one
          → typed links between traditions that touch the symbol (evidence, register, editorial status kept)
          → LUX ORDO's own mythology, kept apart from the traditions
          → silences (a tradition with no such passage says nothing) and unresolved matters.

   It never writes what a symbol means. It shows where the sources name it and how they are linked, and leaves the
   meaning to the reader. Runs in the browser (window.LUX_CORRESPONDENTIA) and in Node (module.exports). */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.LUX_CORRESPONDENTIA = factory;
})(typeof self !== "undefined" ? self : this, function createCorrespondentia(G, O) {
  "use strict";
  const ENGINE = "CORRESPONDENTIA 0.1 · deterministic, over " + O.ENGINE;
  const AX = G.axis;
  const node = new Map(G.nodes.map((n) => [n.id, n]));
  const extract = new Map(G.extracts.map((x) => [x.id, x]));
  const source = new Map(G.sources.map((s) => [s.id, s]));
  const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
  const editorial = (e) => e.canon_standing === "editorial_candidate" || e.evidence === "derived";
  const OWN = new Set((AX.project_native || {}).sources || []);
  // a passage counts as the project's mythology only if it is from a listed source AND an original-mythology entry or link cites it
  const MYTHX = new Set();
  for (const n of G.nodes) if (n.register === "original_mythology") for (const r of n.refs || []) MYTHX.add(r.extract);
  for (const e of G.edges) if (e.register === "original_mythology") { MYTHX.add(e.locator.extract); for (const a of e.locator.also || []) MYTHX.add(a); }
  const TRAD = new Map();
  for (const t of AX.traditions) for (const m of t.members) TRAD.set(m, t.id);
  const tokens = (t) => [...String(t || "").matchAll(/[\p{L}\p{N}]+/gu)].map((m) => O.fold(m[0]));
  // a symbol word matches itself and its plain plural ("light", "lights"); nothing looser, so every match can be shown
  const forms = (w) => [w, w + "s", w + "es"];
  const names = (text, ws) => { const ts = new Set(tokens(text)); return ws.flatMap((w) => forms(w).filter((f) => ts.has(f))); };
  const edgesOf = new Map();
  for (const e of G.edges) for (const k of [e.from, e.to]) (edgesOf.get(k) || edgesOf.set(k, []).get(k)).push(e);
  const REL = { sense_of: "is one sense of", identity_claim: "is identical to", non_identity: "is distinct from", resemblance: "resembles",
    transmission: "passed into", pairs_with: "is paired with", member_of: "belongs to", recomposes: "recomposes", identified_with_in: "is identified with",
    associated_in_text: "is associated with", appears_in: "appears in", part_of: "is part of", reception_of: "is a reception of", interprets: "interprets",
    counterpart_in: "shares a name with", concerns: "concerns", form_of: "is a form of" };

  function compare(symbol) {
    const q = String(symbol || "").slice(0, 80).trim();
    const ws = [...new Set(O.content(q).length ? tokens(q).filter((w) => O.content(w).length) : [])];
    const out = { engine: ENGINE, symbol: q, words: ws, frame: O.frameOf(`What does ${q} symbolize?`), boundary: null,
                  rule: null, traditions: [], links: [], project_native: [], unresolved: [], passages: [], notes: [] };
    const pIndex = new Map();
    const cite = (xid) => {
      if (!extract.has(xid)) throw new Error("CORRESPONDENTIA tried to cite a passage that does not exist: " + xid);
      if (!pIndex.has(xid)) {
        const x = extract.get(xid), s = source.get(x.source);
        pIndex.set(xid, out.passages.length + 1);
        out.passages.push({ n: out.passages.length + 1, extract: xid, source: x.source, source_title: s.title, locator: x.locator, sha256: s.sha256 || null,
                            ...O.quoteOf(x, new Set(ws)) });
      }
      return pIndex.get(xid);
    };
    out.rule = { text: "The studio keeps four layers apart: mathematical, historical, symbolic, physical mechanism. Here it shows the historical and symbolic layers, as the sources state them.", cites: [cite(AX.rule.extract)] };
    if (!ws.length) { out.notes.push("Name a symbol: a word such as light, water or silence."); return out; }
    const kinds = O.boundaryKinds(q);
    if (kinds.length) { out.boundary = O.boundaryNotice(kinds); out.notes.push("Correspondences are read only as what texts say."); return out; }

    // passages that stand behind an entry: its own refs and the locators of its links
    const behind = (id) => {
      const xs = new Set((node.get(id).refs || []).map((r) => r.extract));
      for (const e of edgesOf.get(id) || []) if (!editorial(e)) { xs.add(e.locator.extract); for (const a of e.locator.also || []) xs.add(a); }
      return [...xs].sort(cmp);
    };
    const reading = (xid) => {
      const x = extract.get(xid), body = names(x.text, ws);
      if (!body.length) return null;
      const sp = O.spanQuote(x, body);
      return { n: cite(xid), extract: xid, words: sp.terms.filter((t) => t.where === "body").map(({ word, start, end, excerpt }) => ({ word, start, end, excerpt })), excerpts: sp.excerpts };
    };
    for (const t of AX.traditions) {
      const members = t.members.filter((m) => node.has(m));
      const entries = members.filter((m) => names(`${node.get(m).label} ${node.get(m).gloss || ""}`, ws).length)
        .map((m) => ({ id: m, label: node.get(m).label, gloss: node.get(m).gloss, register: node.get(m).register, status: node.get(m).status }));
      const xs = [...new Set(members.flatMap(behind))].sort(cmp);
      const readings = xs.map(reading).filter(Boolean).slice(0, 4);
      const lens = t.lens ? { extract: t.lens, n: cite(t.lens), text: extract.get(t.lens).text } : null;
      const speaks = !!(entries.length || readings.length);
      out.traditions.push({ id: t.id, label: t.label, classification: "editorial", note: t.note, members: members.length, lens,
        status: speaks ? "names" : "silent", entries, readings,
        silence: speaks ? null : members.length
          ? `None of the ${members.length} ${t.label} entries in the library, nor the passages they stand on, names ${ws.map((w) => `“${w}”`).join(", ")}.`
          : t.note });
    }
    // typed links between traditions that touch the symbol
    const seenE = new Set();
    for (const e of [...G.edges].sort((a, b) => cmp(a.id, b.id))) {
      const ta = TRAD.get(e.from), tb = TRAD.get(e.to);
      if (!ta || !tb || ta === tb || seenE.has(e.id)) continue;
      const ends = names(`${node.get(e.from).label} ${node.get(e.from).gloss || ""} ${node.get(e.to).label} ${node.get(e.to).gloss || ""}`, ws);
      const xs = [e.locator.extract, ...(e.locator.also || [])];
      const inText = xs.some((x) => names(extract.get(x).text, ws).length);
      if (!ends.length && !inText) continue;
      seenE.add(e.id);
      out.links.push({ edge: e.id, from: e.from, to: e.to, from_tradition: ta, to_tradition: tb, relation: e.relation,
        text: `${node.get(e.from).label} ${REL[e.relation] || e.relation.replace(/_/g, " ")} ${node.get(e.to).label}`,
        register: e.register, evidence: e.evidence, canon_standing: e.canon_standing, editorial: editorial(e),
        genealogy_level: (e.attributes && e.attributes.genealogy_level) || null, cites: xs.map(cite) });
    }
    // LUX ORDO's own mythology names the symbol too; it is shown apart, never as a tradition
    const own = O.searchPassages(ws.join(" "), 40).map((r) => extract.get(r.id))
      .filter((x) => names(x.text, ws).length && OWN.has(x.source) && MYTHX.has(x.id))
      .slice(0, 4);
    out.project_native = own.map((x) => reading(x.id)).filter(Boolean);

    const silent = out.traditions.filter((t) => t.status === "silent");
    if (silent.length) out.unresolved.push({ kind: "silence", text: `${silent.map((t) => t.label).join(", ")}: no passage in the corpus for this symbol. Silence in this library is not absence in the tradition.` });
    if (!out.links.length) out.unresolved.push({ kind: "no_links", text: "No typed link between two of these traditions touches this symbol. Any correspondence you see is yours to test, not the library's to assert." });
    out.unresolved.push({ kind: "classification", text: "Which entries count as which tradition is an editorial grouping, not a finding; each entry keeps its own sources and standing." });
    out.notes.push("Readings show where a source names the symbol, with the word marked at its place. What the symbol means in each tradition is the source's to say and yours to judge.");
    return out;
  }

  return { compare, SYMBOLS: AX.symbols.slice(), TRADITIONS: AX.traditions.map((t) => ({ id: t.id, label: t.label, members: t.members.length })), ENGINE };
});
