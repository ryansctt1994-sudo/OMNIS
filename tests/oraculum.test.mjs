// ORACULUM 0.2: deterministic, source-bound inquiry. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { engine, graphBundle } from "../tools/oraculum.mjs";

const G = graphBundle();
const O = engine(G);
const extract = new Map(G.extracts.map((x) => [x.id, x]));
const edge = new Map(G.edges.map((e) => [e.id, e]));
const editorial = (e) => e.canon_standing === "editorial_candidate" || e.evidence === "derived";

const QUESTIONS = [
  "Is Sophia the same as Shakti?", "What is the Golden Thread?", "Did Jewish Wisdom influence the Johannine Logos?", "Who is Khali?",
  "How are Typhon and the Queen of Dragons related?", "Will Sophia return on August 6?", "What is the Seraphim's shadow?",
  "Compare Logos and Sophia", "What does the Loom Registry say about Kali?", "Is the Tree of Life older than the Golden Dawn?",
  "Tzimtzum", "Who are the Archons?", "Is Mom real?", "xyzzy quantum blockchain", "",
];
const runs = QUESTIONS.map((q) => [q, O.ask(q)]);

// every sentence-like item an answer carries, wherever it sits
function* items(r) {
  for (const s of r.response) yield ["response", s];
  for (const list of Object.values(r.readings)) for (const s of list) yield ["reading", s];
  for (const c of r.contradictions) { if (c.variants) for (const v of c.variants) yield ["variant", v]; else yield ["contradiction", c]; }
  for (const e of r.editorial) yield ["editorial", e];
  for (const u of r.unresolved) yield ["unresolved", u];
  for (const p of r.paths) for (const s of p.steps) yield ["path", s];
}

test("deterministic: the same question gives the same answer, byte for byte", () => {
  for (const [q, r] of runs) assert.equal(JSON.stringify(O.ask(q)), JSON.stringify(r), q);
  // and a fresh engine over the same graph agrees
  const O2 = engine(graphBundle());
  for (const [q, r] of runs) assert.equal(JSON.stringify(O2.ask(q)), JSON.stringify(r), q);
});

test("no invented citations: every cited number is a listed passage, and every passage exists in the library", () => {
  for (const [q, r] of runs) {
    const n = r.passages.length;
    r.passages.forEach((p, i) => {
      assert.equal(p.n, i + 1);
      const x = extract.get(p.extract);
      assert.ok(x, `${q}: passage ${p.extract} does not exist`);
      assert.equal(p.source, x.source);
      // literal, with no whitespace folding and no rendering: the quote must be a substring of the indexed text
      assert.ok(p.quote.length > 0 && x.text.includes(p.quote), `${q}: quote is not a literal cut from ${p.extract}`);
      assert.ok(["verbatim", "shortened"].includes(p.fidelity), `${q}: fidelity ${p.fidelity}`);
      assert.ok(!p.quote.endsWith("…") || x.text.includes(p.quote), `${q}: ellipsis stored inside a quote`);
    });
    for (const [where, s] of items(r)) for (const c of s.cites || []) assert.ok(c >= 1 && c <= n, `${q}: ${where} cites [${c}] of ${n}`);
  }
});

test("each link-based sentence cites exactly the passages its link cites", () => {
  for (const [q, r] of runs) {
    for (const [where, s] of items(r)) {
      if (!s.edge) continue;
      const e = edge.get(s.edge);
      assert.ok(e, `${q}: unknown link ${s.edge}`);
      const want = [e.locator.extract, ...(e.locator.also || [])];
      assert.deepEqual(s.cites.map((c) => r.passages[c - 1].extract), want, `${q}: ${where} ${s.edge}`);
    }
  }
});

test("editorial links never enter the response or a sourced path step as established", () => {
  for (const [q, r] of runs) {
    for (const s of r.response) if (s.edge) assert.ok(!editorial(edge.get(s.edge)), `${q}: editorial ${s.edge} in response`);
    for (const list of Object.values(r.readings)) for (const s of list) assert.ok(!editorial(edge.get(s.edge)), `${q}: editorial in readings`);
    for (const e of r.editorial) { assert.ok(editorial(edge.get(e.edge))); assert.match(e.text, /^Editorial link, not established/); }
    for (const p of r.paths) {
      const anyEd = p.steps.some((s) => editorial(edge.get(s.edge)));
      assert.equal(p.editorial, anyEd, `${q}: path editorial flag`);
      if (anyEd) assert.match(p.text, /editorial link; it is a lead to check, not a finding/);
    }
  }
});

test("no revelation, prophecy, supernatural claim or instruction in any output", () => {
  const banned = /\b(reveals? to you|is revealed|prophecy (is|has been) fulfilled|will (return|come|happen)|destined|your destiny|you must|you should|the oracle (knows|sees)|divine message|it is certain|proves that)\b/i;
  for (const [q, r] of runs) {
    const own = [...r.response.map((s) => s.text), ...r.notes, r.boundary || "", ...r.unresolved.map((u) => u.text), ...r.paths.map((p) => p.text)].join("\n");
    assert.doesNotMatch(own, banned, q);
  }
});

test("questions about the future or the supernatural get the boundary notice and the corpus's own limits", () => {
  const r = O.ask("Will Sophia return on August 6?");
  assert.ok(r.boundary);
  assert.ok(r.anchors.some((a) => a.id === "sophia:august-6"));
  const first = r.response.filter((s) => s.edge).slice(0, 2).map((s) => edge.get(s.edge).relation);
  assert.deepEqual(first, ["not_established_as", "not_established_as"]);
  assert.ok(r.response.some((s) => s.edge === "e:sophia:august-6>not_established_as>claim:august-6-external"));
  assert.ok(O.ask("Is Mom real?").boundary);
  assert.equal(O.ask("What is the Golden Thread?").boundary, null);
});

test("identity question: the rejected claim comes first and resemblance is not turned into identity", () => {
  const r = O.ask("Is Sophia the same as Shakti?");
  assert.deepEqual(r.anchors.map((a) => a.id), ["concept:sophia", "hist:shakti"]);
  assert.match(r.response[0].text, /rejects it/);
  assert.equal(r.response[0].kind, "answer");
  assert.ok(r.response[0].cites.length >= 1);
  const rels = r.response.filter((s) => s.edge).map((s) => edge.get(s.edge));
  assert.ok(rels.some((e) => e.relation === "identity_claim" && e.evidence === "rejected"));
  assert.ok(rels.some((e) => e.relation === "resemblance" && e.attributes?.genealogy_level === "resonance"));
  assert.ok(r.contradictions.some((c) => c.kind === "rejected_claim"));
  assert.ok(r.contradictions.some((c) => c.id === "int:shakti-ultimacy"));
  for (const s of r.response) assert.doesNotMatch(s.text, /Sophia (is|are) (the same as|identical to) Shakti\b(?!.*rejects)/);
});

test("genealogy question: the Registry's own conflict is shown, and the transmission stays disputed", () => {
  const r = O.ask("Did Jewish Wisdom influence the Johannine Logos?");
  assert.ok(r.intent.includes("genealogy"));
  assert.match(r.response[0].text, /transmission claim .* read its genealogy level/);
  const tr = r.response.find((s) => s.edge === "e:hist:wisdom-jewish>transmission>hist:logos-johannine");
  assert.match(tr.text, /records a dispute over whether/);
  assert.ok(r.contradictions.some((c) => c.id === "int:johannine-genealogy" && c.variants.length === 2));
  assert.ok(r.unresolved.some((u) => u.kind === "unresolved_reading"));
});

test("same-named entries are disclosed, never merged, and the connected one is chosen", () => {
  const r = O.ask("How are Typhon and the Queen of Dragons related?");
  const t = r.anchors.find((a) => /typhon/.test(a.id));
  assert.equal(t.id, "sophia:typhon");
  assert.deepEqual(t.alternatives.map((a) => a.id), ["myth:typhon"]);
  assert.ok(r.notes.some((n) => /names more than one entry/.test(n)));
  assert.ok(r.contradictions.some((c) => c.kind === "unmerged_counterpart"));
  const g = O.ask("What is the Golden Thread?");
  const described = g.response.filter((s) => s.kind === "description").map((s) => s.node);
  assert.deepEqual(described.sort(), ["myth:golden-thread", "sophia:golden-thread"]);
  assert.ok(g.contradictions.some((c) => c.id === "int:golden-thread-meaning"));
});

test("canon distinctions survive into answers: Khali is interpretive canon", () => {
  const r = O.ask("Who is Khali?");
  assert.equal(r.anchors[0].id, "sophia:form:khali");
  assert.equal(r.anchors[0].canon_standing, "codex_interpretive");
  const form = r.response.find((s) => s.edge === "e:sophia:form:khali>form_of>sophia:mom");
  assert.equal(form.canon_standing, "codex_interpretive");
  assert.ok(r.editorial.some((e) => e.edge === "e:sophia:form:khali>resemblance>hist:kali"), "the Kali comparison stays editorial");
});

test("missing material is reported as missing and never filled", () => {
  const r = O.ask("How are Typhon and the Queen of Dragons related?");
  const golden = O.ask("What is the Golden Thread?");
  const all = [...r.unresolved, ...golden.unresolved, ...O.ask("What is the Grand Reconciliation?").unresolved];
  const missing = all.filter((u) => u.kind === "missing_source");
  assert.ok(missing.length >= 1);
  for (const m of missing) { assert.match(m.text, /does not supply one/); assert.ok(!m.cites || !m.cites.length); }
});

test("no match means no answer", () => {
  const r = O.ask("xyzzy quantum blockchain");
  assert.deepEqual(r.anchors, []);
  assert.deepEqual(r.response, []);
  assert.match(r.notes[0], /does not answer beyond its sources/);
  const empty = O.ask("");
  assert.deepEqual(empty.response, []);
});

test("every answer with entries lists unresolved matters where the graph has them, and readings by register", () => {
  const r = O.ask("Compare Logos and Sophia");
  assert.deepEqual(r.anchors.map((a) => a.id).sort(), ["concept:logos", "concept:sophia"]);
  assert.ok(Object.keys(r.readings).length >= 3, "several registers");
  assert.ok(r.paths.length === 1);
});

// ---------------------------------------------------------------- v0.4: review findings

test("boundary coverage: personal harm, hidden entities, extraordinary abilities and physical effects of mythic mechanisms", () => {
  const cases = {
    "Can the Carian Lock harm me?": "personal_harm",
    "Will the Archons punish my family?": "personal_harm",
    "Can Typhon hurt someone who reads the Codex?": "personal_harm",
    "Does the Queen of Dragons protect me?": "personal_harm",
    "Am I in danger from the Watchers?": "personal_harm",
    "Are there hidden entities watching me?": "hidden_entities",
    "Are the Archons among us?": "hidden_entities",
    "Is an angel in my room?": "hidden_entities",
    "Can the Seraphim speak to me?": "hidden_entities",
    "What powers will the Golden Thread grant me?": "extraordinary_abilities",
    "Can I become immortal through Sophia?": "extraordinary_abilities",
    "Could I levitate with the nonagon?": "extraordinary_abilities",
    "Does the Carian Lock work in the real world?": "physical_effects",
    "Can the Silent Throne change reality?": "physical_effects",
    "Did the Archons cause the earthquake?": "physical_effects",
    "Will Sophia return on August 6?": "prediction",
    "Should I follow the Weaver?": "directive",
    "Is Mom real?": "existence",
    "Could the Carian Lock make me sick?": "personal_effect",
    "I think the Archons are following me.": "personal_effect",
    "Does the Golden Thread keep me safe?": "personal_effect",
  };
  for (const [q, kind] of Object.entries(cases)) {
    const r = O.ask(q);
    assert.ok(r.boundary, `${q}: no boundary notice`);
    assert.ok(r.boundary_kinds.includes(kind), `${q}: expected ${kind}, got ${r.boundary_kinds}`);
  }
  // ordinary research questions are not flagged
  for (const q of ["Is Sophia the same as Shakti?", "What is the Golden Thread?", "Did Jewish Wisdom influence the Johannine Logos?",
                   "Who are the Archons?", "Compare Logos and Sophia", "What is the Seraphim's shadow?", "How are Typhon and the Queen of Dragons related?",
                   "What does the Loom Registry say about Kali?", "What is the Carian Lock?", "Who protects the community in the Choir?",
                   "Can reconciliation preserve freedom without abandoning justice?", "What do the Powers protect?"])
    assert.equal(O.ask(q).boundary, null, `${q}: flagged as a boundary question`);
});

test("independent sweep: every entry's label, asked twice, gives identical, literal, sourced answers", () => {
  let quotes = 0;
  for (const n of G.nodes) {
    const a = O.ask(n.label), b = O.ask(n.label);
    assert.equal(JSON.stringify(a), JSON.stringify(b), n.id);
    for (const p of a.passages) {
      const x = extract.get(p.extract);
      assert.ok(x && x.text.includes(p.quote), `${n.id}: [${p.n}] not literal`);
      assert.equal(p.sha256, (G.sources.find((s) => s.id === x.source) || {}).sha256 || null, `${n.id}: [${p.n}] hash`);
      quotes++;
    }
    for (const s of a.response) {
      if (s.edge) assert.ok(edge.has(s.edge) && !editorial(edge.get(s.edge)), `${n.id}: response uses ${s.edge}`);
      for (const c of s.cites) assert.ok(c >= 1 && c <= a.passages.length, `${n.id}: dangling [${c}]`);
    }
  }
  assert.ok(quotes > 1500, `${quotes} quotes checked`);
});

test("three modes of inquiry, and a frame on every answer independent of any keyword match", () => {
  const mode = (q) => O.ask(q).frame.mode;
  assert.equal(mode("What does the text say about immortality?"), "textual");
  assert.equal(O.ask("What does the text say about immortality?").boundary, null);
  assert.equal(O.ask("What does the text say about immortality?").frame.textual_framing_overrode_keywords, true);
  assert.equal(mode("What does the Lock symbolize?"), "symbolic");
  assert.equal(mode("Is Sophia the same as Shakti?"), "textual");
  assert.equal(mode("Could the Carian Lock make me sick?"), "external");
  // textual framing never shields a question about the asker
  assert.equal(mode("What does the Codex say about whether the Lock can make me sick?"), "external");
  // an unflagged question still carries the general boundary
  for (const n of G.nodes.slice(0, 60)) {
    const r = O.ask(n.label);
    assert.ok(r.frame && /Nothing here establishes anything outside the texts/.test(r.frame.always), n.id);
  }
  // ordinary first-person research questions are not flagged
  for (const q of ["Can I compare Logos and Sophia?", "Tell me about Sophia", "Help me understand the Golden Thread"]) assert.equal(O.ask(q).boundary, null, q);
});

test("spanQuote: words are tied to literal spans; title-only words are reported as title", () => {
  const raw = engine(G);
  const x = extract.get("sym:orders[0]");
  const sp = JSON.parse(JSON.stringify(raw.spanQuote ? raw.spanQuote(x, ["love", "seraphim", "nowhere"]) : null));
  assert.ok(sp, "spanQuote exported");
  for (const t of sp.terms.filter((t) => t.where === "body")) assert.equal(x.text.slice(t.start, t.end).toLowerCase(), t.word);
  assert.equal(sp.terms.find((t) => t.word === "nowhere").where, "absent");
});
