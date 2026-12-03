/* CHOIR 0.2 — the Council of Nine, a deterministic reading of one question through nine designed lenses.

   Each lens is read from records already in the graph, never written here:
   - the order's atlas fields (virtue, faculty, shadow, covenant, emblem, triad), from the SYMBOLICA seed, cited sym:orders[i];
   - its proposal virtue (LUX ORDO OS proposal §V), cited os:choir:<order>;
   - versioned readings where atlas and proposal (or later descriptions) disagree, kept side by side, unresolved;
   - its historical background: the order's typed links to historical traditions.

   question → ORACULUM (shared retrieval) → candidate passages the question reaches
            → per selected order: passages that name its lens words (reading) and its shadow words (shadow examination)
            → abstention when no such passage exists
            → complementary readings (one passage, several lenses), tensions (a passage one lens reads that names another's shadow),
              disagreements (the lenses' own versioned definitions; the sources' own contradictions), unresolved matters.

   What it never does: write a sentence that a cited passage does not carry; speak as an angel or in the first person;
   count votes, rank the orders, form a consensus or give a verdict; answer questions about prediction, harm, hidden
   beings, powers or physical effects (those return ORACULUM's boundary and the corpus's own limits, and every order abstains).
   Silent Throne: the reader decides. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.LUX_CHOIR = factory;
})(typeof self !== "undefined" ? self : this, function createChoir(G, O) {
  "use strict";
  const ENGINE = "CHOIR 0.2 · deterministic, over " + O.ENGINE;
  const node = new Map(G.nodes.map((n) => [n.id, n]));
  const extract = new Map(G.extracts.map((x) => [x.id, x]));
  const source = new Map(G.sources.map((s) => [s.id, s]));
  const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
  const editorial = (e) => e.canon_standing === "editorial_candidate" || e.evidence === "derived";

  // ---------------------------------------------------------------- word forms
  // a light, fixed stemmer so "protect", "protection" and "protective" meet, and "community" does not meet "communication"
  const stem = (w) => w.replace(/ies$/, "y").replace(/(ations?|ions?|ings?|ive|ed|es|s|e)$/, "").replace(/y$/, "i");
  const words = (t) => O.content(t);
  // the words of a passage as written (folded for case and accents only), so a reading reports the word the passage uses
  const surface = (t) => String(t || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim().split(/\s+/).filter((w) => w.length > 2);

  // ---------------------------------------------------------------- the nine lenses, from the graph
  const ORDER_IDS = ["seraphim", "cherubim", "thrones", "dominions", "virtues", "powers", "principalities", "archangels", "angels"].map((k) => "symbolica:" + k);
  const TRIAD_OF = new Map(G.edges.filter((e) => e.relation === "member_of" && e.to.startsWith("symbolica:triad:")).map((e) => [e.from, e]));
  const METHOD = ["sym:readme:2", "sym:readme:purpose"];          // what the archetypes are, and what rank may not confer
  for (const x of METHOD) if (!extract.has(x)) throw new Error("CHOIR: method passage missing: " + x);

  const LENSES = ORDER_IDS.map((id, i) => {
    const n = node.get(id);
    if (!n) throw new Error("CHOIR: order missing from the graph: " + id);
    const a = n.attributes, key = id.split(":")[1];
    const atlasX = `sym:orders[${i}]`, propX = `os:choir:${key}`;
    if (!extract.has(atlasX) || extract.get(atlasX).fields.order !== n.label) throw new Error("CHOIR: atlas row does not match " + id);
    const versions = (field, atlasValue) => {
      const iv = G.interpretations.find((v) => v.subject === id && v.field === field);
      if (iv) return { interpretation: iv.id, resolution: iv.resolution, variants: iv.variants.map((v) => ({ value: v.value, version: v.version, extract: v.extract, evidence: v.evidence })) };
      const vs = [{ value: atlasValue, version: "CHOIR SYMBOLICA 1.0 atlas", extract: atlasX, evidence: "textual" }];
      if (field === "virtue" && extract.has(propX)) {
        const pv = extract.get(propX).fields.virtue;
        if (pv !== atlasValue) throw new Error(`CHOIR: ${id} atlas and proposal differ (${atlasValue} / ${pv}) but no versioned reading records it`);
        vs.push({ value: pv, version: "LUX ORDO OS proposal §V", extract: propX, evidence: "textual" });
      }
      return { interpretation: null, resolution: vs.length > 1 ? "agree" : "single source", variants: vs };
    };
    const virtue = versions("virtue", a.virtue), shadow = versions("shadow", a.shadow);
    const [cGood, cLimit] = a.covenant.split(/\s+without\s+/i);
    const term = (value, role, from) => words(value).map((w) => ({ w, s: stem(w), value, role, from }));
    const lensTerms = [
      ...term(n.label, "name", "atlas"),
      ...virtue.variants.flatMap((v) => term(v.value, "virtue", v.version)),
      ...term(a.faculty, "faculty", "atlas"),
      ...term(cGood, "covenant", "atlas"),
    ];
    const shadowTerms = [
      ...shadow.variants.flatMap((v) => term(v.value, "shadow", v.version)),
      ...(cLimit ? term(cLimit, "covenant limit", "atlas") : []),
    ];
    const history = G.edges.filter((e) => e.from === id && !editorial(e) && e.to.startsWith("hist:")).sort((p, q) => cmp(p.id, q.id))
      .map((e) => ({ edge: e.id, relation: e.relation, to: e.to, label: node.get(e.to).label, register: e.register, evidence: e.evidence, extract: e.locator.extract }));
    const triad = TRIAD_OF.get(id);
    return { id, key, label: n.label, triad: triad ? node.get(triad.to).label : a.sphere, triad_edge: triad ? triad.id : null,
             emblem: a.emblem, faculty: a.faculty, covenant: a.covenant, atlas: atlasX, proposal: extract.has(propX) ? propX : null,
             dionysius_chapter: a.dionysius_chapter, register: n.register, canon_standing: n.canon_standing,
             virtue, shadow, lensTerms, shadowTerms, history };
  });
  const LENS = new Map(LENSES.map((l) => [l.id, l]));

  // An order's own name matches only itself (singular or plural): "Dominions" must not meet "domination".
  const hits = (terms, ws) => {
    const have = new Map(), raw = new Set(ws);
    for (const w of ws) { const s = stem(w); if (!have.has(s)) have.set(s, w); }
    const out = [];
    for (const t of terms) {
      const found = t.role === "name" ? [t.w, t.w + "s", t.w.replace(/s$/, "")].find((w) => raw.has(w)) : have.get(t.s);
      if (found && !out.some((o) => o.s === t.s && o.role === t.role)) out.push({ ...t, found });
    }
    return out;
  };

  // ---------------------------------------------------------------- convene
  function convene(question, opts = {}) {
    const q = String(question || "").slice(0, 500).trim();
    // v0.4.1: an omitted selection means all nine; an explicit empty selection means none; unknown names are reported
    const asked = opts.orders === undefined || opts.orders === null ? null : [].concat(opts.orders).map(String);
    const known = (o) => ORDER_IDS.includes(o) || ORDER_IDS.includes("symbolica:" + o);
    const chosen = asked === null ? ORDER_IDS : ORDER_IDS.filter((id) => asked.includes(id) || asked.includes(id.split(":")[1]));
    const out = { engine: ENGINE, question: q, selection: asked === null ? "all (none specified)" : "explicit", orders: chosen,
                  unknown_orders: asked === null ? [] : asked.filter((o) => !known(o)), frame: null, boundary: null, boundary_kinds: [], grounding: null, perspectives: [],
                  complementary: [], tensions: [], disagreements: [], unresolved: [], passages: [], method: [], notes: [] };

    const pIndex = new Map();
    const cite = (xid, want) => {
      if (!extract.has(xid)) throw new Error("CHOIR tried to cite a passage that does not exist: " + xid);
      if (!pIndex.has(xid)) {
        const x = extract.get(xid), s = source.get(x.source);
        pIndex.set(xid, out.passages.length + 1);
        out.passages.push({ n: out.passages.length + 1, extract: xid, source: x.source, source_title: s.title, locator: x.locator,
                            sha256: s.sha256 || null, ...O.quoteOf(x, new Set((want || []).flatMap((w) => words(w)))) });
      }
      return pIndex.get(xid);
    };
    // the method passages are cited first, on every convening: what the nine are, and what they are not
    out.method = [
      { text: "The nine are reflective prompts, designed as modern proposals: not angels, not messengers, not ranks, and not diagnoses of any person.", cites: [cite(METHOD[0], ["prompts", "supernatural", "proposals"])] },
      { text: "No hierarchy or rank among them confers authority; human accountability remains with the reader.", cites: [cite(METHOD[1], ["rank", "hierarchy", "dominate"])] },
    ];
    if (!q) { out.notes.push("Name a question or mystery for the council to read."); return out; }
    if (out.unknown_orders.length) out.notes.push(`Not an order of the Choir: ${out.unknown_orders.join(", ")}.`);
    if (!chosen.length) { out.notes.push("No perspective is selected, so none reads. Select at least one."); return out; }

    const base = O.ask(q);
    out.frame = base.frame;
    const remap = (cs) => (cs || []).map((n) => cite(base.passages[n - 1].extract, words(q)));
    out.grounding = { anchors: base.anchors.map((a) => ({ id: a.id, label: a.label })), intent: base.intent,
                      oraculum_passages: base.passages.length };

    // boundary questions: the council does not read them. ORACULUM's notice and the corpus's own limits are shown instead.
    out.boundary_kinds = base.boundary_kinds || [];
    if (base.boundary) {
      out.boundary = base.boundary + " The council does not convene on such questions: every perspective abstains.";
      out.limits = base.response.filter((s) => s.edge).slice(0, 4).map((s) => ({ edge: s.edge, text: s.text, cites: remap(s.cites) }));
      for (const id of chosen) out.perspectives.push(abstain(LENS.get(id), "boundary", "This question asks for prediction, power, protection, harm or presence beyond the texts. No lens reads that.", cite));
      out.notes.push("Ask about what the texts say (a symbol, a figure, a tension in the sources) and the council can read it.");
      return out;
    }

    // candidate passages: those ORACULUM cites for the question, and those whose words the question shares
    const qWords = new Set(words(q));
    const cand = new Map();
    for (const p of base.passages) cand.set(p.extract, { id: p.extract, rel: 1, via: "oraculum" });
    for (const r of O.searchPassages(q, 60)) {
      const c = cand.get(r.id);
      if (c) c.rel = Math.max(c.rel, r.score); else cand.set(r.id, { id: r.id, rel: r.score, via: "search" });
    }
    // a lens may only read a passage the question itself reaches; its own defining rows are not evidence about the question
    const own = new Set(LENSES.flatMap((l) => [l.atlas, l.proposal]).filter(Boolean));
    const C = [...cand.values()].filter((c) => !own.has(c.id)).map((c) => {
      const x = extract.get(c.id);
      return { ...c, words: surface(x.title + " " + x.text) };
    }).sort((a, b) => b.rel - a.rel || cmp(a.id, b.id));
    out.grounding.candidates = C.length;

    const MAXR = 3, MAXS = 2;
    const readBy = new Map();                         // extract -> [{order, terms}]
    for (const id of chosen) {
      const L = LENS.get(id);
      const reading = C.map((c) => ({ c, h: hits(L.lensTerms, c.words) })).filter((r) => r.h.length)
        .sort((a, b) => b.c.rel * (1 + b.h.length) - a.c.rel * (1 + a.h.length) || cmp(a.c.id, b.c.id)).slice(0, MAXR);
      const shadow = C.map((c) => ({ c, h: hits(L.shadowTerms, c.words) })).filter((r) => r.h.length)
        .sort((a, b) => b.c.rel * (1 + b.h.length) - a.c.rel * (1 + a.h.length) || cmp(a.c.id, b.c.id)).slice(0, MAXS);
      if (!reading.length) {
        out.perspectives.push(abstain(L, "no_source", `No passage this question reaches names ${list(L.lensTerms)}. The ${L.label} abstain rather than speak without a source.`, cite));
        continue;
      }
      const items = reading.map((r) => {
        const n = cite(r.c.id, [...qWords, ...r.h.map((t) => t.found)]);
        (readBy.get(r.c.id) || readBy.set(r.c.id, []).get(r.c.id)).push({ order: id, terms: r.h });
        const sp = spans(r.c.id, r.h);
        return { n, extract: r.c.id, via: r.c.via, ...sp, text: namesText(n, sp.terms) + matchedFrom(r.h) + "." };
      });
      out.perspectives.push({ order: id, label: L.label, triad: L.triad, status: "reads", lens: lensOut(L, cite),
                              reading: items, shadow: shadowOut(L, shadow, cite, qWords) });
    }

    // complementary: one passage that several lenses read, each for its own words
    for (const [xid, rs] of [...readBy].sort((a, b) => pIndex.get(a[0]) - pIndex.get(b[0]))) {
      if (rs.length < 2) continue;
      out.complementary.push({ n: pIndex.get(xid), extract: xid, orders: rs.map((r) => r.order),
        text: `Passage ${pIndex.get(xid)} is read by ${rs.map((r) => `the ${LENS.get(r.order).label} (${quoteList(r.terms.map((t) => t.found))})`).join(", ")}.` });
    }
    // tensions: a passage one lens reads names another lens's shadow
    for (const [xid, rs] of [...readBy].sort((a, b) => pIndex.get(a[0]) - pIndex.get(b[0]))) {
      const ws = surface(extract.get(xid).title + " " + extract.get(xid).text);
      for (const r of rs) for (const other of chosen) {
        if (other === r.order) continue;
        const sh = hits(LENS.get(other).shadowTerms.filter((t) => t.role === "shadow"), ws);
        if (!sh.length) continue;
        out.tensions.push({ n: pIndex.get(xid), extract: xid, reader: r.order, shadow_of: other,
          text: `Passage ${pIndex.get(xid)}, read by the ${LENS.get(r.order).label} for ${quoteList(r.terms.map((t) => t.found))}, also names ${quoteList(sh.map((t) => t.found))}: the shadow the ${LENS.get(other).label} examine.` });
      }
    }
    // disagreements: about the lenses themselves (versioned definitions) and in the sources (ORACULUM's contradictions)
    for (const id of chosen) for (const f of ["virtue", "shadow"]) {
      const v = LENS.get(id)[f];
      if (!v.interpretation) continue;
      out.disagreements.push({ kind: "lens_definition", order: id, field: f, interpretation: v.interpretation, resolution: v.resolution,
        text: `Which ${f} belongs to the ${LENS.get(id).label}? ${v.variants.map((x) => `${x.value} (${x.version})`).join(" or ")}. Kept as versions; not resolved.`,
        cites: v.variants.map((x) => cite(x.extract, [x.value])) });
    }
    for (const c of base.contradictions) {
      if (c.kind === "versioned_reading") out.disagreements.push({ kind: "source_versions", text: `${c.question} ${c.variants.map((v) => v.value).join(" or ")} (${c.resolution}).`, cites: c.variants.flatMap((v) => remap(v.cites)) });
      else out.disagreements.push({ kind: "source_" + c.kind, text: c.text, cites: remap(c.cites) });
    }
    // unresolved: what the sources leave open, and who abstained
    for (const u of base.unresolved) out.unresolved.push({ kind: u.kind, text: u.text, cites: remap(u.cites) });
    const abst = out.perspectives.filter((p) => p.status === "abstains");
    if (abst.length) out.unresolved.push({ kind: "abstention", text: `${abst.map((p) => p.label).join(", ")} found no passage for their lens and did not speak. An abstention is not a dissent.`, cites: [] });

    out.notes.push("Each reading points at a passage and the lens words it names; it does not say what the passage means for you. Open the passage before relying on it.");
    out.notes.push("The perspectives are not counted against each other. No number of them agreeing makes a reading true.");
    return out;
  }

  // ---------------------------------------------------------------- shapes
  const quoteList = (ws) => [...new Set(ws)].map((w) => `“${w}”`).join(", ");
  const list = (ts) => [...new Set(ts.filter((t) => t.role !== "name").map((t) => t.value))].join(", ");
  const matchedFrom = (h) => {
    // say so when every lens word matched comes only from a non-atlas version of the definition
    const vers = [...new Set(h.map((t) => t.from))];
    return vers.length === 1 && !/atlas/.test(vers[0]) ? ` (lens word from the ${vers[0]} version only)` : "";
  };
  // v0.4.1: every reported word is tied to its own character span in the passage, and the excerpts shown are the
  // literal sentences that contain those spans. A word found only in the passage's title is said to be in the title.
  function spans(xid, h) {
    const sp = O.spanQuote(extract.get(xid), h.map((t) => t.found));
    const terms = h.map((t) => { const s = sp.terms.find((x) => x.word === O.fold(t.found));
      return { ...termOut(t), where: s.where, start: s.start, end: s.end, excerpt: s.excerpt }; });
    if (terms.some((t) => t.where === "absent")) throw new Error(`CHOIR claimed a word its passage lacks: ${xid}`);
    return { terms, excerpts: sp.excerpts };
  }
  function namesText(n, terms) {
    const body = terms.filter((t) => t.where === "body").map((t) => t.word), title = terms.filter((t) => t.where === "title").map((t) => t.word);
    if (!body.length) return `Only the title of passage ${n} names ${quoteList(title)}; its text does not`;
    return `Passage ${n} names ${quoteList(body)}${title.length ? `; ${quoteList(title)} only in its title` : ""}`;
  }
  const termOut = (t) => ({ word: t.found, lens_word: t.value, role: t.role, version: t.from });
  function lensOut(L, cite) {
    return { virtue: { ...L.virtue, variants: L.virtue.variants.map((v) => ({ ...v, cites: [cite(v.extract, [v.value])] })) },
             shadow: { ...L.shadow, variants: L.shadow.variants.map((v) => ({ ...v, cites: [cite(v.extract, [v.value])] })) },
             faculty: L.faculty, covenant: L.covenant, emblem: L.emblem, triad: L.triad, register: L.register, canon_standing: L.canon_standing,
             cites: [cite(L.atlas, [L.covenant])],
             history: L.history.map((h) => ({ ...h, cites: [cite(h.extract, words(h.label))] })),
             prompt: `Template prompt from the atlas row: where does this question call for ${L.virtue.variants[0].value.toLowerCase()} (${L.covenant.toLowerCase()}), and where could it turn into ${L.shadow.variants.map((v) => v.value.toLowerCase()).join(" or ")}?` };
  }
  function shadowOut(L, shadow, cite, qWords) {
    return { prompt: `Where could ${L.virtue.variants[0].value.toLowerCase()} turn into ${L.shadow.variants.map((v) => v.value.toLowerCase()).join(" or ")}?`,
             passages: shadow.map((r) => { const n = cite(r.c.id, [...qWords, ...r.h.map((t) => t.found)]);
               const sp = spans(r.c.id, r.h); return { n, extract: r.c.id, ...sp, text: namesText(n, sp.terms) + "." }; }),
             empty: shadow.length ? null : `No passage this question reaches names ${list(L.shadowTerms)}. The shadow stays a question, unanswered.` };
  }
  function abstain(L, reason, text, cite) {
    return { order: L.id, label: L.label, triad: L.triad, status: "abstains", reason, text, reading: [], shadow: null, lens: lensOut(L, cite) };
  }

  return { convene, LENSES: LENSES.map((L) => ({ id: L.id, key: L.key, label: L.label, triad: L.triad, emblem: L.emblem, virtue: L.virtue.variants.map((v) => v.value),
           shadow: L.shadow.variants.map((v) => v.value), covenant: L.covenant, faculty: L.faculty })), ENGINE };
});
