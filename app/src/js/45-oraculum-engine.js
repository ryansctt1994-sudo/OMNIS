/* ORACULUM 0.3 — a deterministic inquiry engine over the Golden Thread graph.
   No model, no network, no randomness: the same question over the same graph gives the same answer.

   question → reading the question (intent, entities) → graph retrieval (links, paths, passages)
            → interpretive examination (by register) → contradiction examination (competing readings,
              rejected or disputed claims, missing sources) → response built only from cited links.

   Guarantees, enforced by tests:
   - every citation is an existing passage; every sentence in the response cites the passage its link cites;
   - editorial links are listed apart and never appear in the response as established;
   - the engine reports what sources say. It makes no prophecy, revelation or supernatural claim, and gives
     no instruction: the reader decides (Silent Throne).

   Runs in the browser (window.LUX_ORACULUM) and in Node (module.exports), from the same file. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.LUX_ORACULUM = factory;
})(typeof self !== "undefined" ? self : this, function createOraculum(G) {
  "use strict";
  const ENGINE = "ORACULUM 0.3 · deterministic graph retrieval";
  const node = new Map(G.nodes.map((n) => [n.id, n]));
  const extract = new Map(G.extracts.map((x) => [x.id, x]));
  const source = new Map(G.sources.map((s) => [s.id, s]));
  const interp = G.interpretations;
  const adj = new Map();
  for (const e of G.edges) for (const k of [e.from, e.to]) (adj.get(k) || adj.set(k, []).get(k)).push(e);
  const edgesOf = (id) => adj.get(id) || [];
  const editorial = (e) => e.canon_standing === "editorial_candidate" || e.evidence === "derived";
  const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

  // ---------------------------------------------------------------- text
  const STOP = new Set(("a an and are as at be between by can could did do does for from how i in into is it its me my of on or " +
    "than that the their them then there these they this to was what when where which who whom whose why with within would you your " +
    "about tell explain show relate related relationship relation same identical one being does doesnt corpus source sources say says " +
    "according graph oraculum mean meaning compare comparison versus vs any all not").split(" "));
  const fold = (t) => String(t || "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const stem = (w) => (w.length > 4 && w.endsWith("s") && !w.endsWith("ss") ? w.slice(0, -1) : w);
  const words = (t) => fold(t).replace(/[^a-z0-9]+/g, " ").trim().split(/\s+/).filter(Boolean).map(stem);
  const content = (t) => words(t).filter((w) => !STOP.has(w) && (w.length > 1 || /\d/.test(w)));
  const head = (label) => label.split(/:| — | – |\(/)[0];

  // ---------------------------------------------------------------- node index
  const nodeIndex = G.nodes.filter((n) => n.status !== "unsourced_v0_1").map((n) => {
    const label = content(n.label.replace(/\(.*?\)/g, " "));
    const hd = content(head(n.label));
    const full = content(n.label);
    const idTail = content(n.id.split(":").slice(1).join(" "));
    const alias = content([...(n.attributes?.epithets || [])].join(" "));
    const gloss = content(n.gloss || "");
    return { n, label: new Set(label), full: new Set(full), idTail: new Set(idTail), alias: new Set(alias), gloss: new Set(gloss),
             phrase: " " + label.join(" ") + " ", headPhrase: " " + hd.join(" ") + " ", head: new Set(hd), headKey: hd.join(" "),
             size: Math.max(1, label.length), degree: edgesOf(n.id).length };
  });

  function scoreNodes(q) {
    const qt = content(q), qs = " " + qt.join(" ") + " ";
    const out = [];
    for (const ix of nodeIndex) {
      let s = 0; const matched = new Set();
      for (const w of new Set(qt)) {
        if (ix.label.has(w)) { s += 3; matched.add(w); }
        else if (ix.full.has(w) || ix.idTail.has(w)) { s += 1.5; matched.add(w); }
        else if (ix.alias.has(w)) { s += 1.2; matched.add(w); }
        else if (ix.gloss.has(w)) s += 0.25;
      }
      if (!matched.size) continue;
      if (ix.size && qs.includes(ix.phrase)) s += 4;                   // the whole label appears in the question
      else if (ix.head.size && qs.includes(ix.headPhrase)) s += 3;     // or its name before any subtitle
      const cover = Math.max([...ix.label].filter((w) => matched.has(w)).length / ix.size,
                             ix.head.size ? [...ix.head].filter((w) => matched.has(w)).length / ix.head.size : 0);
      s = s * (0.5 + 0.5 * cover) + Math.log2(1 + ix.degree) * 0.15;  // prefer complete, well-connected matches
      out.push({ id: ix.n.id, score: +s.toFixed(4), matched: [...matched].sort(), cover, headKey: ix.headKey });
    }
    return out.sort((a, b) => b.score - a.score || cmp(a.id, b.id));
  }

  // anchors: greedily cover the question's words with the best whole-name matches. When one name belongs
  // to several entries (Typhon in the Lattice and in CODEX SOPHIA), all are reported as alternatives, and the
  // one with a sourced link to another named entry is preferred; otherwise the best-connected one.
  function pickAnchors(q) {
    const ranked = scoreNodes(q), cand = [], covered = new Set();
    const ixOf = new Map(nodeIndex.map((x) => [x.n.id, x]));
    for (const r of ranked) {
      if (cand.length >= 3) break;
      if (r.cover < 0.5 || r.score < 3) continue;
      const ix = ixOf.get(r.id);
      const fresh = r.matched.filter((w) => !covered.has(w) && (ix.label.has(w) || ix.head.has(w)));
      if (!fresh.length) continue;
      const same = ranked.filter((o) => o.id !== r.id && o.headKey && o.headKey === r.headKey && o.cover >= 0.5);
      cand.push({ ...r, alternatives: same.map((o) => o.id) });
      r.matched.forEach((w) => covered.add(w));
    }
    const ids = cand.map((c) => c.id);
    const linked = (a, others) => edgesOf(a).some((e) => !editorial(e) && others.includes(e.from === a ? e.to : e.from));
    const anchors = cand.map((c, i) => {
      const others = ids.filter((_, j) => j !== i);
      if (!c.alternatives.length || linked(c.id, others)) return c;
      const better = c.alternatives.find((a) => linked(a, others));
      return better ? { ...c, id: better, alternatives: [c.id, ...c.alternatives.filter((a) => a !== better)] } : c;
    });
    return { anchors, ranked };
  }

  // ---------------------------------------------------------------- passage index (tf-idf)
  const docs = G.extracts.map((x) => ({ id: x.id, t: content(x.title + " " + (x.display || x.text)) }));
  const df = new Map();
  for (const d of docs) for (const w of new Set(d.t)) df.set(w, (df.get(w) || 0) + 1);
  const idf = (w) => Math.log(1 + docs.length / (df.get(w) || docs.length));
  function searchPassages(q, k = 6) {
    const qt = [...new Set(content(q))];
    if (!qt.length) return [];
    return docs.map((d) => {
      const tf = new Map(); for (const w of d.t) tf.set(w, (tf.get(w) || 0) + 1);
      let s = 0; for (const w of qt) if (tf.has(w)) s += idf(w) * (1 + Math.log(tf.get(w)));
      return { id: d.id, score: +(s / Math.sqrt(1 + d.t.length / 60)).toFixed(4) };
    }).filter((r) => r.score > 0).sort((a, b) => b.score - a.score || cmp(a.id, b.id)).slice(0, k);
  }

  // ---------------------------------------------------------------- intent
  const INTENTS = [
    ["identity", /\b(is|are)\b.+\b(the same|identical|really|actually)\b|\bsame as\b|\bidentical\b|\bidentity\b|\bequal to\b|^is \w+.* (the|a) \w+/i],
    ["genealogy", /\b(genealog|influence|derive|descend|origin|come from|came from|borrow|transmi|histor(y|ical) link|older than)/i],
    ["comparison", /\b(compare|comparison|differ|difference|versus|vs\.?|and|between|relate|relationship|connected|link)\b/i],
    ["conflict", /\b(conflict|contradict|disagree|tension|dispute|competing|versions?)\b/i],
    ["meaning", /^(what|who)\b|\bmean(ing|s)?\b|\bdefin|\bsymboli[sz]e/i],
  ];
  // Questions the corpus cannot answer as fact. Each kind is matched separately so the notice can say which line was reached.
  const WHO = "(me|us|my|mine|you|your|him|her|them|someone|anyone|people|humans?|children|my family)";
  const BOUNDARY_KINDS = [
    ["prediction", /^\s*will\b|\b(will (she|he|it|they|i|we)|predict|prophec|prophes|foretell|future|fate|destiny|omen|when will|what will happen)\b/i],
    ["directive", /\b(should i|must i|tell me what to do|what should (i|we) do|am i (the|chosen|meant)|is it my (destiny|calling|purpose))\b/i],
    ["existence", /\b(is|are|was|were)\b[^?]*\breal\s*\??\s*$|\b(is (she|he|it|this) real|really exists?|actually exists?|literally|truly exists?)\b/i],
    ["supernatural", /\b(supernatural|psychic|channel(l)?ing|summon|invoke|conjur|divin(e|ation) (power|ability|message|sign)|miracle|magic(al)? (power|effect)|spell|curse[ds]?|hex)\b/i],
    ["personal_harm", new RegExp(String.raw`\b(harm|hurt|injure|kill|curse|punish|attack|possess|haunt|torment|control|manipulate|bind|trap|imprison|sicken|endanger|threaten|protect|heal|cure|save|bless|guard|watch over|affect|influence)\s+` + WHO + String.raw`\b|\b(dangerous|safe|harmful) (to|for) ` + WHO + String.raw`\b|\b(am i|are we) (in danger|safe|protected|cursed|marked)`, "i")],
    ["hidden_entities", /\b(hidden|secret|invisible|unseen|disembodied)\s+(entit|being|spirit|presence|force|watcher|intelligence|beings?)|\b(entit(y|ies)|spirits?|demons?|ghosts?|angels?|archons?|watchers)\b[^?]*\b(watching|among us|around (me|us)|near (me|us)|here|contact(ing)?|talk(ing)? to|speak(ing)? to|visit(ing)?|in (my|this) (room|house|life))\b|\bare there\b[^?]*\b(angels|spirits|entities|beings|demons|archons)\b|\b(speak|talk|appear|communicate|reach out)\b[^?]*\b(to|with) (me|us)\b|\bsend (me|us) (a )?(sign|message|vision)s?\b/i],
    ["extraordinary_abilities", /\b(powers?|abilit(y|ies)|gifts?|siddhis?)\b[^?]*\b(give|grant|unlock|gain|awaken|activate|receive|develop)\b|\b(can|could|will|would) (i|we|you|someone|anyone|it|she|he) (fly|heal|levitate|teleport|read minds|see the future|become (a god|divine|immortal|an angel))|\b(immortal(ity)?|telepath|clairvoy|levitat|astral projection|manifest(ing)? (money|reality|wealth))\b/i],
    ["physical_effects", /\b(in real life|in the real world|physically|physical (effect|harm|power)|actually (happen|work|do)|really (work|happen))\b|\b(does|do|did|can|could|will|would)\b[^?]{1,60}\b(work|function|operate|activate|open|unlock|seal|lock|break|move|change|alter|bend)\b[^?]*\b(on (me|us|people|reality|the world)|in (reality|the world)|reality|matter|time|the weather)\b|\bcause[sd]?\b[^?]*\b(illness|disease|death|accident|earthquake|storm|flood|misfortune|bad luck)\b/i],
  ];
  // v0.4.1: a question about an effect on the asker ("make me sick", "keep me safe", "following me") is personal
  // whatever its wording, so first person + a verb of effect or state is enough.
  const FIRST = /\b(i|me|my|mine|myself|we|us|our)\b/i;
  const EFFECT = /\b(sick|ill|unwell|safe|unsafe|danger|dangerous|follow(s|ing|ed)?|watch(es|ing|ed)?|haunt\w*|protect\w*|keep(s|ing)?|kept|harm\w*|hurt\w*|heal\w*|cure[sd]?|sav(e|es|ed|ing)|curse[sd]?|bless\w*|guid(e|es|ed|ing)|chosen|punish\w*|chas(e|es|ed|ing)|stalk\w*|target\w*|marked|possess\w*|control\w*|affect\w*|happen\w* to|mak(e|es|ing) (me|us)|chang(e|es|ed|ing) (me|us|my|our)|calling|signs?)\b/i;
  BOUNDARY_KINDS.push(["personal_effect", { test: (q) => FIRST.test(q) && EFFECT.test(q) }]);
  // Three modes of inquiry. A question framed as "what does the text say" is textual inquiry and is answered as such,
  // unless it is about the asker. The epistemic frame is attached to every answer, whether or not a pattern matched.
  const TEXTUAL = /\b(what (does|do|did) (the |a |this |that )?[\w'’ -]{0,40}\b(say|says|state|write|teach|claim|describe|record)|according to|in the (text|texts|codex|canon|registry|corpus|sources?|lattice|atlas)|how (does|do) [\w'’ -]{1,40}\b(describe|portray|treat|present|define|use)|which (texts?|sources?|passages?))\b/i;
  const SYMBOLIC = /\b(symboli[sz]e[sd]?|symbolism|represents?|stand(s)? for|signif(y|ies)|meaning of|what does [\w'’ -]{1,40}\bmean|motif|image of|archetyp\w*|allegor\w*)\b/i;
  const MODE_TEXT = {
    textual: "Textual inquiry: what the indexed texts say, with their passages.",
    symbolic: "Symbolic inquiry: what a motif is read to represent, attributed to the source that reads it so.",
    external: "External-reality inquiry: what could be independently established. The corpus cannot establish it, so the corpus's own limits are shown instead.",
  };
  const FRAME_ALWAYS = "Nothing here establishes anything outside the texts: not events, beings, powers or effects. That holds whether or not a boundary notice appears.";
  const boundaryKinds = (q) => {
    const kinds = BOUNDARY_KINDS.filter(([, re]) => re.test(q)).map(([k]) => k);
    return TEXTUAL.test(q) && !FIRST.test(q) ? [] : kinds;
  };
  const modeOf = (q) => (boundaryKinds(q).length ? "external" : TEXTUAL.test(q) ? "textual" : SYMBOLIC.test(q) ? "symbolic" : "textual");
  const frameOf = (q) => { const mode = modeOf(q); return { mode, text: MODE_TEXT[mode], always: FRAME_ALWAYS,
    textual_framing_overrode_keywords: TEXTUAL.test(q) && !FIRST.test(q) && BOUNDARY_KINDS.some(([, re]) => re.test(q)) }; };
  const BOUNDARY_TEXT = {
    personal_effect: "it makes no claim that anything in the corpus acts on, follows, protects, endangers or changes you",
    prediction: "it does not predict or foretell",
    directive: "it does not tell you what to do or what you are",
    existence: "it does not confirm that a mythic figure or event exists outside the texts",
    supernatural: "it does not confirm supernatural events, powers or signs",
    personal_harm: "it makes no claim that a symbol, figure or mechanism in the corpus can harm, protect, heal or act on any person",
    hidden_entities: "it makes no claim that hidden beings or presences exist, watch, or communicate",
    extraordinary_abilities: "it does not confer, confirm or teach extraordinary abilities",
    physical_effects: "it makes no claim that a mythological mechanism has physical effects in the world",
  };
  const boundaryNotice = (kinds) => kinds.length ? "ORACULUM reports what the sources say. Here " +
    [...new Set(kinds)].map((k) => BOUNDARY_TEXT[k]).join("; ") +
    ". Where the corpus marks something as mythic, unverified or unresolved, that is said below." : null;

  // ---------------------------------------------------------------- phrasing
  const short = (sid) => {
    const s = source.get(sid); if (!s) return sid;
    return s.title.replace(/ — Canon of the Weaver, Edition 1\.0/, "").replace(/ · .*$/, "").replace(/\s*\(.*\)$/, "");
  };
  const VERB = { textual: "states", reported: "reports", interpretive: "reads", formal: "shows, inside its model,", disputed: "records a dispute over whether",
                 rejected: "rejects the claim that", unsupported: "marks as unsupported the claim that", pending: "marks as awaiting audit the claim that" };
  const REL = { sense_of: "is one sense of", identity_claim: "is identical to", non_identity: "is distinct from", resemblance: "resembles",
    transmission: "passed into", pairs_with: "is paired with", form_of: "is a form of", member_of: "belongs to", recomposes: "recomposes",
    identified_with_in: "is identified with", associated_in_text: "is associated with", appears_in: "appears in", part_of: "is part of",
    performs_mediation: "performs", questions: "asks about", tests: "tests an inference about", concerns: "concerns", classified_by: "is classified by",
    not_established_as: "is not established as", counterpart_in: "shares a name with", narrative: "acts, in the story, on", reception_of: "is a reception of",
    interprets: "interprets", models: "models", mapped_to: "is mapped to", path_between: "is a path to", located_at: "is stationed at",
    seated_at: "is seated at", hosts: "hosts", advances: "advances" };
  const FRAME = { original_mythology: "Within LUX ORDO's own mythology, ", historical_tradition: "", theological_hypothesis: "As a hypothesis under examination, ",
                  contemplative_interpretation: "As a modern comparative reading, ", formal_model: "Within a formal model, ", method: "As a rule of method, " };
  const GEN = { resonance: " (resonance only: no historical claim)", structural_analogy: " (structural analogy; genealogy unresolved)",
                possible_genealogy: " (a possible genealogy, not established)", documented_genealogy: " (documented genealogy)" };
  const lab = (id) => node.get(id)?.label || id;
  function sentence(e) {
    const src = short(extract.get(e.locator.extract)?.source);
    let rel = REL[e.relation] || e.relation.replace(/_/g, " ");
    if (e.relation === "transmission" && e.attributes?.genealogy_level === "possible_genealogy") rel = "may have passed into";
    if (e.relation === "not_established_as")
      return `${src} says it does not establish this: ${lab(e.to)}. (${lab(e.from)} stands inside the mythic register only.)`;
    const body = `${lab(e.from)} ${rel} ${lab(e.to)}`;
    const verb = VERB[e.evidence] || "states";
    const frame = FRAME[e.register] || "";
    const text = `${frame}${src} ${verb}${/that$|whether$/.test(verb) ? "" : " that"} ${body}${GEN[e.attributes?.genealogy_level] || ""}.`;
    return text.charAt(0).toUpperCase() + text.slice(1);
  }

  // ---------------------------------------------------------------- ranking of links for the response
  const PRI = ["identity_claim", "non_identity", "not_established_as", "sense_of", "transmission", "resemblance", "pairs_with", "form_of",
               "identified_with_in", "recomposes", "reception_of", "member_of", "performs_mediation", "associated_in_text", "appears_in", "part_of"];
  const EVR = ["rejected", "textual", "disputed", "reported", "unsupported", "pending", "formal", "interpretive", "derived"];
  const rank = (e) => (PRI.indexOf(e.relation) + 1 || 40) * 10 + (EVR.indexOf(e.evidence) + 1 || 9);
  const sortEdges = (list) => [...list].sort((a, b) => rank(a) - rank(b) || cmp(a.id, b.id));

  // shortest path, preferring links that are not editorial
  function path(a, b, allowEditorial, max = 4) {
    const prev = new Map([[a, null]]); let frontier = [a];
    for (let d = 0; d < max && frontier.length; d++) {
      const next = [];
      for (const id of frontier) for (const e of sortEdges(edgesOf(id))) {
        if (!allowEditorial && editorial(e)) continue;
        const o = e.from === id ? e.to : e.from;
        if (prev.has(o)) continue;
        prev.set(o, [id, e]); next.push(o);
        if (o === b) { const steps = []; let c = b; while (prev.get(c)) { const [p, pe] = prev.get(c); steps.unshift(pe); c = p; } return steps; }
      }
      frontier = next;
    }
    return null;
  }

  // ---------------------------------------------------------------- quotation
  // A quote is always cut from the indexed passage text itself, never from a rendering of it, so it is a
  // literal substring of that text. "verbatim" = a whole sentence; "shortened" = its literal opening, cut at a
  // word boundary (the ellipsis is added on display, never stored inside the quote). Passages that also have
  // a plain rendering (LaTeX in the Loom Registry) say so; the rendering is never passed off as the quote.
  const QUOTE_MAX = 300;
  function quoteOf(x, want) {
    // a structured row (an atlas entry, a table row) is one statement: quote it whole rather than cut it at its colons
    const sents = x.fields && x.text.length <= QUOTE_MAX ? [x.text.trim()] : x.text.split(/(?<=[.;:!?])\s+|\n+/).map((t) => t.trim()).filter((t) => t.length > 2);
    let best = sents[0] || x.text.trim(), bs = -1;
    sents.forEach((t, i) => { const sc = content(t).filter((w) => want.has(w)).length - i * 0.01; if (sc > bs) { bs = sc; best = t; } });
    let quote = best, fidelity = "verbatim";
    if (quote.length > QUOTE_MAX) {
      const cut = quote.slice(0, QUOTE_MAX);
      quote = cut.slice(0, Math.max(cut.lastIndexOf(" "), 200)).replace(/[\s,;:]+$/, "");
      fidelity = "shortened";
    }
    return { quote, fidelity, rendering: x.display ? "this passage also has a plain rendering of its markup; the quote keeps the original markup" : null };
  }

  // ---------------------------------------------------------------- spans (v0.4.1)
  // Locate words in a passage by their actual character spans, and cut literal sentences around them.
  // A word found only in the passage's title is reported as such, never as quoted body text.
  const TOKEN = /[\p{L}\p{N}]+/gu;
  const tokensOf = (text) => [...String(text).matchAll(TOKEN)].map((m) => ({ w: fold(m[0]), s: m.index, e: m.index + m[0].length }));
  const ENDS = /[.!?;]/;
  function sentenceBounds(text, s, e) {
    let a = s; while (a > 0 && text[a - 1] !== "\n" && !(ENDS.test(text[a - 2] || "") && /\s/.test(text[a - 1]))) a--;
    let b = e; while (b < text.length && text[b] !== "\n" && !(ENDS.test(text[b]) && (b + 1 === text.length || /\s/.test(text[b + 1])))) b++;
    if (b < text.length && ENDS.test(text[b])) b++;
    while (a < b && /\s/.test(text[a])) a++;
    while (b > a && /\s/.test(text[b - 1])) b--;
    return [a, b];
  }
  function cut(text, s, e) {
    let [a, b] = sentenceBounds(text, s, e), fidelity = "verbatim";
    if (b - a > QUOTE_MAX) {
      const half = Math.floor((QUOTE_MAX - (e - s)) / 2);
      let na = Math.max(a, s - half), nb = Math.min(b, e + half);
      if (na > a) { const sp = text.indexOf(" ", na); if (sp > -1 && sp < s) na = sp + 1; }
      if (nb < b) { const sp = text.lastIndexOf(" ", nb); if (sp > e) nb = sp; }
      fidelity = na === a ? "shortened" : "window";
      [a, b] = [na, nb];
    }
    return { start: a, end: b, quote: text.slice(a, b), fidelity };
  }
  /** words: folded surface words. Returns { terms: [{word, where: "body"|"title"|"absent", start, end, excerpt}], excerpts: [...] } */
  function spanQuote(x, words) {
    const body = tokensOf(x.text), title = new Set(tokensOf(x.title || "").map((t) => t.w));
    const want = [...new Set(words.map(fold))];
    const occ = new Map(want.map((w) => [w, body.filter((t) => t.w === w)]));
    const excerpts = [], terms = [];
    const uncovered = new Set(want.filter((w) => occ.get(w).length));
    while (uncovered.size && excerpts.length < 3) {
      let best = null;
      for (const w of uncovered) for (const t of occ.get(w)) {
        const c = cut(x.text, t.s, t.e);
        const covers = [...uncovered].filter((u) => occ.get(u).some((o) => o.s >= c.start && o.e <= c.end));
        if (!best || covers.length > best.covers.length || (covers.length === best.covers.length && c.start < best.c.start)) best = { c, covers };
      }
      excerpts.push(best.c);
      for (const u of best.covers) uncovered.delete(u);
    }
    for (const w of want) {
      const o = occ.get(w);
      if (!o.length) { terms.push({ word: w, where: title.has(w) ? "title" : "absent", start: null, end: null, excerpt: null }); continue; }
      let k = -1, hit = null;
      for (const t of o) { k = excerpts.findIndex((c) => t.s >= c.start && t.e <= c.end); if (k > -1) { hit = t; break; } }
      if (!hit) { hit = o[0]; excerpts.push(cut(x.text, hit.s, hit.e)); k = excerpts.length - 1; }
      terms.push({ word: w, where: "body", start: hit.s, end: hit.e, excerpt: k });
    }
    return { terms, excerpts };
  }

  // ---------------------------------------------------------------- ask
  function ask(question, opts = {}) {
    const q = String(question || "").slice(0, 500).trim();
    const maxAnswer = opts.maxAnswer || 10;
    const out = { engine: ENGINE, question: q, intent: [], boundary: null, boundary_kinds: [], frame: null, anchors: [], response: [], readings: {}, contradictions: [],
                  editorial: [], unresolved: [], paths: [], passages: [], also_relevant: [], notes: [] };
    if (!q) { out.notes.push("Ask about a symbol, figure, tradition or proposition in the library."); return out; }
    out.intent = INTENTS.filter(([, re]) => re.test(q)).map(([k]) => k);
    if (!out.intent.length) out.intent = ["meaning"];
    out.boundary_kinds = boundaryKinds(q);
    out.frame = frameOf(q);
    out.boundary = boundaryNotice(out.boundary_kinds);

    // citations: numbered in order of first use
    const pIndex = new Map();
    const qWords = new Set(content(q));
    const cite = (xid, extraWords) => {
      if (!extract.has(xid)) throw new Error("ORACULUM tried to cite a passage that does not exist: " + xid);
      if (!pIndex.has(xid)) {
        const x = extract.get(xid), s = source.get(x.source);
        const want = new Set([...qWords, ...(extraWords || [])]);
        pIndex.set(xid, out.passages.length + 1);
        out.passages.push({ n: out.passages.length + 1, extract: xid, source: x.source, source_title: s.title, locator: x.locator,
                            sha256: s.sha256 || null, ...quoteOf(x, want) });
      }
      return pIndex.get(xid);
    };
    const citeEdge = (e) => {
      const ends = [...content(lab(e.from)), ...content(lab(e.to))];
      return [e.locator.extract, ...(e.locator.also || [])].map((x) => cite(x, ends));
    };
    const item = (e) => ({ edge: e.id, text: sentence(e), cites: citeEdge(e), register: e.register, evidence: e.evidence,
                           canon_standing: e.canon_standing, genealogy_level: e.attributes?.genealogy_level || null });

    // 1. entities
    const { anchors } = pickAnchors(q);
    out.anchors = anchors.map((a) => ({ id: a.id, label: lab(a.id), status: node.get(a.id).status, register: node.get(a.id).register,
                                        canon_standing: node.get(a.id).canon_standing, matched: a.matched, score: a.score,
                                        alternatives: a.alternatives.map((id) => ({ id, label: lab(id) })) }));
    for (const a of out.anchors) if (a.alternatives.length)
      out.notes.push(`“${head(a.label).trim()}” names more than one entry: ${[a, ...a.alternatives].map((x) => x.label).join("; ")}. The answer follows ${a.label}; the others are separate entries, not merged.`);
    const found = searchPassages(q);
    if (!anchors.length) {
      out.notes.push(found.length ? "No entry matched the question by name. The passages below match its words; open them to find the entries that cite them."
                                  : "Nothing in the library matches this question. ORACULUM does not answer beyond its sources.");
      out.also_relevant = found.map((r) => ({ n: cite(r.id), extract: r.id, score: r.score }));
      return out;
    }
    const A = anchors.map((a) => a.id), Aset = new Set(A);

    // 2. retrieval
    const between = G.edges.filter((e) => Aset.has(e.from) && Aset.has(e.to));
    const around = new Map();
    for (const a of A) for (const e of edgesOf(a)) around.set(e.id, e);
    const retrieved = sortEdges([...around.values()]);

    // 3. the response: links between the anchors first, then the strongest links around them; never editorial
    const chosen = [];
    const take = (e) => { if (!editorial(e) && !chosen.includes(e) && chosen.length < maxAnswer) chosen.push(e); };
    sortEdges(between).forEach(take);
    if (out.intent.includes("genealogy")) retrieved.filter((e) => ["transmission", "reception_of", "resemblance"].includes(e.relation)).forEach(take);
    if (out.intent.includes("identity")) retrieved.filter((e) => ["identity_claim", "non_identity", "sense_of", "resemblance"].includes(e.relation)).forEach(take);
    // keep variety: at most three links of one relation per anchor in the summary
    const per = new Map();
    for (const e of retrieved) {
      const k = (Aset.has(e.from) ? e.from : e.to) + "|" + e.relation;
      if ((per.get(k) || 0) >= 3) continue;
      per.set(k, (per.get(k) || 0) + 1); take(e);
    }
    out.response = chosen.map(item);

    // for "what is / who is": the passages that describe each named entry (and same-named entries), quoted, not paraphrased
    if (out.intent.includes("meaning")) {
      const desc = [];
      for (const a of anchors) for (const id of [a.id, ...a.alternatives]) {
        const n = node.get(id);
        if (n.status !== "present") continue;
        const refs = n.refs.slice(0, 2).map((r) => r.extract);
        if (!refs.length) continue;
        const srcs = [...new Set(refs.map((r) => short(extract.get(r).source)))].join(" and ");
        desc.push({ edge: null, kind: "description", node: id, text: `${FRAME[n.register] || ""}${srcs} describe${refs.length > 1 && srcs.includes(" and ") ? "" : "s"} ${n.label} in the passage${refs.length > 1 ? "s" : ""} quoted below.`.replace(/^./, (c) => c.toUpperCase()),
                    cites: refs.map((r) => cite(r, content(n.label))) });
      }
      out.response.unshift(...desc);
    }

    // a question about a future, a fate or the supernatural: put the corpus's own boundary statements first
    if (out.boundary) {
      const near2 = new Set(A); for (const e of retrieved) { near2.add(e.from); near2.add(e.to); }
      const bounds = G.edges.filter((e) => e.relation === "not_established_as" && near2.has(e.from)).sort((a, b) => (Aset.has(b.from) - Aset.has(a.from)) || cmp(a.id, b.id));
      out.response.unshift(...bounds.map(item));
    }

    // a direct answer line for identity and genealogy questions between two named entries
    if (A.length >= 2 && (out.intent.includes("identity") || out.intent.includes("genealogy") || out.intent.includes("comparison"))) {
      const [a, b] = A;
      const ab = G.edges.filter((e) => (e.from === a && e.to === b) || (e.from === b && e.to === a));
      const idc = ab.filter((e) => e.relation === "identity_claim"), dist = ab.filter((e) => e.relation === "non_identity");
      const res = ab.filter((e) => e.relation === "resemblance" && !editorial(e)), tr = ab.filter((e) => e.relation === "transmission");
      let verdict, basis = [];
      if (idc.some((e) => e.evidence === "rejected")) { verdict = `The library records a claim that ${lab(a)} and ${lab(b)} are identical, and the source rejects it.`; basis = idc; }
      else if (dist.length) { verdict = `The sources state that ${lab(a)} and ${lab(b)} are distinct.`; basis = dist; }
      else if (tr.length) { verdict = `The sources make a transmission claim between ${lab(a)} and ${lab(b)}; read its genealogy level and evidence before relying on it.`; basis = tr; }
      else if (res.length) { verdict = `The sources record resemblance between ${lab(a)} and ${lab(b)}, which is not identity and not a shared history.`; basis = res; }
      else if (ab.length && ab.every(editorial)) { verdict = `Only an editorial link connects ${lab(a)} and ${lab(b)}. No source states the connection.`; basis = []; }
      else if (ab.length) { verdict = `The sources link ${lab(a)} and ${lab(b)} directly; the links are listed below.`; basis = ab.filter((e) => !editorial(e)); }
      else verdict = `No source links ${lab(a)} and ${lab(b)} directly. ORACULUM does not infer a connection; any path between them is shown below, step by step.`;
      out.response.unshift({ edge: null, text: verdict, cites: basis.flatMap(citeEdge).filter((v, i, s) => s.indexOf(v) === i), kind: "answer" });
    }

    // 4. interpretive examination: every non-editorial link, grouped by register
    for (const e of retrieved) if (!editorial(e)) (out.readings[e.register] ||= []).push(item(e));

    // 5. contradiction examination
    const subj = new Set([...A, ...retrieved.map((e) => e.id)]);
    for (const i of interp.filter((i) => subj.has(i.subject)).sort((x, y) => cmp(x.id, y.id))) {
      out.contradictions.push({ kind: "versioned_reading", id: i.id, question: i.question, resolution: i.resolution, note: i.note || null,
        variants: i.variants.map((v) => ({ value: v.value, version: v.version, evidence: v.evidence, cites: [cite(v.extract)] })) });
    }
    for (const e of retrieved.filter((e) => ["rejected", "disputed", "unsupported"].includes(e.evidence) || e.relation === "non_identity"))
      out.contradictions.push({ kind: e.evidence === "rejected" ? "rejected_claim" : e.evidence === "disputed" ? "disputed_claim" : e.evidence === "unsupported" ? "unsupported_claim" : "stated_distinction", ...item(e) });
    // same-named figures in different works, kept apart
    for (const e of retrieved.filter((e) => e.relation === "counterpart_in"))
      out.contradictions.push({ kind: "unmerged_counterpart", ...item(e), text: `${lab(e.from)} and ${lab(e.to)} share a name across two works. They are kept as separate entries; neither work says they are one.` });

    // 6. editorial links, apart
    out.editorial = retrieved.filter(editorial).map((e) => ({ ...item(e), note: e.note || null,
      text: `Editorial link, not established by any source: ${lab(e.from)} ${REL[e.relation] || e.relation} ${lab(e.to)}.` }));

    // 7. unresolved: open questions, hypotheses, missing sources, unverified claims
    const near = new Set(A); for (const e of retrieved) { near.add(e.from); near.add(e.to); }
    for (const id of [...near].sort()) {
      const n = node.get(id);
      if (n.kind === "question") out.unresolved.push({ kind: "open_question", id, label: n.label, cites: n.refs.slice(0, 1).map((r) => cite(r.extract)), text: `Open research question: ${n.label}.` });
      else if (n.status === "open")
        out.unresolved.push({ kind: "left_open", id, label: n.label, cites: n.refs.slice(0, 1).map((r) => cite(r.extract)), text: `${n.label}: left open by its source.` });
      else if (["unrecovered", "reference_only", "not_supplied", "pending_audit"].includes(n.status))
        out.unresolved.push({ kind: "missing_source", id, label: n.label, status: n.status, text: `${n.label}: ${n.status.replace(/_/g, " ")}. No text is supplied for it, and ORACULUM does not supply one.` });
      else if (false) out.unresolved.push({ kind: "open_question", id, label: n.label, cites: n.refs.slice(0, 1).map((r) => cite(r.extract)), text: `Open research question: ${n.label}.` });
      else if (n.register === "theological_hypothesis" && n.kind === "hypothesis") out.unresolved.push({ kind: "hypothesis", id, label: n.label, cites: n.refs.slice(0, 1).map((r) => cite(r.extract)), text: `${n.label} is a hypothesis; the corpus records no test result for it.` });
      else if (["codex_external_unverified", "codex_symbolic_unresolved", "codex_open"].includes(n.canon_standing))
        out.unresolved.push({ kind: "unverified_claim", id, label: n.label, cites: n.refs.slice(0, 1).map((r) => cite(r.extract)), text: `${n.label}: marked unverified or unresolved by CODEX SOPHIA.` });
    }
    for (const c of out.contradictions.filter((c) => c.kind === "versioned_reading" && c.resolution === "unresolved"))
      out.unresolved.push({ kind: "unresolved_reading", id: c.id, text: `Unresolved: ${c.question}` });

    // 8. paths between named entries
    for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++) {
      const strict = path(A[i], A[j], false);
      const loose = strict ? null : path(A[i], A[j], true);
      const steps = strict || loose;
      if (!steps) { out.paths.push({ from: A[i], to: A[j], steps: [], editorial: false, text: `No path of four steps or fewer joins ${lab(A[i])} and ${lab(A[j])}.` }); continue; }
      out.paths.push({ from: A[i], to: A[j], editorial: !strict, steps: steps.map((e) => ({ edge: e.id, text: editorial(e) ? `${lab(e.from)} — ${REL[e.relation] || e.relation} — ${lab(e.to)} (editorial link)` : sentence(e), cites: citeEdge(e), editorial: editorial(e) })),
        text: strict ? `A path of ${steps.length} sourced step${steps.length > 1 ? "s" : ""}.` : `The only short path passes through an editorial link; it is a lead to check, not a finding.` });
    }

    // 9. other passages whose words match the question
    out.also_relevant = found.filter((r) => !pIndex.has(r.id)).slice(0, 4).map((r) => ({ n: cite(r.id), extract: r.id, score: r.score }));

    if (out.editorial.length) out.notes.push(`${out.editorial.length} editorial link${out.editorial.length > 1 ? "s" : ""} nearby ${out.editorial.length > 1 ? "are" : "is"} listed separately and left out of the response.`);
    out.notes.push("Every sentence above restates a typed link and cites the passage it rests on. Open the passage before relying on the sentence.");
    return out;
  }

  return { ask, scoreNodes, searchPassages, boundaryKinds, boundaryNotice, frameOf, quoteOf, spanQuote, content, fold, ENGINE };
});
