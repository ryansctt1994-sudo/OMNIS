/* LUX ORDO OS — core: data access, small DOM helpers, labels and routing.
   Classic script (no modules) so the built app also runs from file:// with no server. */
(function () {
  "use strict";
  const G = window.LUX_GRAPH;
  const LUX = (window.LUX = { G });

  // ---------- indexes
  LUX.node = new Map(G.nodes.map((n) => [n.id, n]));
  LUX.extract = new Map(G.extracts.map((x) => [x.id, x]));
  LUX.source = new Map(G.sources.map((s) => [s.id, s]));
  LUX.interp = new Map(G.interpretations.map((i) => [i.id, i]));
  LUX.out = new Map(); LUX.inc = new Map();
  for (const e of G.edges) {
    (LUX.out.get(e.from) || LUX.out.set(e.from, []).get(e.from)).push(e);
    (LUX.inc.get(e.to) || LUX.inc.set(e.to, []).get(e.to)).push(e);
  }
  LUX.edgesOf = (id) => [...(LUX.out.get(id) || []), ...(LUX.inc.get(id) || [])];

  // ---------- hash-safe node slugs (#n-concept-sophia)
  LUX.slug = new Map(); LUX.bySlug = new Map();
  for (const n of G.nodes) {
    const s = "n-" + n.id.replace(/[^A-Za-z0-9]+/g, "-").replace(/-+$/, "");
    LUX.slug.set(n.id, s); LUX.bySlug.set(s, n.id);
  }

  // ---------- DOM helpers
  LUX.esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  LUX.$ = (sel, root = document) => root.querySelector(sel);
  LUX.$$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  // ---------- saving a file the person asked for. Offered when the page is opened from a file, or served at the top level;
  // inside a host's frame a download may be refused, so callers always offer copy and paste as well.
  LUX.canSave = location.protocol === "file:" || (/^https?:$/.test(location.protocol) && window.top === window);
  LUX.saveFile = (name, text, type = "application/json") => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name; a.rel = "noopener";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  LUX.css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  // ---------- labels
  const V = G.vocab;
  LUX.LABEL = {
    register: { original_mythology: "Original mythology", historical_tradition: "Historical tradition", theological_hypothesis: "Theological hypothesis",
                contemplative_interpretation: "Contemplative interpretation", formal_model: "Formal model", method: "Method" },
    evidence: { textual: "Textual", reported: "Reported", derived: "Derived · editorial", interpretive: "Interpretive", formal: "Formal",
                disputed: "Disputed", rejected: "Rejected", unsupported: "Unsupported", pending: "Pending audit" },
    canon_standing: { glc_canonical: "Canon · canonical", glc_supported: "Canon · supported", glc_rejected: "Canon · rejected", glc_unsupported: "Canon · unsupported",
                      glc_pending: "Canon · pending", canon_text: "Canon text", unratified: "Unratified", apocryphal: "Apocryphal", editorial_candidate: "Editorial candidate",
                      codex_core: "Codex · core canon", codex_core_mythic: "Codex · core · mythic event", codex_interpretive: "Codex · interpretive canon",
                      codex_synthesis: "Codex · synthesis", codex_symbolic_analogy: "Codex · symbolic analogy", codex_symbolic_unresolved: "Codex · symbolic / unresolved",
                      codex_open: "Codex · open", codex_external_unverified: "Codex · external claim, unverified", codex_unlabelled: "Codex · unlabelled" },
    genealogy: { resonance: "Resonance", structural_analogy: "Structural analogy", possible_genealogy: "Possible genealogy", documented_genealogy: "Documented genealogy" },
    status: { present: "In corpus", reference_only: "Reference only", not_supplied: "Not supplied", unrecovered: "Unrecovered", pending_audit: "Pending audit",
              unsourced_v0_1: "v0.1 · no source", planned: "Planned", open: "Open", transcribed: "Transcribed" },
  };
  // relation phrasing from each end
  LUX.REL = {
    part_of: ["part of", "has part"], member_of: ["member of", "has member"], sense_of: ["a sense of", "has sense"], appears_in: ["appears in", "features"],
    seated_at: ["seated at", "seats"], located_at: ["stationed at", "station of"], narrative: ["in the story, acts on", "in the story, acted on by"],
    pairs_with: ["paired with", "paired with"], identified_with_in: ["identified with (in tradition)", "identified with (in tradition)"],
    associated_in_text: ["associated in text with", "associated in text with"], transmission: ["transmitted to", "received from"],
    reception_of: ["a reception of", "received by"], resemblance: ["resembles", "resembles"], non_identity: ["distinct from", "distinct from"],
    identity_claim: ["claimed identical to", "claimed identical to"], recomposes: ["recomposes", "recomposed by"], interprets: ["interprets", "interpreted by"],
    mapped_to: ["mapped to", "mapped from"], path_between: ["path to", "path from"], performs_mediation: ["performs", "performed by"],
    models: ["models", "modelled by"], tests: ["tests", "tested by"], advances: ["advances", "advanced by"], questions: ["asks about", "asked about by"],
    classified_by: ["classified by", "classifies"], hosts: ["hosts", "hosted by"], concerns: ["concerns", "concerned by"],
    form_of: ["a form of", "has form"], counterpart_in: ["same name as (other work)", "same name as (other work)"],
    not_established_as: ["not established as", "not established for"],
  };
  LUX.relLabel = (e, fromSide) => (LUX.REL[e.relation] || [e.relation, e.relation])[fromSide ? 0 : 1];

  LUX.chip = (kind, value, extra = "") => {
    if (!value) return "";
    const cls = { register: "reg-", evidence: "ev-", canon_standing: "st-", status: "status-", genealogy: "gen-" }[kind] + value;
    const label = (LUX.LABEL[kind] && LUX.LABEL[kind][value]) || value;
    const title = (V[kind] && V[kind][value]) || (kind === "status" && V.node_status[value]) || "";
    return `<span class="chip ${cls} ${extra}" title="${LUX.esc(title)}">${LUX.esc(label)}</span>`;
  };
  LUX.edgeChips = (e) => `<span class="chips">${LUX.chip("register", e.register)}${LUX.chip("evidence", e.evidence)}${LUX.chip("canon_standing", e.canon_standing)}${e.attributes && e.attributes.genealogy_level ? LUX.chip("genealogy", e.attributes.genealogy_level) : ""}</span>`;
  LUX.regColor = (r) => LUX.css({ original_mythology: "--r-myth", historical_tradition: "--r-hist", theological_hypothesis: "--r-theo",
    contemplative_interpretation: "--r-cont", formal_model: "--r-form", method: "--r-meth" }[r] || "--vellum-dim");
  LUX.dashFor = (e) => (e.evidence === "derived" || e.canon_standing === "editorial_candidate" ? "5 4" :
                        e.evidence === "interpretive" ? "1 4" : e.evidence === "rejected" ? "8 3 1 3" : null);

  // ---------- views and routing (plain hash names only)
  const VIEWS = ["directory", "cathedral", "library", "oraculum", "choir", "sources", "geometria", "harmonia", "correspondentia", "sanctuary", "atlantis"];
  const AXIS = ["geometria", "harmonia", "correspondentia"];          // the three studios of Sphere VI, one nav entry
  LUX.views = {};
  LUX.go = (hash) => { if (location.hash !== "#" + hash) location.hash = hash; else LUX.route(); };
  LUX.openNode = (id) => LUX.go(LUX.slug.get(id));
  LUX.$(".skip-main").onclick = () => LUX.$(".view:not([hidden])").focus();
  LUX.route = () => {
    const h = (location.hash || "").slice(1);
    // v0.6: the Sanctuary's chambers are #sanctuary/<chamber>. The hash names a chamber only, never anything written there.
    const [base, sub] = /^(sanctuary|atlantis)\//.test(h) ? h.split("/", 2) : [h, null];
    let view = VIEWS.includes(base) ? base : "cathedral", nodeId = null;
    if (LUX.bySlug.has(h)) { view = "library"; nodeId = LUX.bySlug.get(h); }
    for (const v of VIEWS) LUX.$("#v-" + v).hidden = v !== view;
    LUX.$("#drawer-wrap").innerHTML = "";   // a passage drawer belongs to the page it was opened from
    LUX.$$("nav.views a").forEach((a) => a.dataset.view === view || (a.dataset.view === "axis" && AXIS.includes(view)) ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
    for (const v of VIEWS) if (v !== view && LUX.views[v] && LUX.views[v].hide) LUX.views[v].hide();
    const mod = LUX.views[view];
    if (mod && mod.show) mod.show(nodeId, sub);
    const section = LUX.$("#v-" + view);
    section.tabIndex = -1;
    if (document.activeElement === document.body || document.activeElement?.closest("[hidden]")) section.focus({ preventScroll: true });
    if (nodeId) {
      // on narrow screens the folio sits below the shelf, so bring it into view
      if (matchMedia("(max-width:900px)").matches) LUX.$("#folio2").scrollIntoView({ block: "start" });
      else window.scrollTo({ top: 0 });
    }
  };
})();
