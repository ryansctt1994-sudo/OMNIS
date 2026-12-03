// Load, import, validate and bundle the LUX ORDO knowledge graph.
// Shared by tools/build.mjs and the test suite so both enforce the same rules.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const read = (p) => JSON.parse(readFileSync(join(ROOT, p), "utf8"));

// Words that belong to the excluded computational-governance layer. Nothing in the
// published bundle may contain them (allowlisted figurative uses are listed below).
export const GOVERNANCE = /\b(software|runtime|enforcement|subsystem|quorum|multi-agent|AI[- ]governance|fail-closed|Lucifer Latch|hardware|prompt injection|engineering_reference|engineering reference|TRIZ|github|witness roster|identity_binding|Sharon|DKS|DCL-\d+)\b/i;
export const GOVERNANCE_ALLOW = /creative reframing treats Archons|do not attribute these engineering formulations|not offices, not credentials/i;

export const SEED_PATH = "corpus/handoff/import/symbolica-seed.json";

/** Map the SYMBOLICA seed into graph records without changing its values. */
export function importSeed(seed = read(SEED_PATH)) {
  const loc = (l) => {
    const m = /^orders\[(\d+)\]/.exec(l);
    return m ? `sym:orders[${m[1]}]` : "sym:readme:1";
  };
  const REG = { mythopoetic: "original_mythology" };
  const STAND = { unratified_symbolic_companion: "unratified" };
  const nodes = seed.nodes.map((n) => ({
    id: n.id, label: n.label, kind: n.kind, register: REG[n.register], canon_standing: STAND[n.canon_status],
    status: "present", gloss: null, refs: [{ extract: loc(n.source.locator) }],
    attributes: { ...(n.attributes || {}), seed_register: n.register, seed_canon_status: n.canon_status },
    imported_from: SEED_PATH,
  }));
  const edges = seed.edges.map((e) => ({
    id: e.id, from: e.source_id, relation: e.relation, to: e.target_id, register: "original_mythology",
    evidence: "textual", canon_standing: "unratified", locator: { extract: loc(e.source.locator) },
    note: "Internal mythopoetic classification; historical genealogy not asserted.",
    attributes: { relationship_class: e.relationship_class, historical_genealogy: e.historical_genealogy },
    imported_from: SEED_PATH,
  }));
  return { nodes, edges, schema_version: seed.schema_version };
}

export function load() {
  const vocab = read("data/schema/vocab.json");
  const { sources } = read("data/sources.json");
  const extracts = [];
  for (const f of readdirSync(join(ROOT, "data/extracts")).sort()) {
    if (f.startsWith("_") || !f.endsWith(".json")) continue;
    extracts.push(...read(`data/extracts/${f}`));
  }
  const exclusions = read("data/extracts/_exclusions.json");
  const domains = [];
  for (const f of readdirSync(join(ROOT, "data/graph")).sort()) {
    if (f === "interpretations.json" || !f.endsWith(".json")) continue;
    domains.push(read(`data/graph/${f}`));
  }
  const { interpretations } = read("data/graph/interpretations.json");
  const axis = read("data/schema/hermetic-axis.json");
  const sanctuary = existsSync(join(ROOT, "data/schema/sanctuary.json")) ? read("data/schema/sanctuary.json") : null;
  const seed = importSeed();
  const nodes = [...domains.flatMap((d) => d.nodes.map((n) => ({ ...n, domain: d.domain }))),
                 ...seed.nodes.map((n) => ({ ...n, domain: "symbolica-seed" }))];
  const edges = [...domains.flatMap((d) => d.edges.map((e) => ({ ...e, domain: d.domain }))),
                 ...seed.edges.map((e) => ({ ...e, domain: "symbolica-seed" }))];
  for (const e of edges) if (e.attributes && e.attributes.interpretation === null) delete e.attributes.interpretation;
  // attach interpretation ids to the nodes and edges they concern
  for (const i of interpretations) {
    const t = nodes.find((n) => n.id === i.subject) || edges.find((e) => e.id === i.subject);
    if (t) (t.interpretations ||= []).push(i.id);
  }
  return { vocab, sources, extracts, exclusions, nodes, edges, interpretations, axis, sanctuary,
           domains: domains.map((d) => ({ id: d.domain, title: d.title })).concat([{ id: "symbolica-seed", title: "SYMBOLICA seed (imported)" }]) };
}

/** Returns { errors: string[], warnings: string[] }. An empty errors list means the graph is publishable. */
export function validate(g, { checkFiles = true } = {}) {
  const errors = [], warnings = [];
  const err = (m) => errors.push(m);
  const V = g.vocab;
  const ex = new Map(g.extracts.map((x) => [x.id, x]));
  const src = new Map(g.sources.map((s) => [s.id, s]));
  const ids = new Map();

  // identifiers
  for (const x of g.extracts) { if (ids.has("x:" + x.id)) err(`duplicate extract id ${x.id}`); ids.set("x:" + x.id, 1); }
  const nodeIds = new Set();
  for (const n of g.nodes) { if (nodeIds.has(n.id)) err(`duplicate node id ${n.id}`); nodeIds.add(n.id); }
  const edgeIds = new Set();
  for (const e of g.edges) { if (edgeIds.has(e.id)) err(`duplicate edge id ${e.id}`); edgeIds.add(e.id); }

  // sources
  for (const s of g.sources) {
    if (!V.node_status[s.status] && !["transcribed"].includes(s.status)) err(`source ${s.id}: unknown status ${s.status}`);
    if (["present", "transcribed"].includes(s.status)) {
      if (!s.path || !s.sha256) { err(`source ${s.id}: present source needs path and sha256`); continue; }
      if (checkFiles) {
        const p = join(ROOT, s.path);
        if (!existsSync(p)) err(`source ${s.id}: file missing ${s.path}`);
        else if (createHash("sha256").update(readFileSync(p)).digest("hex") !== s.sha256) err(`source ${s.id}: sha256 mismatch`);
      }
    } else if (s.sha256) err(`source ${s.id}: ${s.status} source must not claim a hash`);
  }
  for (const x of g.extracts) {
    const s = src.get(x.source);
    if (!s) err(`extract ${x.id}: unknown source ${x.source}`);
    else if (!["present", "transcribed"].includes(s.status)) err(`extract ${x.id}: text from a ${s.status} source`);
    if (!x.locator) err(`extract ${x.id}: no locator`);
    if (!x.text || !x.text.trim()) err(`extract ${x.id}: empty text`);
  }

  // CODEX SOPHIA standings copy the Codex's own label for the cited passage; nothing is raised.
  const CODEX_LABEL = { "CORE CANON": "codex_core", "CORE CANON — MYTHIC EVENT": "codex_core_mythic", "CORE CANON — MYTHIC": "codex_core_mythic",
    "INTERPRETIVE CANON": "codex_interpretive", SYNTHESIS: "codex_synthesis", "SYMBOLIC / UNRESOLVED": "codex_symbolic_unresolved",
    "EXTERNAL CLAIM — UNVERIFIED": "codex_external_unverified", unlabelled: "codex_unlabelled" };
  const checkCodex = (where, standing, cites) => {
    if (!standing?.startsWith("codex_")) return;
    const labels = cites.map((c) => ex.get(c)).filter((x) => x && x.source === "SRC-CODEX-SOPHIA")
      .map((x) => CODEX_LABEL[x.fields?.matrix_status || x.fields?.canon_label]);
    if (!labels.length) err(`${where}: ${standing} needs a CODEX SOPHIA locator`);
    else if (!labels.includes(standing)) err(`${where}: ${standing} is not the label the Codex gives its cited passages (${labels.join(", ")})`);
  };

  // nodes
  for (const n of g.nodes) {
    if (!V.register[n.register]) err(`node ${n.id}: bad register ${n.register}`);
    if (!V.canon_standing[n.canon_standing]) err(`node ${n.id}: bad canon_standing ${n.canon_standing}`);
    if (!V.node_status[n.status] && !["planned", "open"].includes(n.status)) err(`node ${n.id}: bad status ${n.status}`);
    if (!n.label) err(`node ${n.id}: no label`);
    if (n.status === "unsourced_v0_1") { if (n.refs.length) err(`node ${n.id}: quarantined node must not cite refs`); continue; }
    if (!n.refs || !n.refs.length) err(`node ${n.id}: no source reference`);
    for (const r of n.refs || []) if (!ex.has(r.extract)) err(`node ${n.id}: unknown extract ${r.extract}`);
  }

  // edges: the four independent fields plus a resolvable locator, always
  const byId = new Map(g.nodes.map((n) => [n.id, n]));
  for (const e of g.edges) {
    if (!byId.has(e.from)) err(`edge ${e.id}: missing endpoint ${e.from}`);
    if (!byId.has(e.to)) err(`edge ${e.id}: missing endpoint ${e.to}`);
    if (e.from === e.to) err(`edge ${e.id}: self loop`);
    if (!V.relation[e.relation]) err(`edge ${e.id}: bad relation ${e.relation}`);
    if (!V.register[e.register]) err(`edge ${e.id}: bad register ${e.register}`);
    if (!V.evidence[e.evidence]) err(`edge ${e.id}: bad evidence ${e.evidence}`);
    if (!V.canon_standing[e.canon_standing]) err(`edge ${e.id}: bad canon_standing ${e.canon_standing}`);
    if (!e.locator || !e.locator.extract) err(`edge ${e.id}: no source locator`);
    else if (!ex.has(e.locator.extract)) err(`edge ${e.id}: unknown extract ${e.locator.extract}`);
    for (const a of e.locator?.also || []) if (!ex.has(a)) err(`edge ${e.id}: unknown supporting extract ${a}`);
    for (const end of [byId.get(e.from), byId.get(e.to)])
      if (end && end.status === "unsourced_v0_1") err(`edge ${e.id}: touches quarantined node ${end.id}`);
    // consistency between the independent fields
    if (e.evidence === "derived" && !(e.locator?.also || []).length && !["editorial_candidate"].includes(e.canon_standing))
      warnings.push(`edge ${e.id}: derived without supporting locator`);
    if (e.canon_standing === "editorial_candidate" && !["derived", "interpretive"].includes(e.evidence))
      err(`edge ${e.id}: an editorial edge must be marked derived or interpretive, not ${e.evidence}`);
    if (e.relation === "identity_claim" && !["rejected", "unsupported", "disputed", "reported"].includes(e.evidence))
      err(`edge ${e.id}: identity claims must carry their adjudication (rejected/unsupported/disputed/reported)`);
    if (e.evidence === "rejected" && !e.canon_standing.startsWith("glc_rejected")) err(`edge ${e.id}: rejected evidence needs glc_rejected standing`);
    if (e.evidence === "formal" && e.register !== "formal_model") err(`edge ${e.id}: formal evidence outside the formal register`);
    checkCodex(`edge ${e.id}`, e.canon_standing, [e.locator?.extract, ...(e.locator?.also || [])]);
    if (e.relation === "counterpart_in" && (e.canon_standing !== "editorial_candidate" || e.evidence !== "derived"))
      err(`edge ${e.id}: a counterpart across works is always an editorial, derived link`);
    if (e.relation === "not_established_as" && !["codex_external_unverified", "codex_symbolic_unresolved"].includes(byId.get(e.to)?.canon_standing))
      err(`edge ${e.id}: the target of not_established_as must stay an unverified or unresolved claim`);
    // genealogy: the level must be one the cited passage names, and must fit the relation
    const lvl = e.attributes?.genealogy_level;
    const cites = [e.locator?.extract, ...(e.locator?.also || [])];
    if (lvl !== undefined) {
      if (!V.genealogy?.[lvl]) err(`edge ${e.id}: unknown genealogy_level ${lvl}`);
      else if (!cites.some((c) => ex.get(c)?.text.toUpperCase().includes(lvl.replace(/_/g, " ").toUpperCase())))
        err(`edge ${e.id}: genealogy_level ${lvl} is not named in the cited passage`);
      if (e.relation === "resemblance" && !["resonance", "structural_analogy"].includes(lvl)) err(`edge ${e.id}: a resemblance cannot carry ${lvl}`);
      if (e.relation === "transmission" && !["possible_genealogy", "documented_genealogy"].includes(lvl)) err(`edge ${e.id}: a transmission needs a genealogy level`);
    }
    const fromLoom = cites.some((c) => c?.startsWith("lr:"));
    if (fromLoom && e.relation === "transmission" && lvl === undefined && !(e.evidence === "disputed" && e.attributes?.interpretation))
      err(`edge ${e.id}: a Loom transmission needs a genealogy level, or disputed evidence with versioned readings`);
    if (fromLoom && e.relation === "resemblance" && lvl === undefined) err(`edge ${e.id}: a Loom resemblance needs its genealogy level`);
    if (fromLoom && e.relation === "identity_claim") err(`edge ${e.id}: the Loom may not claim identity (constitutional boundary)`);
    const iid = e.attributes?.interpretation;
    if (iid && !g.interpretations.some((i) => i.id === iid && [e.id, e.from, e.to].includes(i.subject)))
      err(`edge ${e.id}: interpretation ${iid} missing or about something else`);
    for (const h of e.history || []) if (!h.version) err(`edge ${e.id}: history entry without version`);
  }
  for (const n of g.nodes) {
    checkCodex(`node ${n.id}`, n.canon_standing, (n.refs || []).map((r) => r.extract));
    for (const h of n.history || []) if (!h.version) err(`node ${n.id}: history entry without version`);
  }
  for (const s of g.sources) {
    const h = s.history || [];
    if (h.length && h[h.length - 1].status !== s.status) err(`source ${s.id}: latest history entry does not match current status`);
  }

  // interpretations: versioned, never silently reconciled
  for (const i of g.interpretations) {
    if (!i.variants || i.variants.length < 2) err(`interpretation ${i.id}: needs at least two variants`);
    const vals = new Set((i.variants || []).map((v) => v.value));
    if (vals.size !== (i.variants || []).length) err(`interpretation ${i.id}: duplicate variant values`);
    for (const v of i.variants || []) {
      if (!ex.has(v.extract)) err(`interpretation ${i.id}: unknown extract ${v.extract}`);
      if (!v.version) err(`interpretation ${i.id}: variant without version`);
    }
    if (!byId.has(i.subject) && !edgeIds.has(i.subject)) err(`interpretation ${i.id}: unknown subject ${i.subject}`);
    if (/^(resolved|reconciled)$/i.test(i.resolution)) err(`interpretation ${i.id}: silently resolved`);
  }

  // excluded material must not leak into what gets published
  const scan = (where, text) => {
    if (!text) return;
    for (const line of String(text).split(/\n/)) {
      if (GOVERNANCE.test(line) && !GOVERNANCE_ALLOW.test(line)) err(`${where}: governance material "${line.match(GOVERNANCE)[0]}" in "${line.slice(0, 80)}"`);
    }
  };
  for (const x of g.extracts) scan(`extract ${x.id}`, x.text + " " + JSON.stringify(x.fields || {}));
  for (const n of g.nodes) scan(`node ${n.id}`, [n.label, n.gloss, JSON.stringify(n.attributes || {})].join(" "));
  for (const e of g.edges) scan(`edge ${e.id}`, (e.note || "") + JSON.stringify(e.attributes || {}));

  // private data never belongs in the shared graph
  const priv = /journal|dream_entry|private_note/i;
  for (const n of g.nodes) if (priv.test(JSON.stringify(Object.keys(n.attributes || {})))) err(`node ${n.id}: private field in graph`);
  // ---- HERMETIC AXIS configuration (v0.5): it may only point at what exists, and it may not promote anything
  if (g.axis) {
    const N = new Map(g.nodes.map((n) => [n.id, n])), X = new Set(g.extracts.map((x) => x.id));
    const xmap = new Map(g.extracts.map((x) => [x.id, x]));
    const ax = g.axis;
    for (const x of [ax.rule.extract, ...(ax.rule.also || [])]) if (!X.has(x)) err(`axis: rule passage ${x} missing`);
    for (const [id, c] of Object.entries(ax.constructions)) {
      for (const n of c.nodes || []) if (!N.has(n)) err(`axis: construction ${id} names missing node ${n}`);
      for (const x of c.extracts || []) if (!X.has(x)) err(`axis: construction ${id} names missing passage ${x}`);
    }
    const hr = ax.harmonia;
    if (!N.has(hr.ratios.node) || !X.has(hr.ratios.extract)) err("axis: HARMONIA ratio record missing");
    for (const mo of hr.motifs) {
      if (!N.has(mo.node)) err(`axis: motif node ${mo.node} missing`);
      const x = xmap.get(mo.extract);
      if (!x) err(`axis: motif passage ${mo.extract} missing`);
      else if (!x.text.includes(mo.text) || mo.text !== `${mo.hz} Hz`) err(`axis: motif “${mo.text}” is not literally in ${mo.extract}`);
    }
    const S = new Set(g.sources.map((x) => x.id));
    for (const sid of (ax.project_native || {}).sources || []) if (!S.has(sid)) err(`axis: project-native source ${sid} missing`);
    const seen = new Set();
    for (const t of ax.traditions) {
      if (t.lens && !X.has(t.lens)) err(`axis: tradition ${t.id} lens ${t.lens} missing`);
      for (const m of t.members) {
        if (!N.has(m)) { err(`axis: tradition ${t.id} names missing node ${m}`); continue; }
        if (N.get(m).register !== "historical_tradition") err(`axis: tradition ${t.id} member ${m} is not a historical-tradition entry`);
        if (seen.has(m)) err(`axis: ${m} is filed under two traditions`);
        seen.add(m);
      }
    }
  }
  // ---- SANCTUARY configuration (v0.6): pointers and labelled editorial prompts only; never personal data
  if (g.sanctuary) {
    const N = new Set(g.nodes.map((n) => n.id)), X = new Map(g.extracts.map((x) => [x.id, x]));
    const sa = g.sanctuary;
    const KINDS = ["chronicle", "dream", "work", "peniel"];
    for (const c of sa.chambers) {
      for (const n of c.nodes) if (!N.has(n)) err(`sanctuary: chamber ${c.id} names missing node ${n}`);
      for (const x of c.extracts) if (!X.has(x)) err(`sanctuary: chamber ${c.id} names missing passage ${x}`);
      if (c.kind !== null && !KINDS.includes(c.kind)) err(`sanctuary: chamber ${c.id} has unknown kind ${c.kind}`);
    }
    for (const st of sa.great_work) {
      const x = X.get(st.extract);
      if (!x) err(`sanctuary: stage ${st.id} passage ${st.extract} missing`);
      // the proposal's own label must be literally in its passage; the brief's label is shown as a separate version
      else if (!x.text.includes(st.proposal_label) || !x.text.toLowerCase().includes(st.id)) err(`sanctuary: stage ${st.id} label “${st.proposal_label}” is not literally in ${st.extract}`);
    }
    if (sa.great_work.map((s) => s.id).join() !== "nigredo,albedo,citrinitas,rubedo") err("sanctuary: Great Work themes must be the four named in the proposal");
    if (sa.peniel.map((s) => s.id).join() !== "boundaries,responsibility,repair,reconciliation") err("sanctuary: PENIEL themes changed");
    if (!/not a source/i.test(sa.prompts_label)) err("sanctuary: prompts must be labelled as not a source");
  }
  return { errors, warnings };
}

/** Breadth-first neighbourhood, used by tests and the export tool. */
export function neighbourhood(g, start, depth = 1) {
  const adj = new Map();
  for (const e of g.edges) {
    (adj.get(e.from) || adj.set(e.from, []).get(e.from)).push([e, e.to]);
    (adj.get(e.to) || adj.set(e.to, []).get(e.to)).push([e, e.from]);
  }
  const seen = new Map([[start, 0]]), edges = new Set(); let frontier = [start];
  for (let d = 1; d <= depth; d++) {
    const next = [];
    for (const id of frontier) for (const [e, o] of adj.get(id) || []) {
      edges.add(e);
      if (!seen.has(o)) { seen.set(o, d); next.push(o); }
    }
    frontier = next;
  }
  return { nodes: [...seen.keys()], edges: [...edges] };
}

export function stats(g) {
  const count = (arr, k) => arr.reduce((m, x) => ((m[x[k]] = (m[x[k]] || 0) + 1), m), {});
  return {
    nodes: g.nodes.length, edges: g.edges.length, extracts: g.extracts.length, sources: g.sources.length,
    interpretations: g.interpretations.length, exclusions: g.exclusions.length,
    by_register: count(g.edges, "register"), by_evidence: count(g.edges, "evidence"),
    by_standing: count(g.edges, "canon_standing"), by_relation: count(g.edges, "relation"),
    sources_by_status: count(g.sources, "status"),
  };
}

/** The publishable bundle: everything the app needs, nothing from the excluded layer. */
export function bundle(g) {
  const used = new Set();
  for (const n of g.nodes) for (const r of n.refs) used.add(r.extract);
  for (const e of g.edges) { used.add(e.locator.extract); for (const a of e.locator.also || []) used.add(a); }
  for (const i of g.interpretations) for (const v of i.variants) used.add(v.extract);
  return {
    format: "lux-ordo-graph/0.2",
    vocab: g.vocab, domains: g.domains,
    sources: g.sources.map(({ path, ...s }) => ({ ...s, file: path || null })),
    extracts: g.extracts.map((x) => ({ ...x, cited: used.has(x.id) })),
    nodes: g.nodes, edges: g.edges, interpretations: g.interpretations,
    axis: g.axis,
    ...(g.sanctuary ? { sanctuary: g.sanctuary } : {}),
    exclusions_summary: Object.entries(g.exclusions.reduce((m, x) => ((m[x.source] = (m[x.source] || 0) + 1), m), {})).map(([source, count]) => ({ source, count })),
    stats: stats(g),
  };
}
