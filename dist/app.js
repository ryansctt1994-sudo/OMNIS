/* ---- 00-core.js ---- */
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

/* ---- 10-cathedral.js ---- */
/* The Living Cathedral: the v0.1 mandala, now reading spheres, threads and orders from the graph. */
(function () {
  "use strict";
  const { G, $, esc, node, extract } = LUX;
  const NS = "http://www.w3.org/2000/svg", C = 500;
  const svg = $("#mandala");
  const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); (parent || svg).appendChild(e); return e; };
  const pt = (r, deg) => { const a = (deg - 90) * Math.PI / 180; return [C + r * Math.cos(a), C + r * Math.sin(a)]; };

  const SPHERES = ["I", "II", "III", "IV", "V", "VI", "VII"].map((n) => node.get(`lux:sphere:${n}`));
  const SHORT = { I: "Origin", II: "Flesh", III: "Ancestors", IV: "Forge", V: "Shadow", VI: "Axis", VII: "Void" };
  const THREADS = G.nodes.filter((n) => n.kind === "thread");
  const ORDERS = ["seraphim", "cherubim", "thrones", "dominions", "virtues", "powers", "principalities", "archangels", "angels"].map((o) => node.get("symbolica:" + o));
  let active = { sphere: 0, thread: null };

  const activate = (g, fn) => {
    g.addEventListener("click", fn);
    g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fn(); } });
  };

  function build() {
    const gilt = LUX.css("--gilt"), dim = LUX.css("--gilt-dim"), stone = LUX.css("--lapis-3"), vel = LUX.css("--vellum-dim");
    for (let i = 0; i < 144; i++) { const [x, y] = pt(478, i * 2.5); el("circle", { cx: x, cy: y, r: i % 12 === 0 ? 3.2 : 1.4, fill: i % 12 === 0 ? gilt : dim, class: "p144" }); }
    el("circle", { cx: C, cy: C, r: 462, fill: "none", stroke: stone, "stroke-width": 1 });
    const tg = el("g", {});
    THREADS.forEach((t, i) => {
      const deg = i * 30 + 15;
      const g = el("g", { class: "thread", tabindex: 0, role: "button", "aria-label": t.label, "data-id": t.id }, tg);
      const [x1, y1] = pt(462, i * 30), [x2, y2] = pt(400, i * 30); el("line", { x1, y1, x2, y2, stroke: stone, "stroke-width": 1 }, g);
      const id = "arc" + i, r = 425, flip = deg > 90 && deg < 270;
      const [sx, sy] = pt(r, flip ? deg + 14 : deg - 14), [ex, ey] = pt(r, flip ? deg - 14 : deg + 14);
      el("path", { id, d: `M${sx},${sy} A${r},${r} 0 0 ${flip ? 0 : 1} ${ex},${ey}`, fill: "none" }, g);
      el("path", { d: `M${pt(462, deg - 14).join(",")} A462,462 0 0 1 ${pt(462, deg + 14).join(",")} L${pt(400, deg + 14).join(",")} A400,400 0 0 0 ${pt(400, deg - 14).join(",")}Z`, fill: "transparent" }, g);
      const tx = el("text", { "text-anchor": "middle", dy: flip ? "10" : "4" }, g);
      el("textPath", { href: "#" + id, startOffset: "50%" }, tx).textContent = t.label.split(" ")[0].toUpperCase();
      activate(g, () => showThread(t.id));
    });
    el("circle", { cx: C, cy: C, r: 400, fill: "none", stroke: stone, "stroke-width": 1 });
    const nine = [...Array(9)].map((_, i) => pt(380, i * 40));
    el("polygon", { points: nine.map((p) => p.join(",")).join(" "), fill: "none", stroke: stone, "stroke-width": 1 });
    nine.forEach(([x, y], i) => {
      const g = el("g", { class: "order", tabindex: 0, role: "button", "aria-label": ORDERS[i].label });
      el("title", {}, g).textContent = ORDERS[i].label;
      el("circle", { cx: x, cy: y, r: 9, fill: "transparent" }, g);
      el("circle", { cx: x, cy: y, r: 4, fill: dim }, g);
      activate(g, () => LUX.openNode(ORDERS[i].id));
    });
    const R7 = 290, seven = [...Array(7)].map((_, i) => pt(R7, i * 360 / 7));
    el("path", { d: seven.map((p, i) => (i ? "L" : "M") + seven[(i * 3) % 7].join(",")).join("") + "Z", fill: "none", stroke: dim, "stroke-width": 1, "stroke-opacity": 0.55 });
    const five = [...Array(5)].map((_, i) => pt(120, i * 72));
    el("polygon", { points: five.map((p) => p.join(",")).join(" "), fill: "none", stroke: dim, "stroke-width": 1 });
    five.forEach(([x, y]) => el("circle", { cx: x, cy: y, r: 5, fill: "none", stroke: gilt, "stroke-width": 1.5 }));
    const mg = el("g", { class: "monad", tabindex: 0, role: "button", "aria-label": "Monad" });
    el("circle", { cx: C, cy: C, r: 46, fill: "transparent", stroke: gilt, "stroke-width": 1 }, mg);
    el("circle", { cx: C, cy: C, r: 7, fill: gilt }, mg);
    const mt = el("text", { x: C, y: C + 74, "text-anchor": "middle", "font-size": 15, fill: vel, "letter-spacing": "4" }, mg); mt.textContent = "MONAD";
    activate(mg, () => LUX.openNode("concept:monad"));
    SPHERES.forEach((s, i) => {
      const [x, y] = seven[i], n = s.attributes.numeral;
      const g = el("g", { class: "sphere", tabindex: 0, role: "button", "aria-label": `Sphere ${s.label}`, "data-i": i });
      el("circle", { class: "body", cx: x, cy: y, r: 52 }, g);
      el("text", { class: "num", x, y: y + 10, "text-anchor": "middle" }, g).textContent = n;
      el("text", { class: "lbl", x, y: y > C - 40 ? y + 80 : y - 66, "text-anchor": "middle" }, g).textContent = SHORT[n];
      activate(g, () => showSphere(i));
    });
  }

  function mark() {
    LUX.$$("#mandala .sphere").forEach((g) => g.classList.toggle("active", +g.dataset.i === active.sphere && !active.thread));
    LUX.$$("#mandala .thread").forEach((g) => g.classList.toggle("active", g.dataset.id === active.thread));
  }

  const lectern = $("#lectern");
  const edgeLine = (e) => {
    const other = node.get(e.to);
    return `<li class="erow ${e.canon_standing === "editorial_candidate" ? "editorial" : ""}">
      <span class="who"><button class="node" data-node="${esc(other.id)}">${esc(other.label)}</button> ${LUX.edgeChips(e)}</span>
      ${e.note ? `<span class="note">${esc(e.note)}</span>` : ""}</li>`;
  };
  function showSphere(i) {
    active = { sphere: i, thread: null };
    const s = SPHERES[i], text = extract.get(s.refs[0].extract);
    const hosts = (LUX.out.get(s.id) || []).filter((e) => e.relation === "hosts");
    const name = s.label.split(" — ")[1];
    lectern.innerHTML = `<p class="eyebrow">Sphere ${s.attributes.numeral} of VII</p><h2>${esc(name)}</h2>
      <p>${esc(text.text)}</p>
      <p class="note">From the LUX ORDO OS proposal, <button class="loc" data-extract="${esc(text.id)}">${esc(text.locator)}</button>.</p>
      <div class="sect"><h3>In the Golden Thread</h3>
      ${hosts.length ? `<ul class="edges" style="list-style:none;margin:0;padding:0;gap:0">${hosts.map(edgeLine).join("")}</ul>`
        : `<p class="empty">No source in the corpus yet names what this sphere holds.</p>`}</div>
      <div class="sect"><button class="btn quiet" data-node="${esc(s.id)}">Open sphere in the library</button>${s.attributes.numeral === "VI" ? ` <a class="btn" href="#geometria" id="enter-axis">Enter the Hermetic Axis</a>` : ""}${s.attributes.numeral === "II" ? ` <a class="btn" href="#sanctuary" id="enter-sanctuary">Enter the Sanctuary</a>` : ""}${s.attributes.numeral === "III" ? ` <a class="btn" href="#atlantis" id="enter-atlantis">Enter Atlantis Prime</a>` : ""}</div>`;
    wire(); mark();
  }
  function showThread(id) {
    active = { sphere: null, thread: id };
    const t = node.get(id), x = extract.get(t.refs[0].extract);
    const adaptations = {
      "lux:thread:oneiric-switchboard": ["oneiric", "dream entries and personal associations"],
      "lux:thread:akashic-indexer": ["library", "private bookmarks and notes"],
      "lux:thread:chrono-psychometry": ["chronicle", "private chronological entries"],
    };
    const adaptation = adaptations[id];
    lectern.innerHTML = `<p class="eyebrow">Thread ${THREADS.indexOf(t) + 1} of XII · Native application</p><h2>${esc(t.label)}</h2>
      <p class="sub">${esc(x.text)}</p><button class="loc" data-extract="${esc(x.id)}">Inspect proposal passage</button>
      <p>${esc(t.gloss)}</p>
      <div class="sect"><h3>Status</h3><p class="note">${adaptation ? `Partial adaptation · <a href="#sanctuary/${adaptation[0]}">${adaptation[1]}</a> in Sanctuary. The full proposal remains planned.` : "Planned · proposal only."}</p></div>`;
    wire(); mark();
  }
  function wire() { LUX.$$("[data-extract]", lectern).forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract))); LUX.$$("[data-node]", lectern).forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node))); }

  build(); showSphere(0);
  LUX.views.cathedral = { show() {} };
})();

/* ---- 20-library.js ---- */
/* The Sacred Library: search, filter and traverse the Golden Thread graph. */
(function () {
  "use strict";
  const { G, $, $$, esc, node, extract, LABEL } = LUX;
  const domainTitle = new Map(G.domains.map((d) => [d.id, d.title]));
  const START = ["concept:sophia", "sophia:mom", "myth:golden-thread", "loom:L1", "concept:logos", "concept:monad", "choir:council", "myth:table", "hist:tree-of-life", "concept:weaver"];
  const st = {
    q: "", domain: "all", relation: "all", standing: "all", hideEditorial: false,
    registers: new Set(Object.keys(G.vocab.register)), evidence: new Set(Object.keys(G.vocab.evidence)),
    current: "concept:sophia",
  };
  LUX.libState = st;

  // ---------- shelf controls
  const shelf = $("#shelf");
  const opt = (v, l, sel) => `<option value="${esc(v)}"${v === sel ? " selected" : ""}>${esc(l)}</option>`;
  shelf.innerHTML = `
    <div><label class="lbl" for="q">Search</label><input id="q" type="search" placeholder="Sophia, Golden Thread, Tzimtzum…" autocomplete="off"></div>
    <details class="fbox" id="fbox" open><summary>Filters</summary><div class="fbody">
    <div><span class="lbl">Interpretive register</span><div class="toggles" id="f-reg">${Object.keys(G.vocab.register).map((r) =>
      `<button class="reg-${r}" data-v="${r}" aria-pressed="true" title="${esc(G.vocab.register[r])}">${esc(LABEL.register[r])}</button>`).join("")}</div></div>
    <div><span class="lbl">Evidence</span><div class="toggles" id="f-ev">${Object.keys(G.vocab.evidence).map((r) =>
      `<button class="ev-${r}" data-v="${r}" aria-pressed="true" title="${esc(G.vocab.evidence[r])}">${esc(LABEL.evidence[r])}</button>`).join("")}</div></div>
    <div><label class="lbl" for="f-rel">Relationship</label><select id="f-rel">${opt("all", "All relationships", "all")}${Object.keys(G.vocab.relation).sort().map((r) => opt(r, r.replace(/_/g, " "), "")).join("")}</select></div>
    <div><label class="lbl" for="f-st">Canon standing</label><select id="f-st">${opt("all", "Any standing", "all")}${Object.keys(G.vocab.canon_standing).map((r) => opt(r, LABEL.canon_standing[r], "")).join("")}</select></div>
    <div><label class="lbl" for="f-dom">Shelf</label><select id="f-dom">${opt("all", "Every shelf", "all")}${G.domains.map((d) => opt(d.id, d.title, "")).join("")}</select></div>
    <label class="check" for="f-ed"><input id="f-ed" type="checkbox"> Hide editorial links added in this import</label></div></details>
    <div class="row"><span class="count" id="rcount"></span><button class="btn quiet" id="f-reset" type="button">Reset filters</button></div>
    <ul class="results" id="results" aria-label="Matching entries"></ul>`;
  if (matchMedia("(max-width:900px)").matches) $("#fbox").open = false;
  const toggleGroup = (id, set) => $(id).addEventListener("click", (e) => {
    const b = e.target.closest("[data-v]"); if (!b) return;
    const v = b.dataset.v;
    if (e.altKey || e.shiftKey) { set.clear(); set.add(v); } else set.has(v) ? set.delete(v) : set.add(v);
    $$(id + " [data-v]").forEach((x) => x.setAttribute("aria-pressed", set.has(x.dataset.v)));
    refresh();
  });
  toggleGroup("#f-reg", st.registers); toggleGroup("#f-ev", st.evidence);
  $("#q").addEventListener("input", (e) => { st.q = e.target.value.trim().toLowerCase(); renderResults(); });
  $("#f-rel").onchange = (e) => { st.relation = e.target.value; refresh(); };
  $("#f-st").onchange = (e) => { st.standing = e.target.value; refresh(); };
  $("#f-dom").onchange = (e) => { st.domain = e.target.value; renderResults(); };
  $("#f-ed").onchange = (e) => { st.hideEditorial = e.target.checked; refresh(); };
  $("#f-reset").onclick = () => {
    Object.assign(st, { q: "", domain: "all", relation: "all", standing: "all", hideEditorial: false });
    Object.keys(G.vocab.register).forEach((r) => st.registers.add(r)); Object.keys(G.vocab.evidence).forEach((r) => st.evidence.add(r));
    $("#q").value = ""; $("#f-rel").value = "all"; $("#f-st").value = "all"; $("#f-dom").value = "all"; $("#f-ed").checked = false;
    $$("#f-reg [data-v], #f-ev [data-v]").forEach((x) => x.setAttribute("aria-pressed", "true"));
    refresh();
  };

  // ---------- filtering
  LUX.edgePasses = (e) => st.registers.has(e.register) && st.evidence.has(e.evidence) &&
    (st.relation === "all" || e.relation === st.relation) && (st.standing === "all" || e.canon_standing === st.standing) &&
    !(st.hideEditorial && e.canon_standing === "editorial_candidate");
  const filtersActive = () => st.relation !== "all" || st.standing !== "all" || st.hideEditorial ||
    st.registers.size < Object.keys(G.vocab.register).length || st.evidence.size < Object.keys(G.vocab.evidence).length;

  function matches(n) {
    if (st.domain !== "all" && n.domain !== st.domain) return false;
    if (!st.registers.has(n.register)) return false;
    if (filtersActive() && !LUX.edgesOf(n.id).some(LUX.edgePasses)) return false;
    if (!st.q) return true;
    const hay = [n.label, n.id, n.gloss, n.kind, JSON.stringify(n.attributes || {})].join(" ").toLowerCase();
    return st.q.split(/\s+/).every((w) => hay.includes(w));
  }
  function renderResults() {
    let list = G.nodes.filter(matches);
    if (!st.q && st.domain === "all" && !filtersActive()) list = START.map((id) => node.get(id)).concat(list.filter((n) => !START.includes(n.id)));
    else list.sort((a, b) => (b.label.toLowerCase().startsWith(st.q) - a.label.toLowerCase().startsWith(st.q)) || a.label.localeCompare(b.label));
    const shown = list.slice(0, 120);
    $("#rcount").textContent = `${list.length} of ${G.nodes.length} entries`;
    $("#results").innerHTML = shown.length ? shown.map((n) => `<li><button data-node="${esc(n.id)}" aria-current="${n.id === st.current}">
        <span class="nm">${esc(n.label)}</span><span class="sub">${esc(n.kind.replace(/_/g, " "))} · ${esc(LABEL.register[n.register])}${n.status !== "present" ? " · " + esc(LABEL.status[n.status] || n.status) : ""}</span></button></li>`).join("")
      + (list.length > shown.length ? `<li class="count" style="padding:8px 4px">${list.length - shown.length} more. Narrow the search to see them.</li>` : "")
      : `<li class="empty" style="padding:10px 4px">Nothing matches. Clear the search or reset the filters.</li>`;
    $$("#results [data-node]").forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
  }

  // ---------- folio
  const fmtVal = (v) => Array.isArray(v) ? (v.every((x) => Array.isArray(x)) ? v.map((x) => `<div>${esc(x.join(". "))}</div>`).join("") : esc(v.join(", ")))
    : typeof v === "object" && v ? Object.entries(v).map(([k, x]) => `${esc(k)}: ${esc(Array.isArray(x) ? x.join(" / ") : x)}`).join("<br>") : esc(v);
  const locBtn = (xid) => {
    const x = extract.get(xid); if (!x) return "";
    return `<button class="loc" data-extract="${esc(xid)}"><span class="src">${esc(x.source)}</span>${esc(x.locator)}</button>`;
  };
  LUX.locBtn = locBtn;

  function renderVersions(n) {
    if (!n.interpretations || !n.interpretations.length) return "";
    return `<section class="sect"><h3>Versioned interpretations</h3><div class="versions">${n.interpretations.map((id) => {
      const i = LUX.interp.get(id);
      return `<div class="version"><h4>${esc(i.question)}</h4><div class="vgrid">${i.variants.map((v) => `<div><b>${esc(v.value)}</b>
        <span class="ver">${esc(v.version)}</span>${LUX.chip("evidence", v.evidence)}${v.note ? `<p class="note" style="margin:6px 0 4px">${esc(v.note)}</p>` : ""}
        <div style="margin-top:6px">${locBtn(v.extract)}</div></div>`).join("")}</div>
        <p class="note" style="margin:8px 0 0">${esc(i.resolution === "unresolved" ? "Unresolved. Both readings are kept; neither overwrites the other." : "Resolution: " + i.resolution + ".")} ${esc(i.note || "")}</p></div>`;
    }).join("")}</div></section>`;
  }

  // Earlier standings stay visible: a recovered source changes an entry, it does not erase what it was.
  function historyBlock(h, open) {
    if (!h || !h.length) return "";
    const row = (x) => `<li><b>${esc(x.version)}</b> ${[x.status && LUX.chip("status", x.status), x.evidence && LUX.chip("evidence", x.evidence), x.canon_standing && LUX.chip("canon_standing", x.canon_standing)].filter(Boolean).join("")}
      ${x.locator ? `<span class="meta2">locator ${esc(x.locator.extract)}</span>` : ""}${x.note || x.gloss ? `<span class="note">${esc(x.note || x.gloss)}</span>` : ""}</li>`;
    return `<details class="hist"${open ? " open" : ""}><summary>History · ${h.length} versions</summary><ol>${h.map(row).join("")}</ol></details>`;
  }
  LUX.historyBlock = historyBlock;

  function edgeRow(e, id) {
    const fromSide = e.from === id, other = node.get(fromSide ? e.to : e.from);
    const a = e.attributes || {};
    const extra = a.path ? `Path ${a.path} · ${a.letter} · ${a.trump} · ${a.attribution}` : "";
    const ver = a.interpretation ? ` <span class="chip status-unrecovered plain">versioned</span>` : "";
    return `<li class="erow ${e.canon_standing === "editorial_candidate" ? "editorial" : ""} ${e.evidence === "rejected" ? "rejected" : ""}">
      <span class="who"><span class="dir">${esc(LUX.relLabel(e, fromSide))}</span><button class="node" data-node="${esc(other.id)}">${esc(other.label)}</button>${ver}</span>
      ${LUX.edgeChips(e)}
      ${e.note ? `<span class="note">${esc(e.note)}</span>` : ""}${extra ? `<span class="note">${esc(extra)}</span>` : ""}
      <span class="row">${locBtn(e.locator.extract)}${(e.locator.also || []).map(locBtn).join("")}</span>${historyBlock(e.history)}</li>`;
  }

  function renderFolio() {
    const n = node.get(st.current); if (!n) return;
    const all = LUX.edgesOf(n.id), shown = all.filter(LUX.edgePasses);
    const groups = {};
    for (const e of shown) (groups[e.relation] ||= []).push(e);
    const order = ["sense_of", "identity_claim", "non_identity", "pairs_with", "identified_with_in", "transmission", "reception_of", "recomposes", "resemblance", "associated_in_text"];
    const rels = Object.keys(groups).sort((a, b) => ((order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99)) || a.localeCompare(b));
    const attrs = Object.entries(n.attributes || {}).filter(([k]) => !k.startsWith("seed_"));
    $("#folio2").innerHTML = `
      <header><p class="eyebrow">${esc(n.kind.replace(/_/g, " "))} · ${esc(domainTitle.get(n.domain) || n.domain)}</p>
        <h2>${esc(n.label)}</h2>
        <div class="chips" style="margin-top:10px">${LUX.chip("register", n.register)}${LUX.chip("canon_standing", n.canon_standing)}${n.status !== "present" ? LUX.chip("status", n.status) : ""}${n.imported_from ? `<span class="chip plain">Imported from SYMBOLICA seed</span>` : ""}</div></header>
      ${n.gloss ? `<p class="gloss"><small>Editorial gloss</small>${esc(n.gloss)}</p>` : ""}
      ${attrs.length ? `<dl class="attrs">${attrs.map(([k, v]) => `<dt>${esc(k.replace(/_/g, " "))}</dt><dd>${fmtVal(v)}</dd>`).join("")}</dl>` : ""}
      ${renderVersions(n)}
      ${n.history ? `<section class="sect"><h3>Provenance history</h3>${historyBlock(n.history, true)}</section>` : ""}
      <section class="sect"><h3>Source passages</h3>${n.refs.length ? `<ul class="passages">${n.refs.map((r) => `<li>${locBtn(r.extract)}</li>`).join("")}</ul>`
        : `<p class="empty">No passage in the corpus supports this entry. It is kept only so the v0.1 library is not silently lost.</p>`}</section>
      <section class="sect"><h3>Golden Thread</h3>
        <svg id="nbhd" viewBox="0 0 800 460" role="group" aria-label="Connections of ${esc(n.label)}"></svg>
        <div class="legend2">${Object.keys(G.vocab.register).map((r) => `<span><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="${LUX.regColor(r)}" stroke-width="2"/></svg>${esc(LABEL.register[r])}</span>`).join("")}
          <span><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="${LUX.css("--vellum-dim")}" stroke-width="2" stroke-dasharray="5 4"/></svg>Derived or editorial</span>
          <span><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="${LUX.css("--vellum-dim")}" stroke-width="2" stroke-dasharray="1 4"/></svg>Interpretive</span>
          <span><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="${LUX.css("--rubric")}" stroke-width="2" stroke-dasharray="8 3 1 3"/></svg>Rejected</span></div></section>
      <section class="sect"><h3>Correspondences <span class="count">${shown.length}${shown.length < all.length ? ` of ${all.length}, filtered` : ""}</span></h3>
        ${rels.length ? `<div class="edges">${rels.map((r) => `<div class="relgroup"><h4>${esc(r.replace(/_/g, " "))} · ${groups[r].length}</h4>
          <ul style="list-style:none;margin:0;padding:0">${groups[r].map((e) => edgeRow(e, n.id)).join("")}</ul></div>`).join("")}</div>`
          : `<p class="empty">${all.length ? "Every connection is hidden by the current filters." : "No connections."}</p>`}</section>
      <section class="sect"><h3>Inquire</h3><div class="row"><button class="btn quiet" id="ask-orac">Ask Oraculum about ${esc(n.label.split(/:| — /)[0])}</button>
        ${n.kind === "celestial_order" ? `<button class="btn quiet" id="ask-choir">Read a question through the ${esc(n.label)} lens</button>` : ""}
        ${n.id === "choir:council" || n.id === "work:choir" ? `<button class="btn quiet" id="ask-choir-all">Convene the Choir</button>` : ""}
        <button class="btn quiet" id="keep-entry">Keep in my Sanctuary</button><span class="toast" id="keep-msg" role="status"></span></div></section>
      <section class="sect"><h3>Export</h3><div class="row">
        <button class="btn quiet" data-export="node">This entry and its neighbours</button>
        <button class="btn quiet" data-export="filtered">Everything the filters show</button>
        <button class="btn quiet" data-export="all">The whole graph</button></div></section>`;
    LUX.drawNeighbourhood(n, shown);
    $$("#folio2 [data-node]").forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
    $$("#folio2 [data-extract]").forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
    $$("#folio2 [data-export]").forEach((b) => (b.onclick = () => LUX.exportGraph(b.dataset.export, n.id)));
    if ($("#ask-choir")) $("#ask-choir").onclick = () => LUX.convene(null, [n.id.split(":")[1]]);
    if ($("#ask-choir-all")) $("#ask-choir-all").onclick = () => LUX.convene(null, ["seraphim", "cherubim", "thrones", "dominions", "virtues", "powers", "principalities", "archangels", "angels"]);
    $("#keep-entry").onclick = () => { $("#keep-msg").textContent = LUX.sanctuary.keep("entry", n.id) ? "Kept, in this page's memory" : "Already kept"; };
    $("#ask-orac").onclick = () => LUX.askOraculum(`What is ${n.label.split(/:| — /)[0].replace(/\s*\(.*\)$/, "")}?`);
  }

  function refresh() { renderResults(); renderFolio(); }
  LUX.views.library = {
    show(id) {
      if (id) st.current = id;
      document.title = `${node.get(st.current).label} · LUX ORDO`;
      refresh();
    },
  };
})();

/* ---- 25-graphview.js ---- */
/* Radial neighbourhood drawing for the library folio. */
(function () {
  "use strict";
  const { esc, node } = LUX;
  const trim = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

  LUX.drawNeighbourhood = function (hub, edges) {
    const svg = LUX.$("#nbhd"); if (!svg) return;
    const W = 800, H = 460, cx = W / 2, cy = H / 2;
    const others = []; const seen = new Map();
    for (const e of edges) {
      const o = e.from === hub.id ? e.to : e.from;
      if (!seen.has(o)) { seen.set(o, []); others.push(o); }
      seen.get(o).push(e);
    }
    const narrow = svg.clientWidth && svg.clientWidth < 480;
    const n = others.length, rings = n > 14 ? 2 : 1;
    const rx = narrow ? 190 : 220, ry = 165;
    let h = "";
    const pos = others.map((id, i) => {
      const a = (-90 + (i * 360) / Math.max(n, 1)) * Math.PI / 180;
      const k = rings === 2 && i % 2 ? 0.62 : 1;
      return [cx + rx * k * Math.cos(a), cy + ry * k * Math.sin(a)];
    });
    others.forEach((id, i) => {
      for (const e of seen.get(id)) {
        const dash = LUX.dashFor(e);
        const col = e.evidence === "rejected" ? LUX.css("--rubric") : LUX.regColor(e.register);
        h += `<line x1="${cx}" y1="${cy}" x2="${pos[i][0].toFixed(1)}" y2="${pos[i][1].toFixed(1)}" stroke="${col}" stroke-width="1.4" stroke-opacity=".85"${dash ? ` stroke-dasharray="${dash}"` : ""}><title>${esc(e.relation.replace(/_/g, " "))} · ${esc(e.evidence)}</title></line>`;
      }
    });
    const maxLab = n > 20 ? 16 : 24;
    others.forEach((id, i) => {
      const o = node.get(id), [x, y] = pos[i];
      const anchor = Math.abs(x - cx) < 24 ? "middle" : x > cx ? "start" : "end";
      const dx = anchor === "start" ? 9 : anchor === "end" ? -9 : 0, dy = anchor === "middle" ? (y < cy ? -11 : 19) : 4;
      h += `<g class="n" data-node="${esc(id)}" tabindex="0" role="button" aria-label="${esc(o.label)}"><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5" fill="${LUX.css("--lapis")}" stroke="${LUX.regColor(o.register)}" stroke-width="1.6"/>
        <text x="${(x + dx).toFixed(1)}" y="${(y + dy).toFixed(1)}" text-anchor="${anchor}">${esc(trim(o.label, maxLab))}</text><title>${esc(o.label)}</title></g>`;
    });
    h += `<g class="hub"><circle cx="${cx}" cy="${cy}" r="11" fill="${LUX.regColor(hub.register)}"/></g>`;
    if (!n) h += `<text x="${cx}" y="${cy + 34}" text-anchor="middle" fill="${LUX.css("--vellum-dim")}">No visible connections</text>`;
    svg.innerHTML = h;
    LUX.$$("g.n", svg).forEach((g) => {
      g.addEventListener("click", () => LUX.openNode(g.dataset.node));
      g.addEventListener("keydown", (e) => { if (e.key === "Enter") LUX.openNode(g.dataset.node); });
    });
  };
})();

/* ---- 30-sources.js ---- */
/* Source inspection: the drawer that opens any cited passage, and the Sources view. */
(function () {
  "use strict";
  const { G, $, $$, esc, extract, source, LABEL } = LUX;

  // which nodes and edges cite each extract
  const citedBy = new Map();
  const cite = (xid, what) => (citedBy.get(xid) || citedBy.set(xid, []).get(xid)).push(what);
  for (const n of G.nodes) for (const r of n.refs) cite(r.extract, { node: n.id });
  for (const e of G.edges) { cite(e.locator.extract, { edge: e }); for (const a of e.locator.also || []) cite(a, { edge: e }); }

  let lastFocus = null;
  LUX.inspect = function (xid) {
    const x = extract.get(xid); if (!x) return;
    const s = source.get(x.source);
    const users = citedBy.get(xid) || [];
    const nodeIds = [...new Set(users.flatMap((u) => (u.node ? [u.node] : [u.edge.from, u.edge.to])))];
    const fields = x.fields && Object.keys(x.fields).length ? Object.entries(x.fields).filter(([k]) => !["editions"].includes(k)) : [];
    lastFocus = document.activeElement;
    $("#drawer-wrap").innerHTML = `<div class="scrim" data-close></div>
      <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="dr-h">
        <header><div><p class="eyebrow">${esc(s.title)}</p><h3 id="dr-h">${esc(x.title || x.locator)}</h3></div>
          <button class="btn quiet" data-close aria-label="Close passage">Close</button></header>
        <div class="body">
          <div class="chips">${LUX.chip("status", s.status)}${x.fields && x.fields.editions ? `<span class="chip plain">Editions ${esc(x.fields.editions.join(", "))}</span>` : ""}</div>
          <p class="meta2">Locator: ${esc(x.locator)}<br>File: ${esc(s.file || "—")}${s.sha256 ? `<br>SHA-256: ${esc(s.sha256)}` : ""}</p>
          ${x.display ? `<p class="note">Display maths shown as plain text. <button class="linkish" id="dr-orig" type="button">Show the original markup</button></p>` : ""}
          <pre class="text" id="dr-text">${esc(x.display || x.text)}</pre>
          ${fields.length && x.source !== "SRC-HERM4" ? `<dl class="attrs">${fields.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(typeof v === "object" ? JSON.stringify(v) : v)}</dd>`).join("")}</dl>` : ""}
          ${s.note ? `<p class="note">${esc(s.note)}</p>` : ""}
          ${LUX.sanctuary ? `<div class="row"><button class="btn quiet" type="button" id="dr-keep">Keep in my Sanctuary</button><span class="toast" id="dr-keep-msg" role="status"></span></div>` : ""}
          <div><p class="eyebrow">Cited by</p><div class="chips">${nodeIds.slice(0, 40).map((id) => `<button class="tag" data-node="${esc(id)}">${esc(LUX.node.get(id).label)}</button>`).join("") || `<span class="empty">Not cited by any entry yet.</span>`}</div></div>
        </div></aside>`;
    const wrap = $("#drawer-wrap");
    $$("[data-close]", wrap).forEach((b) => (b.onclick = close));
    $$("[data-node]", wrap).forEach((b) => (b.onclick = () => { close(); LUX.openNode(b.dataset.node); }));
    if (x.display) $("#dr-orig", wrap).onclick = (ev) => {
      const orig = ev.target.dataset.on !== "1";
      $("#dr-text", wrap).textContent = orig ? x.text : x.display;
      ev.target.dataset.on = orig ? "1" : ""; ev.target.textContent = orig ? "Show plain text" : "Show the original markup";
    };
    if ($("#dr-keep", wrap)) $("#dr-keep", wrap).onclick = () => { $("#dr-keep-msg", wrap).textContent = LUX.sanctuary.keep("passage", xid) ? "Kept, in this page's memory" : "Already kept"; };
    wrap.onkeydown = (event) => {
      if (event.key !== "Tab") return;
      const buttons = $$("button:not(:disabled), a[href]", wrap);
      const first = buttons[0], last = buttons.at(-1);
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    };
    $("button[data-close].btn", wrap).focus();
  };
  function close() { $("#drawer-wrap").innerHTML = ""; if (lastFocus && lastFocus.focus) lastFocus.focus(); }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && $("#drawer-wrap").innerHTML) close(); });

  // ---------- Sources view
  let selected = "SRC-GLC";
  const byStatus = (st) => G.sources.filter((s) => s.status === st);
  function render() {
    const S = G.stats;
    const extractsOf = (id) => G.extracts.filter((x) => x.source === id);
    const row = (s) => `<tr class="${s.id === selected ? "sel" : ""}"><td><button class="t" data-src="${esc(s.id)}">${esc(s.title)}</button><div class="meta2">${esc(s.id)}</div></td>
      <td>${LUX.chip("status", s.status)}</td><td class="count">${extractsOf(s.id).length || "—"}</td>
      <td class="meta2">${s.sha256 ? esc(s.sha256.slice(0, 12)) + "…" : s.url || s.urls ? "link only" : "—"}</td></tr>`;
    const sel = LUX.source.get(selected), xs = extractsOf(selected);
    $("#sources-body").innerHTML = `
      <div class="stat">
        <div><b>${S.nodes}</b><span>entries</span></div><div><b>${S.edges}</b><span>typed links</span></div>
        <div><b>${S.extracts}</b><span>source passages</span></div><div><b>${S.sources_by_status.present || 0}</b><span>sources in hand</span></div>
        <div><b>${(S.sources_by_status.unrecovered || 0)}</b><span>unrecovered</span></div><div><b>${S.interpretations}</b><span>versioned readings</span></div>
        <div><b>${S.by_standing.editorial_candidate || 0}</b><span>editorial links</span></div><div><b>${S.exclusions}</b><span>exclusions logged</span></div>
      </div>
      <div class="srcgrid" style="margin-top:24px">
        <div><h3 class="lbl" style="font-family:var(--f-display);font-size:1.2rem;color:var(--gilt);letter-spacing:.06em;margin:0 0 8px">Source register</h3>
          <div class="tablewrap"><table class="srctable"><thead><tr><th>Source</th><th>Status</th><th>Passages</th><th>SHA-256</th></tr></thead>
          <tbody>${["present", "transcribed", "reference_only", "unrecovered", "not_supplied"].flatMap(byStatus).map(row).join("")}</tbody></table></div>
          <p class="note">Hashes are checked against the handoff manifest at every build. A hash proves the copy is unchanged; it says nothing about whether the text is true.</p>
        </div>
        <div><p class="eyebrow">${esc(sel.kind.replace(/_/g, " "))}</p><h3 style="font-family:var(--f-display);font-weight:400;font-size:1.6rem;margin:0 0 6px">${esc(sel.title)}</h3>
          <div class="chips">${LUX.chip("status", sel.status)}</div>
          <p>${esc(sel.note || "")}</p>
          ${[sel.url, ...(sel.urls || [])].filter(Boolean).map((u) => `<p class="meta2">Link: <a href="${esc(u)}" target="_blank" rel="noopener">${esc(u)}</a></p>`).join("")}
          ${sel.sha256 ? `<p class="meta2">SHA-256 ${esc(sel.sha256)}${sel.bytes ? ` · ${sel.bytes.toLocaleString("en")} bytes` : ""}</p>` : ""}
          ${sel.history ? `<h3 class="lbl" style="margin-top:16px;font-family:var(--f-display);font-size:1.1rem;color:var(--gilt)">Provenance history</h3>${LUX.historyBlock(sel.history, true)}` : ""}
          ${xs.length ? `<ul class="extlist">${xs.map((x) => `<li><button data-extract="${esc(x.id)}"><span>${esc(x.title || x.locator)}</span><span class="c">${x.cited ? "cited" : "uncited"}</span></button></li>`).join("")}</ul>`
            : `<p class="empty">${sel.status === "unrecovered" ? "Missing. No text is shown because none was recovered, and none has been written in its place." : "No passages extracted from this source."}</p>`}
          <h3 class="lbl" style="margin-top:22px;font-family:var(--f-display);font-size:1.1rem;color:var(--gilt)">Left out of the library</h3>
          <p class="note">Computational-governance material in mixed documents is excluded and logged, never silently dropped.</p>
          <ul class="extlist">${G.exclusions_summary.map((x) => `<li><span style="display:flex;justify-content:space-between;padding:6px 2px"><span>${esc(LUX.source.get(x.source)?.title || x.source)}</span><span class="c">${x.count} excluded</span></span></li>`).join("")}</ul>
        </div></div>`;
    $$("#sources-body [data-src]").forEach((b) => (b.onclick = () => { selected = b.dataset.src; render(); }));
    $$("#sources-body [data-extract]").forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
  }
  LUX.views.sources = { show: render };
})();

/* ---- 40-geometria.js ---- */
/* Geometria: the First Light v0.1 sacred form generator, carried over unchanged.
   Defaults stay 9 vertices, 36 pairwise connections, 40.00 degrees. */
(function () {
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
/* ================= GEOMETRIA ================= */
const ORDERS=[3,6,9,12,27,81]; let order=9;
const ordersEl=document.getElementById("orders");
ordersEl.innerHTML=ORDERS.map(o=>`<button data-o="${o}" aria-pressed="${o===order}">${o}</button>`).join("");
ordersEl.onclick=e=>{const b=e.target.closest("[data-o]");if(!b)return;order=+b.dataset.o;ordersEl.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===b));drawGeo();};
["rot","rings","allc"].forEach(id=>document.getElementById(id).addEventListener("input",drawGeo));
const NOTES={3:"The triangle: the first closed figure. Euclid I.1 builds it from the vesica piscis.",
  6:"The hexagon's side equals its circumradius, which is why six circles pack around a seventh.",
  9:"Nine vertices: the angelic orders in CHOIR, and the enneagon that frames the Cathedral's ninth ring.",
  12:"Twelve vertices: the Twelve Threads. 66 chords, and 30° between neighbours.",
  27:"27 = 3³. 351 chords; the full web becomes a dense rosette.",
  81:"81 = 3⁴ = 9². 3,240 chords; the web resolves into a field of nested caustic circles."};
function drawGeo(){
  const cv=document.getElementById("geoCanvas"), x=cv.getContext("2d"), W=cv.width, c=W/2, R=W*0.42;
  const rot=+document.getElementById("rot").value, rings=+document.getElementById("rings").value, all=document.getElementById("allc").checked;
  document.getElementById("rotV").textContent=rot+"°"; document.getElementById("ringsV").textContent=rings;
  x.fillStyle=css("--lapis"); x.fillRect(0,0,W,W);
  x.strokeStyle=css("--lapis-3"); x.lineWidth=2;
  for(let i=1;i<=rings;i++){x.beginPath();x.arc(c,c,R*i/rings,0,Math.PI*2);x.stroke();}
  const P=[...Array(order)].map((_,i)=>{const a=(rot-90+i*360/order)*Math.PI/180;return [c+R*Math.cos(a),c+R*Math.sin(a)];});
  if(all){
    x.strokeStyle=css("--gilt"); x.globalAlpha=Math.max(.08,Math.min(.7,6/order)); x.lineWidth=order>27?1:1.6;
    x.beginPath(); for(let i=0;i<order;i++)for(let j=i+1;j<order;j++){x.moveTo(...P[i]);x.lineTo(...P[j]);} x.stroke(); x.globalAlpha=1;
  }
  x.strokeStyle=css("--gilt"); x.lineWidth=3; x.beginPath(); P.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p)); x.closePath(); x.stroke();
  x.fillStyle=css("--vellum"); const r=order>27?4:8; P.forEach(p=>{x.beginPath();x.arc(...p,r,0,Math.PI*2);x.fill();});
  x.fillStyle=css("--gilt"); x.beginPath(); x.arc(c,c,9,0,Math.PI*2); x.fill();
  document.getElementById("oV").textContent=order;
  document.getElementById("oC").textContent=(order*(order-1)/2).toLocaleString("en");
  document.getElementById("oA").textContent=(360/order).toFixed(2)+"°";
  document.getElementById("geoNote").textContent=NOTES[order];
}

LUX.views.geometria = { show: drawGeo };
})();

/* ---- 45-oraculum-engine.js ---- */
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

/* ---- 47-choir-engine.js ---- */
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

/* ---- 50-export.js ---- */
/* JSON export. Copy works everywhere; a file download is offered only when the app runs from
   a local file, because hosted viewers block page-started downloads. */
(function () {
  "use strict";
  const { G, $, esc } = LUX;

  function subgraph(mode, id) {
    let edges;
    if (mode === "all") edges = G.edges;
    else if (mode === "filtered") edges = G.edges.filter(LUX.edgePasses);
    else edges = LUX.edgesOf(id).filter(LUX.edgePasses);
    const ids = new Set(mode === "all" ? G.nodes.map((n) => n.id) : edges.flatMap((e) => [e.from, e.to]));
    if (id) ids.add(id);
    const nodes = G.nodes.filter((n) => ids.has(n.id));
    const xs = new Set();
    nodes.forEach((n) => n.refs.forEach((r) => xs.add(r.extract)));
    edges.forEach((e) => { xs.add(e.locator.extract); (e.locator.also || []).forEach((a) => xs.add(a)); });
    const extracts = G.extracts.filter((x) => xs.has(x.id));
    const srcIds = new Set(extracts.map((x) => x.source));
    const ints = G.interpretations.filter((i) => ids.has(i.subject) || edges.some((e) => e.id === i.subject));
    const st = LUX.libState;
    return {
      format: G.format, exported_from: "LUX ORDO OS v0.6", scope: mode, focus: id || null,
      filters: mode === "all" ? null : { registers: [...st.registers], evidence: [...st.evidence], relation: st.relation, canon_standing: st.standing, hide_editorial: st.hideEditorial },
      vocab: G.vocab, sources: G.sources.filter((s) => srcIds.has(s.id)), nodes, edges, interpretations: ints, extracts,
    };
  }

  LUX.exportGraph = function (mode, id) {
    const data = subgraph(mode, id);
    const text = JSON.stringify(data, null, 1);
    const local = LUX.canSave;
    const name = `lux-ordo-${mode}${id ? "-" + id.replace(/[^a-z0-9]+/gi, "-") : ""}.json`;
    $("#drawer-wrap").innerHTML = `<div class="scrim" data-close></div><aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="ex-h">
      <header><div><p class="eyebrow">Export · ${esc(mode === "node" ? "entry and neighbours" : mode === "filtered" ? "current filters" : "whole graph")}</p>
      <h3 id="ex-h">${data.nodes.length} entries · ${data.edges.length} links · ${data.extracts.length} passages</h3></div>
      <button class="btn quiet" data-close>Close</button></header>
      <div class="body"><p class="note">Every link carries its locator, register, relationship, evidence and canon standing. Cited passages and their sources travel with it.</p>
      <div class="row"><button class="btn" id="ex-copy">Copy JSON</button>${local ? `<button class="btn quiet" id="ex-save">Save ${esc(name)}</button>` : ""}<span class="toast" id="ex-msg" role="status"></span></div>
      <label class="lbl" for="ex-text" style="font-family:var(--f-mono);font-size:.64rem;letter-spacing:.1em;text-transform:uppercase;color:var(--gilt-dim)">JSON (${(text.length / 1024).toFixed(0)} KB)</label>
      <textarea id="ex-text" class="json" readonly spellcheck="false"></textarea>
      ${local ? "" : `<p class="note">To write a file, run <code>npm run export</code> in the project folder.</p>`}</div></aside>`;
    const ta = $("#ex-text"); ta.value = text;
    LUX.$$("#drawer-wrap [data-close]").forEach((b) => (b.onclick = () => ($("#drawer-wrap").innerHTML = "")));
    $("#ex-copy").onclick = () => {
      const done = () => ($("#ex-msg").textContent = "Copied");
      const fallback = () => { ta.focus(); ta.select(); $("#ex-msg").textContent = "Selected. Press Ctrl+C or ⌘C to copy."; };
      try { navigator.clipboard.writeText(text).then(done, fallback); } catch (e) { fallback(); }
    };
    if (local) $("#ex-save").onclick = () => {
      LUX.saveFile(name, text); $("#ex-msg").textContent = "Saved";
    };
  };
  LUX.subgraph = subgraph;
})();

/* ---- 60-oraculum.js ---- */
/* The Oraculum view: a question box over the deterministic engine (45-oraculum-engine.js). */
(function () {
  "use strict";
  const { G, $, $$, esc } = LUX;
  const O = window.LUX_ORACULUM(G);
  LUX.oraculum = O;
  const EXAMPLES = ["Is Sophia the same as Shakti?", "What is the Golden Thread?", "Did Jewish Wisdom influence the Johannine Logos?",
                    "Who is Khali?", "How are Typhon and the Queen of Dragons related?", "Will Sophia return on August 6?"];
  const REG_ORDER = ["historical_tradition", "theological_hypothesis", "original_mythology", "contemplative_interpretation", "formal_model", "method"];
  const KIND = { versioned_reading: "Versioned reading", rejected_claim: "Rejected claim", disputed_claim: "Disputed claim", unsupported_claim: "Unsupported claim",
                 stated_distinction: "Stated distinction", unmerged_counterpart: "Same name, separate entries" };
  let last = null;
  // A quote is a literal cut from the indexed passage. Its fidelity is always shown: a whole sentence, or the
  // literal opening of a longer one (the ellipsis is ours, outside the quotation marks).
  const FID = { verbatim: ["Verbatim sentence", "A whole sentence, copied literally from the indexed passage"],
                shortened: ["Shortened · literal opening", "The literal opening of a longer sentence; open the passage for the rest"],
                window: ["Excerpt · literal window", "A literal stretch from inside a long sentence, around the words it is quoted for"] };
  // marks: [[start, end]] relative to the quote, for words a reading claims
  LUX.quoteHTML = (p, marks) => {
    let body = esc(p.quote);
    if (marks && marks.length) {
      const ms = [...marks].sort((a, b) => a[0] - b[0]); let i = 0; body = "";
      for (const [a, b] of ms) { if (a < i) continue; body += esc(p.quote.slice(i, a)) + "<mark>" + esc(p.quote.slice(a, b)) + "</mark>"; i = b; }
      body += esc(p.quote.slice(i));
    }
    const f = FID[p.fidelity] || FID.verbatim;
    return `${p.fidelity === "window" ? "…" : ""}<q>${body}</q>${p.fidelity === "shortened" || p.fidelity === "window" ? "…" : ""}
    <span class="fid fid-${esc(p.fidelity)}" title="${f[1]}">${f[0]}</span>${p.rendering ? `<span class="fid fid-markup" title="${esc(p.rendering)}">Original markup kept</span>` : ""}`;
  };
  LUX.frameHTML = (fr) => fr ? `<p class="frame"><span class="chip plain">${esc(fr.mode)} inquiry</span> ${esc(fr.text)} <span class="always">${esc(fr.always)}</span></p>` : "";

  const refs = (cs) => (cs || []).map((n) => `<button class="cite" data-cite="${n}" aria-label="Passage ${n}">${n}</button>`).join("");
  const line = (s, cls = "") => `<li class="${cls}"><span>${esc(s.text)}</span> ${refs(s.cites)}
    ${s.edge ? `<span class="chips">${LUX.chip("register", s.register)}${LUX.chip("evidence", s.evidence)}${LUX.chip("canon_standing", s.canon_standing)}${s.genealogy_level ? LUX.chip("genealogy", s.genealogy_level) : ""}</span>` : ""}</li>`;

  function render(r) {
    const sec = (title, body, open = true) => body ? `<section class="sect"><details${open ? " open" : ""}><summary><h3>${esc(title)}</h3></summary>${body}</details></section>` : "";
    const anchors = r.anchors.length ? r.anchors.map((a) => `<button class="tag" data-node="${esc(a.id)}">${esc(a.label)}</button>`).join("") : `<span class="empty">No entry named</span>`;
    const readings = REG_ORDER.filter((k) => r.readings[k]).map((k) => `<div class="relgroup"><h4>${esc(LUX.LABEL.register[k])} · ${r.readings[k].length}</h4>
      <ul class="olist">${r.readings[k].map((s) => line(s)).join("")}</ul></div>`).join("");
    const contra = r.contradictions.map((c) => c.kind === "versioned_reading"
      ? `<li class="vr"><b>${esc(c.question)}</b> <span class="chip plain">${esc(c.resolution)}</span>
          <ul>${c.variants.map((v) => `<li><span>${esc(v.value)}</span> <span class="ver">${esc(v.version)}</span> ${refs(v.cites)}</li>`).join("")}</ul>
          ${c.note ? `<p class="note">${esc(c.note)}</p>` : ""}</li>`
      : `<li><span class="kind">${esc(KIND[c.kind] || c.kind)}</span> <span>${esc(c.text)}</span> ${refs(c.cites)}</li>`).join("");
    const paths = r.paths.map((p) => `<li class="${p.editorial ? "editorial" : ""}"><b>${esc(LUX.node.get(p.from).label)} → ${esc(LUX.node.get(p.to).label)}</b>
      <p class="note">${esc(p.text)}</p><ol>${p.steps.map((s) => `<li class="${s.editorial ? "editorial" : ""}"><span>${esc(s.text)}</span> ${refs(s.cites)}</li>`).join("")}</ol></li>`).join("");
    const passages = r.passages.map((p) => `<li id="op-${p.n}"><span class="n">${p.n}</span><div><button class="loc" data-extract="${esc(p.extract)}">${esc(p.source_title)} · ${esc(p.locator)}</button>
      ${LUX.quoteHTML(p)}${p.sha256 ? `<span class="meta2">SHA-256 ${esc(p.sha256.slice(0, 16))}…</span>` : ""}</div></li>`).join("");
    $("#orac-out").innerHTML = `
      ${r.boundary ? `<p class="boundary" role="note">${esc(r.boundary)}</p>` : ""}
      ${LUX.frameHTML(r.frame)}
      <div class="readas"><span class="lbl">Read as</span> ${r.intent.map((i) => `<span class="chip plain">${esc(i)}</span>`).join("")} <span class="lbl">about</span> ${anchors}</div>
      ${r.response.length ? `<section class="sect"><h3>Response</h3><ul class="olist resp">${r.response.map((s) => line(s, s.kind || "")).join("")}</ul></section>` : ""}
      ${sec("Competing readings and contradictions", contra && `<ul class="olist contra">${contra}</ul>`)}
      ${sec("Paths between the named entries", paths && `<ul class="olist paths">${paths}</ul>`)}
      ${sec("Readings by register", readings, false)}
      ${sec("Editorial links · not established", r.editorial.length && `<ul class="olist">${r.editorial.map((e) => `<li class="editorial"><span>${esc(e.text)}</span> ${refs(e.cites)}${e.note ? `<span class="note">${esc(e.note)}</span>` : ""}</li>`).join("")}</ul>`, false)}
      ${sec("Unresolved", r.unresolved.length && `<ul class="olist">${r.unresolved.map((u) => `<li><span>${esc(u.text)}</span> ${refs(u.cites)}</li>`).join("")}</ul>`)}
      ${sec("Passages cited", passages && `<ol class="opass">${passages}</ol>`)}
      ${r.notes.map((n) => `<p class="note">${esc(n)}</p>`).join("")}
      <p class="meta2">${esc(r.engine)}</p>
      <div class="row"><button class="btn quiet" id="orac-json">Copy this inquiry as JSON</button><span class="toast" id="orac-msg" role="status"></span></div>`;
    $$("#orac-out [data-node]").forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
    $$("#orac-out [data-extract]").forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
    $$("#orac-out [data-cite]").forEach((b) => (b.onclick = () => {
      const p = r.passages[+b.dataset.cite - 1]; if (p) LUX.inspect(p.extract);
    }));
    $("#orac-json").onclick = () => {
      const text = JSON.stringify(r, null, 1);
      const ok = () => ($("#orac-msg").textContent = "Copied");
      try { navigator.clipboard.writeText(text).then(ok, () => ($("#orac-msg").textContent = "Copy blocked here; use npm run ask -- --json")); } catch (e) { $("#orac-msg").textContent = "Copy blocked here"; }
    };
  }

  function run(q) {
    $("#orac-q").value = q;
    last = O.ask(q);
    render(last);
    try { sessionStorage.setItem("lux-orac-q", q); } catch (e) { /* storage may be unavailable */ }
  }
  LUX.askOraculum = (q) => { LUX.go("oraculum"); run(q); };

  $("#orac-ex").innerHTML = EXAMPLES.map((q) => `<button class="tag" type="button">${esc(q)}</button>`).join("");
  $$("#orac-ex button").forEach((b) => (b.onclick = () => run(b.textContent)));
  $("#orac-form").addEventListener("submit", (e) => { e.preventDefault(); const q = $("#orac-q").value.trim(); if (q) run(q); });

  LUX.views.oraculum = {
    show() {
      document.title = "Oraculum · LUX ORDO";
      if (!last) { let q = ""; try { q = sessionStorage.getItem("lux-orac-q") || ""; } catch (e) { /* none */ } if (q) run(q); }
    },
  };
})();

/* ---- 65-choir.js ---- */
/* The Celestial Choir view: the Council of Nine over CHOIR (47-choir-engine.js), which reads through ORACULUM. */
(function () {
  "use strict";
  const { G, $, $$, esc } = LUX;
  const C = window.LUX_CHOIR(G, LUX.oraculum);
  LUX.choir = C;
  const EXAMPLES = ["Can reconciliation preserve freedom without abandoning justice?", "What does protection require of a community?",
                    "What is the Golden Thread?", "Who are the Archons?", "Can the Carian Lock harm me?"];
  const TRIADS = ["Contemplation", "Governance", "Manifestation"];
  const KIND = { lens_definition: "Lens definition · versions", source_versions: "Sources · versions", source_rejected_claim: "Sources · rejected claim",
                 source_disputed_claim: "Sources · disputed claim", source_unsupported_claim: "Sources · unsupported claim",
                 source_stated_distinction: "Sources · stated distinction", source_unmerged_counterpart: "Sources · same name, separate entries" };
  const selected = new Set(C.LENSES.map((L) => L.key));
  let last = null;

  const refs = (cs) => (cs || []).map((n) => `<button class="cite" data-cite="${n}" aria-label="Passage ${n}">${n}</button>`).join("");
  // each excerpt is shown with the claimed words marked at their own spans; a title-only word is said to be in the title
  const excerpts = (r, i) => { const p = r.passages[i.n - 1]; if (!p) return "";
    const ex = i.excerpts.map((c, k) => `<blockquote class="cq">${LUX.quoteHTML({ ...c, rendering: p.rendering },
      i.terms.filter((t) => t.where === "body" && t.excerpt === k).map((t) => [t.start - c.start, t.end - c.start]))}</blockquote>`).join("");
    return `${ex}<button class="loc cqloc" data-extract="${esc(p.extract)}">${esc(p.source_title)} · ${esc(p.locator)}</button>`; };
  const versions = (v) => v.variants.map((x) => `<span class="vv"><b>${esc(x.value)}</b> <span class="ver">${esc(x.version)}</span>${refs(x.cites)}</span>`).join(`<span class="or">${v.interpretation ? "or" : "·"}</span>`)
    + (v.interpretation ? ` <span class="chip plain unres">unresolved</span>` : v.variants.length > 1 ? ` <span class="chip plain">sources agree</span>` : "");

  function card(r, p) {
    const L = p.lens;
    const head = `<header><p class="eyebrow">${esc(p.triad)} · ${esc(L.emblem)}</p><h3><button class="linkish" data-node="${esc(p.order)}">${esc(p.label)}</button></h3>
      <p class="cov">“${esc(L.covenant)}” ${refs(L.cites)}</p>
      <dl class="lens"><dt>Virtue</dt><dd>${versions(L.virtue)}</dd><dt>Shadow</dt><dd>${versions(L.shadow)}</dd><dt>Faculty</dt><dd>${esc(L.faculty)}</dd></dl></header>`;
    const hist = L.history.length ? `<details class="hist"><summary>Historical background · ${L.history.length}</summary><ol>${L.history.map((h) =>
      `<li><span>${esc(LUX.REL[h.relation] ? LUX.REL[h.relation][0] : h.relation)} <button class="linkish" data-node="${esc(h.to)}">${esc(h.label)}</button></span>${LUX.chip("register", h.register)}${LUX.chip("evidence", h.evidence)}${refs(h.cites)}</li>`).join("")}</ol></details>` : "";
    if (p.status === "abstains") return `<article class="ccard abst" data-order="${esc(p.order)}">${head}
      <p class="status">Abstains</p><p class="note">${esc(p.text)}</p>${hist}</article>`;
    return `<article class="ccard" data-order="${esc(p.order)}">${head}
      <p class="prompt">${esc(L.prompt)}</p>
      <h4>Reading</h4><ul class="clist">${p.reading.map((i) => `<li><span>${esc(i.text)}</span> ${refs([i.n])}${excerpts(r, i)}</li>`).join("")}</ul>
      <h4>Shadow examination</h4><p class="prompt">${esc(p.shadow.prompt)}</p>
      ${p.shadow.passages.length ? `<ul class="clist">${p.shadow.passages.map((s) => `<li><span>${esc(s.text)}</span> ${refs([s.n])}${excerpts(r, s)}</li>`).join("")}</ul>` : `<p class="note">${esc(p.shadow.empty)}</p>`}
      ${hist}</article>`;
  }

  function render(r) {
    const sec = (title, body, open = true) => body ? `<section class="sect"><details${open ? " open" : ""}><summary><h3>${esc(title)}</h3></summary>${body}</details></section>` : "";
    const li = (x, kind) => `<li>${kind ? `<span class="kind">${esc(kind)}</span>` : ""}<span>${esc(x.text)}</span> ${refs(x.cites || (x.n ? [x.n] : []))}</li>`;
    const passages = r.passages.map((p) => `<li id="cp-${p.n}"><span class="n">${p.n}</span><div><button class="loc" data-extract="${esc(p.extract)}">${esc(p.source_title)} · ${esc(p.locator)}</button>
      ${LUX.quoteHTML(p)}${p.sha256 ? `<span class="meta2">SHA-256 ${esc(p.sha256.slice(0, 16))}…</span>` : ""}</div></li>`).join("");
    const reads = r.perspectives.filter((p) => p.status === "reads").length;
    $("#choir-out").innerHTML = `
      ${r.boundary ? `<p class="boundary" role="note">${esc(r.boundary)}</p>` : ""}
      ${LUX.frameHTML(r.frame)}
      ${r.limits && r.limits.length ? `<section class="sect"><h3>What the corpus itself says</h3><ul class="olist">${r.limits.map((s) => li(s)).join("")}</ul></section>` : ""}
      <ul class="olist cmethod">${r.method.map((m) => li(m)).join("")}</ul>
      ${r.grounding ? `<div class="readas"><span class="lbl">Grounded by ORACULUM in</span> ${r.grounding.anchors.length ? r.grounding.anchors.map((a) => `<button class="tag" data-node="${esc(a.id)}">${esc(a.label)}</button>`).join("") : `<span class="empty">no named entry</span>`}
        <span class="lbl">${r.grounding.candidates ?? 0} passages reached · ${reads} of ${r.perspectives.length} perspectives read · ${r.perspectives.length - reads} abstain</span>
        <button class="btn quiet" id="choir-orac" type="button">Open in Oraculum</button></div>` : ""}
      <div class="council">${TRIADS.map((t) => { const ps = r.perspectives.filter((p) => p.triad === t); return ps.length ? `<section class="triad" aria-label="${esc(t)}"><h3 class="tri">${esc(t)}</h3>${ps.map((p) => card(r, p)).join("")}</section>` : ""; }).join("")}</div>
      ${sec("Complementary readings", r.complementary.length && `<ul class="olist">${r.complementary.map((x) => li(x)).join("")}</ul>`)}
      ${sec("Tensions", r.tensions.length && `<ul class="olist">${r.tensions.map((x) => li(x)).join("")}</ul>`)}
      ${sec("Disagreements", r.disagreements.length && `<ul class="olist">${r.disagreements.map((x) => li(x, KIND[x.kind] || x.kind)).join("")}</ul>`)}
      ${sec("Unresolved", r.unresolved.length && `<ul class="olist">${r.unresolved.map((x) => li(x)).join("")}</ul>`)}
      ${sec("Passages cited", passages && `<ol class="opass">${passages}</ol>`, false)}
      ${r.notes.map((n) => `<p class="note">${esc(n)}</p>`).join("")}
      <div class="empty-throne" role="note"><svg viewBox="0 0 40 48" width="34" height="40" aria-hidden="true"><path d="M8 46V20h24v26M8 30h24M12 20V6c0-2 2-4 4-4h8c2 0 4 2 4 4v14" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>
        <p><b>Silent Throne.</b> The throne at the centre of the council is empty. The perspectives are not counted, ranked or merged into a verdict, and none of them is an angel or a messenger. You decide what any of this means.</p></div>
      <p class="meta2">${esc(r.engine)}</p>
      <div class="row"><button class="btn quiet" id="choir-json" type="button">Copy this council as JSON</button><span class="toast" id="choir-msg" role="status"></span></div>`;
    $$("#choir-out [data-node]").forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
    $$("#choir-out [data-extract]").forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
    $$("#choir-out [data-cite]").forEach((b) => (b.onclick = () => { const p = r.passages[+b.dataset.cite - 1]; if (p) LUX.inspect(p.extract); }));
    if ($("#choir-orac")) $("#choir-orac").onclick = () => LUX.askOraculum(r.question);
    $("#choir-json").onclick = () => {
      const text = JSON.stringify(r, null, 1);
      const ok = () => ($("#choir-msg").textContent = "Copied");
      try { navigator.clipboard.writeText(text).then(ok, () => ($("#choir-msg").textContent = "Copy blocked here; use npm run choir -- --json")); } catch (e) { $("#choir-msg").textContent = "Copy blocked here"; }
    };
  }

  function syncPicks() {
    $$("#choir-picks input").forEach((i) => (i.checked = selected.has(i.value)));
    $("#choir-count").textContent = `${selected.size} of 9`;
  }
  function run(q) {
    $("#choir-q").value = q;
    last = C.convene(q, { orders: [...selected] });
    render(last);
    try { sessionStorage.setItem("lux-choir", JSON.stringify({ q, o: [...selected] })); } catch (e) { /* storage may be unavailable */ }
  }
  LUX.convene = (q, orders) => {
    if (orders) { selected.clear(); orders.forEach((o) => selected.add(o)); syncPicks(); }
    LUX.go("choir");
    if (q) run(q); else { $("#choir-out").innerHTML = ""; $("#choir-q").focus(); }
  };

  $("#choir-picks").innerHTML = TRIADS.map((t) => `<fieldset><legend>${esc(t)}</legend>${C.LENSES.filter((L) => L.triad === t).map((L) =>
    `<label class="pick"><input type="checkbox" value="${esc(L.key)}" checked><span><b>${esc(L.label)}</b><small>${esc([...new Set(L.virtue)].join(" / "))}</small></span></label>`).join("")}</fieldset>`).join("");
  $$("#choir-picks input").forEach((i) => (i.onchange = () => { i.checked ? selected.add(i.value) : selected.delete(i.value); syncPicks(); }));
  $("#choir-all").onclick = () => { C.LENSES.forEach((L) => selected.add(L.key)); syncPicks(); };
  $("#choir-none").onclick = () => { selected.clear(); syncPicks(); };
  $("#choir-ex").innerHTML = EXAMPLES.map((q) => `<button class="tag" type="button">${esc(q)}</button>`).join("");
  $$("#choir-ex button").forEach((b) => (b.onclick = () => run(b.textContent)));
  $("#choir-form").addEventListener("submit", (e) => { e.preventDefault(); const q = $("#choir-q").value.trim(); if (q) run(q); });
  syncPicks();

  LUX.views.choir = {
    show() {
      document.title = "Celestial Choir · LUX ORDO";
      if (!last) {
        let s = null; try { s = JSON.parse(sessionStorage.getItem("lux-choir") || "null"); } catch (e) { /* none */ }
        if (s && s.q) { if (Array.isArray(s.o)) { selected.clear(); s.o.forEach((o) => selected.add(o)); syncPicks(); } run(s.q); }
      }
    },
  };
})();

/* ---- 70-axis-math.js ---- */
/* HERMETIC AXIS · mathematics. Pure and deterministic: no graph, no randomness, no network.
   Constructions for GEOMETRIA and interval arithmetic for HARMONIA. Every number here is a property of a
   construction or a ratio. None of them carries a meaning; meanings live in the graph, attributed to sources.
   Runs in the browser (window.LUX_AXIS_MATH) and in Node (module.exports), from the same file. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.LUX_AXIS_MATH = factory;
})(typeof self !== "undefined" ? self : this, function createAxisMath() {
  "use strict";
  const PHI = (1 + Math.sqrt(5)) / 2, R3 = Math.sqrt(3), TAU = 2 * Math.PI;
  const deg = (r) => (r * 180) / Math.PI;
  const round = (x, d = 6) => +x.toFixed(d);
  const m = (name, exact, value, note) => ({ name, exact, value: value === null ? null : round(value), note: note || null });
  const poly = (n, r = 1, rot = -Math.PI / 2) => Array.from({ length: n }, (_, k) => [r * Math.cos(rot + (TAU * k) / n), r * Math.sin(rot + (TAU * k) / n)]);
  const dist = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));

  // ---------------------------------------------------------------- symmetry, by brute force over the dihedral group D_n
  // Elements act on vertex indices: rotation by k, or reflection k - i. Returns the group order and which elements
  // preserve a given structure, so stated symmetry counts are checked rather than asserted.
  function dihedral(n) {
    const els = [];
    for (let k = 0; k < n; k++) { els.push({ name: `r${k}`, f: (i) => (i + k) % n }); els.push({ name: `s${k}`, f: (i) => (((k - i) % n) + n) % n }); }
    return els;
  }
  const setKey = (s) => [...s].sort((a, b) => a - b).join(",");
  const preserves = (g, family) => { const keys = new Set(family.map(setKey)); return family.every((s) => keys.has(setKey(s.map(g.f)))); };
  const fixesEach = (g, family) => family.every((s) => setKey(s.map(g.f)) === setKey(s));

  // ---------------------------------------------------------------- constructions
  function vesica() {
    const r = 1, c1 = [-r / 2, 0], c2 = [r / 2, 0], h = R3 * r;           // centres one radius apart
    const lensArea = (2 * Math.PI / 3 - R3 / 2) * r * r;
    return { id: "vesica-piscis", label: "Vesica piscis", symmetry: { group: "D2", order: 4 },
      shapes: [{ circle: [c1, r] }, { circle: [c2, r] }, { line: [[0, -h / 2], [0, h / 2]] }, { line: [c1, c2] }, { line: [c1, [0, h / 2]] }, { line: [c2, [0, h / 2]] }],
      measurements: [
        m("Lens height : width", "√3 : 1", h / r, "Two circles of radius r, each through the other's centre: the lens is r wide and √3·r tall."),
        m("Angle of the lens at each tip", "120°", 120),
        m("Lens area / r²", "2π/3 − √3/2", lensArea),
        m("Triangle formed by the centres and a tip", "equilateral, side r", dist(c1, [0, h / 2]) / r, "Every side equals r: ratio 1."),
      ] };
  }
  function flower(rings = 2) {
    // hexagonal lattice of equal circles, each centre on neighbours' circumferences
    const cs = [[0, 0]];
    for (let k = 1; k <= rings; k++) for (let s = 0; s < 6; s++) for (let j = 0; j < k; j++) {
      const a = (TAU * s) / 6, b = (TAU * (s + 2)) / 6;
      cs.push([k * Math.cos(a) + j * Math.cos(b), k * Math.sin(a) + j * Math.sin(b)].map((v) => round(v, 9)));
    }
    const count = cs.length, expected = 1 + 3 * rings * (rings + 1);
    // v0.5.1: incidence counted from coordinates, at every centre whose six neighbours are all present.
    // A circumference passes through a point at distance exactly r; a closed disc contains it at distance ≤ r.
    // A circle's own centre lies inside its disc but not on its circumference, so the two counts differ by one.
    const EPS = 1e-9, near = (a, b) => Math.abs(a - b) < EPS;
    const inner = cs.filter((c) => cs.filter((d) => near(dist(c, d), 1)).length === 6);
    const through = inner.map((c) => cs.filter((d) => near(dist(c, d), 1)).length);
    const inside = inner.map((c) => cs.filter((d) => dist(c, d) <= 1 + EPS).length);
    const one = (xs) => (xs.every((x) => x === xs[0]) ? xs[0] : null);
    return { id: "flower-of-life", label: rings === 1 ? "Seed of Life (7 circles)" : `Flower of Life (${count} circles)`, symmetry: { group: "D6", order: 12 },
      shapes: [...cs.map((c) => ({ circle: [c, 1] })), { circle: [[0, 0], rings + 1] }],
      measurements: [
        m("Circles", `1 + 3k(k+1) for k = ${rings} rings`, count, `Centred hexagonal number; the formula gives ${expected}.`),
        m("Distance between neighbouring centres / radius", "1", 1),
        m("Fully surrounded centres", "1 + 3(k−1)k", inner.length, "Centres whose six neighbouring circles are all drawn."),
        m("Circumferences passing through each fully surrounded centre", "6 (the six neighbours)", one(through),
          "Counted from coordinates: circles whose centre lies exactly one radius away."),
        m("Closed discs containing each fully surrounded centre", "7 (the six neighbours, plus its own circle)", one(inside),
          "Its own circle contains the centre but does not pass through it. Containment and incidence are different counts."),
        m("Angle between neighbouring centres, seen from a centre", "60°", 60),
      ] };
  }
  function star(n, k, id, label, extra) {
    const P = poly(n), lines = [];
    for (let i = 0; i < n; i++) lines.push({ line: [P[i], P[(i + k) % n]] });
    return { id, label, symmetry: { group: `D${n}`, order: 2 * n }, shapes: [{ circle: [[0, 0], 1] }, ...lines], measurements: extra(P) };
  }
  const pentagram = () => star(5, 2, "pentagram", "Pentagram {5/2}", (P) => {
    const side = dist(P[0], P[1]), diag = dist(P[0], P[2]);
    return [
      m("Diagonal : side of the pentagon", "φ = (1+√5)/2", diag / side, "The golden ratio, exactly."),
      m("φ² − φ − 1", "0", PHI * PHI - PHI - 1, "φ is the positive root of x² = x + 1."),
      m("Angle at each point of the star", "36°", 36),
      m("Unicursal (drawn in one stroke)", "yes: gcd(5, 2) = 1", 1),
    ];
  });
  const hexagram = () => {
    const c = star(6, 2, "hexagram", "Hexagram {6/2}", (P) => {
      const tri = dist(P[0], P[2]);
      return [
        m("Triangle side / circumradius", "√3", tri, "Each of the two equilateral triangles."),
        m("Inner hexagon side / circumradius", "√3/3 = 1/√3", tri / 3),
        m("Star area / one triangle's area", "4/3", 4 / 3, "The star is one triangle plus three small triangles, each a ninth of it."),
        m("Angle at each point", "60°", 60),
        m("Unicursal (drawn in one stroke)", "no: gcd(6, 2) = 2, so two separate triangles", 0),
      ];
    });
    return c;
  };

  // Platonic solids from coordinates; vertex, edge and face counts are computed, then checked against {p, q}
  function solids() {
    const sgn = [1, -1], perms = (v) => [[v[0], v[1], v[2]], [v[1], v[2], v[0]], [v[2], v[0], v[1]]];
    const cube = []; for (const a of sgn) for (const b of sgn) for (const c of sgn) cube.push([a, b, c]);
    const tetra = cube.filter((v) => v[0] * v[1] * v[2] > 0);
    const octa = []; for (const a of sgn) for (let i = 0; i < 3; i++) { const v = [0, 0, 0]; v[i] = a; octa.push(v); }
    const icosa = []; for (const a of sgn) for (const b of sgn) icosa.push(...perms([0, a, b * PHI]));
    const dodeca = [...cube]; for (const a of sgn) for (const b of sgn) dodeca.push(...perms([0, a / PHI, b * PHI]));
    const S = [["tetrahedron", "Tetrahedron", tetra, 3, 3, "tetrahedron", 24], ["cube", "Cube", cube, 4, 3, "octahedron", 48],
               ["octahedron", "Octahedron", octa, 3, 4, "cube", 48], ["dodecahedron", "Dodecahedron", dodeca, 5, 3, "icosahedron", 120],
               ["icosahedron", "Icosahedron", icosa, 3, 5, "dodecahedron", 120]];
    return S.map(([id, label, V, p, q, dual, order]) => {
      let min = Infinity; for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) min = Math.min(min, dist(V[i], V[j]));
      const E = []; for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) if (Math.abs(dist(V[i], V[j]) - min) < 1e-9) E.push([i, j]);
      const F = (2 * E.length) / p;                                     // each edge borders two faces of p edges
      const dihedralAngle = deg(2 * Math.asin(Math.cos(Math.PI / q) / Math.sin(Math.PI / p)));
      return { id, label, schlafli: [p, q], dual, vertices: V, edges: E, symmetry: { group: { 24: "full tetrahedral", 48: "full octahedral", 120: "full icosahedral" }[order], order },
        measurements: [m("Vertices", "V", V.length), m("Edges", "E", E.length), m("Faces", `F = 2E/${p}`, F),
          m("Euler characteristic", "V − E + F = 2", V.length - E.length + F), m("Schläfli symbol", `{${p}, ${q}}`, null, `${q} faces of ${p} sides meet at each vertex.`),
          m("Dihedral angle", "2·arcsin(cos(π/q) / sin(π/p))", dihedralAngle, "degrees"), m("Dual", dual, null)] };
    });
  }
  // Why exactly five: every {p, q} with p, q ≥ 3 whose angles leave room at a vertex, (p − 2)(q − 2) < 4
  const platonicCondition = () => { const out = []; for (let p = 3; p <= 12; p++) for (let q = 3; q <= 12; q++) if ((p - 2) * (q - 2) < 4) out.push([p, q]); return out; };

  // The ninefold lattice of CHOIR SYMBOLICA (README §4): nine vertices in Z/9Z, triads = residue classes mod 3
  function ninefold() {
    const n = 9, triads = [0, 1, 2].map((r) => [r, r + 3, r + 6]);
    const G = dihedral(n);
    const keepSet = G.filter((g) => preserves(g, triads)).length;      // the unlabelled set of three triangles
    const keepEach = G.filter((g) => fixesEach(g, triads)).length;     // each named triad, as a set
    const keepLabels = G.filter((g) => [...Array(n).keys()].every((i) => g.f(i) === i)).length;
    const P = poly(n);
    return { id: "ninefold", label: "Ninefold lattice (three triads)", symmetry: { group: "D9", order: G.length },
      shapes: [{ circle: [[0, 0], 1] }, ...triads.flatMap((t) => t.map((v, i) => ({ line: [P[v], P[t[(i + 1) % 3]]] })))],
      measurements: [m("Vertices", "9", n), m("Edges (within each triad)", "9", triads.length * 3), m("Triangles", "3", triads.length),
        m("Angle between neighbouring vertices", "40°", 360 / n), m("Central separation within a triad", "120°", 360 / 3),
        m("Symmetries of the nonagon", "|D9| = 18", G.length), m("…preserving the unlabelled set of triangles", "18", keepSet),
        m("…preserving each named triad as a set", "3", keepEach), m("…preserving every vertex label", "1 (the identity)", keepLabels)],
      triads };
  }

  function mandala144() {
    const n = 144, divisors = []; for (let d = 1; d <= n; d++) if (n % d === 0) divisors.push(d);
    const pts = Array.from({ length: n }, (_, k) => [Math.cos(-Math.PI / 2 + (TAU * k) / n), Math.sin(-Math.PI / 2 + (TAU * k) / n)]);
    // v0.5.1: two structures, two symmetry groups, both found by brute force over D144 acting on point indices.
    // The 144 points alone are preserved by all 288 elements. The construction as drawn marks every twelfth point and
    // joins the marked points by a {12/5} star; only the elements that send marked points to marked points survive.
    const G144 = dihedral(n), marked = Array.from({ length: 12 }, (_, i) => 12 * i);
    const star = marked.map((v, i) => [v, marked[(i + 5) % 12]]);
    const unmarked = G144.filter((g) => preserves(g, [Array.from({ length: n }, (_, k) => k)])).length;
    const keepMarks = G144.filter((g) => preserves(g, [marked])).length;
    const keepDrawn = G144.filter((g) => preserves(g, [marked]) && preserves(g, star)).length;
    return { id: "mandala-144", label: "144-point mandala",
      symmetry: { group: keepDrawn === 24 ? "D12" : `order ${keepDrawn}`, order: keepDrawn, of: "the construction as drawn: 12 marked points and the {12/5} star" },
      symmetries: { unmarked_points: unmarked, marked_points: keepMarks, as_drawn: keepDrawn },
      shapes: [{ circle: [[0, 0], 1] }, ...pts.map((p, k) => ({ dot: [p, k % 12 === 0 ? 0.018 : 0.008] })), ...poly(12).map((p, i, P) => ({ line: [p, P[(i + 5) % 12]] }))],
      measurements: [
        m("Symmetries of the 144 points, unmarked", "D144: 144 rotations + 144 reflections = 288", unmarked),
        m("…that also keep the 12 marked points marked", "D12: 12 rotations + 12 reflections = 24", keepMarks,
          "Distinguishing twelve points removes every symmetry that would move a marked point onto an unmarked one."),
        m("…that also keep the {12/5} star", "D12 = 24", keepDrawn, "Adding distinctions to a symmetric figure can only keep or shrink its symmetry group. That is a fact about the figure, not a principle about anything else."),m("Angle between neighbouring points", "360° / 144 = 2.5°", 360 / n), m("Prime factorisation", "144 = 2⁴ · 3²", 2 ** 4 * 3 ** 2),
        m("Number of divisors", "(4+1)(2+1) = 15", divisors.length), m("Regular polygons drawable from these points", `one per divisor ≥ 3: ${divisors.filter((d) => d >= 3).join(", ")}`, divisors.filter((d) => d >= 3).length),
        m("12 threads × 12", "144", 12 * 12), m("432 / 144", "3", 432 / 144, "Arithmetic only. GOD / LOGOS CANON §6.2: each mathematical subclaim of the 144/432 artifact must be checked individually; the artifact itself is not in the corpus.")],
      divisors };
  }

  // ---------------------------------------------------------------- HARMONIA: exact ratios, cents, frequencies
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  function ratio(s) {
    const m2 = /^\s*(\d{1,6})\s*(?:\/\s*(\d{1,6}))?\s*$/.exec(String(s));
    if (!m2) throw new Error(`not a ratio: ${s}`);
    const p = +m2[1], q = +(m2[2] || 1);
    if (!p || !q) throw new Error(`not a ratio: ${s}`);
    const g = gcd(p, q); return [p / g, q / g];
  }
  const rstr = ([p, q]) => (q === 1 ? `${p}` : `${p}/${q}`);
  const mul = (a, b) => { const p = a[0] * b[0], q = a[1] * b[1], g = gcd(p, q); return [p / g, q / g]; };
  const div = (a, b) => mul(a, [b[1], b[0]]);
  const cents = (r) => 1200 * Math.log2(r[0] / r[1]);
  function octaveReduce(r) { let [p, q] = r; while (p >= 2 * q) q *= 2; while (p < q) p *= 2; const g = gcd(p, q); return [p / g, q / g]; }
  const NOTES = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"];
  function nearestNote(f, a4 = 440) {
    const semis = 12 * Math.log2(f / a4), k = Math.round(semis), midi = 69 + k;
    return { name: NOTES[((midi % 12) + 12) % 12] + (Math.floor(midi / 12) - 1), cents_off: round((semis - k) * 100, 2), reference: `A4 = ${a4} Hz, twelve-tone equal temperament (a convention)` };
  }
  const SPEED = 343;                                                   // m/s in dry air at 20 °C
  // v0.5.1: every frequency is checked at the engine boundary: a finite number of hertz, greater than zero.
  // Nothing is coerced: a string, NaN, ±Infinity, zero or a negative number is rejected, never turned into null or NaN output.
  function hz(f, what = "frequency", max = Infinity) {
    if (typeof f !== "number" || !Number.isFinite(f)) throw new Error(`${what} must be a finite number of hertz`);
    if (!(f > 0)) throw new Error(`${what} must be greater than 0 Hz`);
    if (f > max) throw new Error(`${what} must be at most ${max} Hz`);
    return f;
  }
  const a4Of = (opts) => (opts && opts.a4 !== undefined ? hz(opts.a4, "reference A4") : 440);
  function interval(f1, r, opts = {}) {
    hz(f1, "fundamental", 20000);
    if (f1 < 1) throw new Error("fundamental must be between 1 and 20000 Hz");
    const R = typeof r === "string" ? ratio(r) : r;
    if (!Array.isArray(R) || R.length !== 2 || !R.every((v) => Number.isInteger(v) && v > 0)) throw new Error(`not a ratio: ${r}`);
    const f2 = (f1 * R[0]) / R[1]; opts = { ...opts, a4: a4Of(opts) };
    return { f1: round(f1, 4), ratio: rstr(R), f2: round(f2, 4), cents: round(cents(R), 3), octave_reduced: rstr(octaveReduce(R)),
      difference_hz: round(Math.abs(f2 - f1), 4), period_ms: [round(1000 / f1, 4), round(1000 / f2, 4)],
      wavelength_m: [round(SPEED / f1, 4), round(SPEED / f2, 4)], speed_of_sound: `${SPEED} m/s (dry air, 20 °C)`,
      notes: [nearestNote(f1, opts.a4), nearestNote(f2, opts.a4)],
      common_period_ms: round((1000 * R[1]) / f1, 4) };
  }
  function frequency(f, opts = {}) {
    hz(f); opts = { ...opts, a4: a4Of(opts) };
    return { hz: f, period_ms: round(1000 / f, 4), wavelength_m: round(SPEED / f, 4), speed_of_sound: `${SPEED} m/s (dry air, 20 °C)`,
             note: nearestNote(f, opts.a4), octaves: [-2, -1, 1, 2].map((k) => round(f * 2 ** k, 4)),
             audible: f >= 20 && f <= 20000 ? "within the nominal range of human hearing (20 Hz – 20 kHz)" : "outside the nominal range of human hearing" };
  }
  // Check the HARMONIA claims (README §5) on a given list of ratios
  function harmoniaChecks(list) {
    const R = list.map(ratio);
    const classes = new Set(R.map((r) => rstr(octaveReduce(r))));
    const triples = [0, 3, 6].map((i) => R.slice(i, i + 3).map((r) => rstr(div(r, R[i]))));
    return { ratios: R.map(rstr), distinct: new Set(R.map(rstr)).size, pitch_classes: classes.size, pitch_class_list: [...classes],
             triples_relative: triples, cents: R.map((r) => round(cents(r), 3)) };
  }
  // waveform samples for the sum of two sines (deterministic), t in ms
  function waveform(f1, f2, ms, n = 600) {
    hz(f1); hz(f2);
    if (typeof ms !== "number" || !Number.isFinite(ms) || !(ms > 0)) throw new Error("duration must be a finite number of milliseconds greater than 0");
    if (!Number.isInteger(n) || n < 2 || n > 100000) throw new Error("sample count must be an integer from 2 to 100000");
    const out = []; for (let i = 0; i < n; i++) { const t = (ms * i) / (n - 1) / 1000; out.push(round((Math.sin(TAU * f1 * t) + Math.sin(TAU * f2 * t)) / 2, 5)); }
    return out;
  }

  return { PHI, constructions: { vesica, flower, pentagram, hexagram, ninefold, mandala144 }, solids, platonicCondition, dihedral,
           ratio, rstr, cents, octaveReduce, interval, frequency, hz, harmoniaChecks, waveform, nearestNote, gcd };
});

/* ---- 71-correspondentia-engine.js ---- */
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

/* ---- 75-axis.js ---- */
/* HERMETIC AXIS · the three studios: GEOMETRIA (constructions, added beneath the unchanged First Light generator),
   HARMONIA (interval arithmetic, waveform, optional sound) and CORRESPONDENTIA (one symbol across six traditions).
   Mathematics comes from 70-axis-math.js; meanings come only from the graph, attributed. */
(function () {
  "use strict";
  const { G, $, $$, esc } = LUX;
  const M = window.LUX_AXIS_MATH();
  const K = window.LUX_CORRESPONDENTIA(G, LUX.oraculum);
  const AX = G.axis;
  LUX.axis = { M, K };
  const refs = (cs) => (cs || []).map((n) => `<button class="cite" data-x="${esc(n)}" aria-label="Open passage">↗</button>`).join("");
  const xbtn = (xid) => { const x = LUX.extract.get(xid); return x ? `<button class="loc" data-extract="${esc(xid)}">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</button>` : ""; };
  const wire = (root) => {
    $$("[data-extract]", root).forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
    $$("[data-node]", root).forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
  };
  const fmt = (v) => (v === null ? "—" : Number.isInteger(v) ? v.toLocaleString("en") : v.toLocaleString("en", { maximumFractionDigits: 6 }));

  // ---------------------------------------------------------------- the studio switcher
  const STUDIOS = [["geometria", "Geometria", "Sacred form"], ["harmonia", "Harmonia", "Harmonic order"], ["correspondentia", "Correspondentia", "Correspondences"]];
  for (const [id] of STUDIOS) {
    const nav = $(`#v-${id} .axisnav`);
    nav.innerHTML = `<p class="eyebrow">Sphere VI · Hermetic Axis</p><div class="studios">${STUDIOS.map(([s, name, sub]) =>
      `<a href="#${s}" ${s === id ? 'aria-current="page"' : ""}><b>${name}</b><small>${sub}</small></a>`).join("")}</div>`;
  }
  // GOD / LOGOS CANON §6.1: the four layers, shown wherever a studio could be mistaken for a claim about the world
  const rule = LUX.extract.get(AX.rule.extract);
  const LAYERS = ["Mathematical", "Historical", "Symbolic", "Physical mechanism"];
  const ruleHTML = `<details class="rule"><summary>The four layers (GOD / LOGOS CANON §6.1)</summary><pre class="ruletext">${esc(rule.text)}</pre>${xbtn(AX.rule.extract)} ${(AX.rule.also || []).map(xbtn).join(" ")}</details>`;

  // ---------------------------------------------------------------- GEOMETRIA · constructions
  const C = M.constructions;
  const BUILD = [["vesica-piscis", "Vesica piscis", C.vesica], ["flower-of-life", "Flower of Life", () => C.flower(2)], ["pentagram", "Pentagram", C.pentagram],
                 ["hexagram", "Hexagram", C.hexagram], ["platonic-solids", "Platonic solids", null], ["ninefold", "Ninefold lattice", C.ninefold], ["mandala-144", "144-point mandala", C.mandala144]];
  const SOLIDS = M.solids();
  const gst = { id: "ninefold", solid: "dodecahedron", turn: 24 };
  function svgOf(shapes) {
    const pts = []; for (const s of shapes) { if (s.circle) { const [[x, y], r] = s.circle; pts.push([x - r, y - r], [x + r, y + r]); } if (s.line) pts.push(...s.line); if (s.dot) pts.push(s.dot[0]); }
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0, pad = Math.max(w, h) * 0.06;
    const sw = Math.max(w, h) / 260;
    const body = shapes.map((s) => s.circle ? `<circle cx="${s.circle[0][0]}" cy="${s.circle[0][1]}" r="${s.circle[1]}"/>`
      : s.line ? `<line x1="${s.line[0][0]}" y1="${s.line[0][1]}" x2="${s.line[1][0]}" y2="${s.line[1][1]}" class="ln"/>`
      : `<circle cx="${s.dot[0][0]}" cy="${s.dot[0][1]}" r="${s.dot[1]}" class="dot"/>`).join("");
    return `<svg class="cfig" viewBox="${x0 - pad} ${y0 - pad} ${w + 2 * pad} ${h + 2 * pad}" role="img" aria-label="Construction drawing" style="--sw:${sw}">${body}</svg>`;
  }
  function solidSVG(S, turn) {
    const a = (turn * Math.PI) / 180, b = 0.42;
    const P = S.vertices.map(([x, y, z]) => { const X = x * Math.cos(a) + z * Math.sin(a), Z = -x * Math.sin(a) + z * Math.cos(a); return [X, y * Math.cos(b) - Z * Math.sin(b), y * Math.sin(b) + Z * Math.cos(b)]; });
    const r = Math.max(...P.map((p) => Math.hypot(p[0], p[1]))) * 1.12;
    const lines = S.edges.map(([i, j]) => `<line x1="${P[i][0]}" y1="${P[i][1]}" x2="${P[j][0]}" y2="${P[j][1]}" class="ln${(P[i][2] + P[j][2]) / 2 < 0 ? " back" : ""}"/>`).join("");
    return `<svg class="cfig" viewBox="${-r} ${-r} ${2 * r} ${2 * r}" role="img" aria-label="${esc(S.label)}, orthographic projection" style="--sw:${r / 130}">${lines}</svg>`;
  }
  function layers(id) {
    const cfg = AX.constructions[id] || { nodes: [] };
    const nodes = cfg.nodes.map((n) => LUX.node.get(n)).filter(Boolean);
    const hist = nodes.filter((n) => n.register === "historical_tradition"), sym = nodes.filter((n) => n.register !== "historical_tradition");
    const entry = (n) => `<li><button class="linkish" data-node="${esc(n.id)}">${esc(n.label)}</button> ${LUX.chip("register", n.register)}${LUX.chip("status", n.status)}${LUX.chip("canon_standing", n.canon_standing)}
      ${n.gloss ? `<p class="note">${esc(n.gloss)}</p>` : ""}</li>`;
    const xs = (cfg.extracts || []).map((x) => `<li>${xbtn(x)}</li>`).join("");
    return `<div class="layers">
      <section><h4>Mathematical</h4><p class="note">Computed in the browser from the construction itself and checked by the test suite. Valid whatever anyone believes about it.</p></section>
      <section><h4>Historical</h4>${hist.length ? `<ul class="plain">${hist.map(entry).join("")}</ul>` : `<p class="note">No historical source for this construction is in the corpus. None is supplied here.</p>`}
        ${hist.some((n) => n.status === "unsourced_v0_1") ? `<p class="note warn">This entry was written for v0.1 without a source and stays quarantined.</p>` : ""}</section>
      <section><h4>Symbolic</h4>${sym.length || xs ? `<ul class="plain">${sym.map(entry).join("")}${xs}</ul>` : `<p class="note">No symbolic reading of this construction is in the corpus.</p>`}
        <p class="note">${esc(cfg.note || "")}</p></section>
      <section><h4>Physical mechanism</h4><p class="note">No physical hypothesis is defined or tested in the corpus for this construction. GOD / LOGOS CANON §6.1 asks for defined variables, a mechanism, prediction, controlled measurement and replication before any such claim.</p>${xbtn("glc:6.1")}</section>
    </div>`;
  }
  function drawConstruction() {
    const host = $("#constr-out");
    let fig, meas, label, sym, extra = "";
    if (gst.id === "platonic-solids") {
      const S = SOLIDS.find((s) => s.id === gst.solid);
      fig = solidSVG(S, gst.turn); meas = S.measurements; label = S.label; sym = S.symmetry;
      const ok = M.platonicCondition().map(([p, q]) => `{${p}, ${q}}`).join(", ");
      extra = `<div class="seg" id="solid-pick" role="group" aria-label="Solid">${SOLIDS.map((s) => `<button data-s="${s.id}" aria-pressed="${s.id === gst.solid}">${esc(s.label)}</button>`).join("")}</div>
        <label for="solid-turn">Turn <span class="valnum">${gst.turn}°</span></label><input id="solid-turn" type="range" min="0" max="360" value="${gst.turn}">
        <p class="note">Why exactly five: regular faces of p sides meeting q at a vertex close up only when (p − 2)(q − 2) &lt; 4. The pairs that pass: ${ok}.</p>`;
    } else {
      const c = BUILD.find((b) => b[0] === gst.id)[2]();
      fig = svgOf(c.shapes); meas = c.measurements; label = c.label; sym = c.symmetry;
    }
    host.innerHTML = `<div class="cgrid"><div class="cdraw">${fig}</div><div class="cmeas"><h3>${esc(label)}</h3>${extra}
      <table class="mtab"><thead><tr><th>Measurement</th><th>Exact</th><th>Value</th></tr></thead><tbody>
      ${meas.map((r) => `<tr><td>${esc(r.name)}${r.note ? `<span class="note">${esc(r.note)}</span>` : ""}</td><td>${esc(r.exact)}</td><td class="num">${fmt(r.value)}</td></tr>`).join("")}
      <tr><td>Symmetry group${sym.of ? `<span class="note">of ${esc(sym.of)}</span>` : ""}</td><td>${esc(sym.group)}</td><td class="num">${sym.order}</td></tr></tbody></table></div></div>
      ${layers(gst.id)}`;
    wire(host);
    if ($("#solid-pick")) {
      $$("#solid-pick button").forEach((b) => (b.onclick = () => { gst.solid = b.dataset.s; drawConstruction(); }));
      $("#solid-turn").oninput = (e) => { gst.turn = +e.target.value; drawConstruction(); $("#solid-turn").focus(); };
    }
  }
  $("#constr").innerHTML = `<header class="axhead"><p class="eyebrow">Geometria · constructions</p><h2>Sacred form, measured</h2>
    <p class="lede">Each construction is drawn and measured exactly. Its history and its meanings are shown only where the corpus holds them, each in its own layer.</p>${ruleHTML}</header>
    <div class="seg cpick" id="constr-pick" role="group" aria-label="Construction">${BUILD.map(([id, name]) => `<button data-c="${id}" aria-pressed="${id === gst.id}">${esc(name)}</button>`).join("")}</div>
    <div id="constr-out"></div>`;
  $$("#constr-pick button").forEach((b) => (b.onclick = () => { gst.id = b.dataset.c; $$("#constr-pick button").forEach((x) => x.setAttribute("aria-pressed", x === b)); drawConstruction(); }));
  wire($("#constr"));
  const geoShow = LUX.views.geometria.show;
  LUX.views.geometria.show = (...a) => { geoShow(...a); document.title = "Geometria · Hermetic Axis · LUX ORDO"; drawConstruction(); };

  // ---------------------------------------------------------------- HARMONIA
  const HR = LUX.node.get(AX.harmonia.ratios.node).attributes.ratios;
  const COMMON = [["2/1", "octave"], ["3/2", "perfect fifth"], ["4/3", "perfect fourth"], ["5/4", "major third"], ["6/5", "minor third"], ["5/3", "major sixth"], ["9/8", "major tone"], ["16/15", "diatonic semitone"]];
  const hst = { f: 256, r: "3/2", vol: 0.05 };
  // v0.6: one shared tone for HARMONIA and the Sanctuary's Quiet Room. Nothing is created before a person presses a
  // button; sine waves only, 20 Hz – 4 kHz, at most 60 seconds, volume at most 25% (gain 0.125), and it stops on request,
  // on leaving the view, or when another tone starts.
  let audio = null;
  const TONE = { MIN_HZ: 20, MAX_HZ: 4000, MAX_SECONDS: 60, MAX_VOL: 0.25, DEFAULT_VOL: 0.05 };
  function toneStop() {
    if (!audio) return;
    const { ctx, g, t, onstop } = audio; audio = null; clearTimeout(t);
    try { g.gain.setTargetAtTime(0, ctx.currentTime, 0.03); setTimeout(() => ctx.close(), 200); } catch (e) { /* already closed */ }
    if (onstop) onstop();
  }
  function toneStart({ freqs, seconds = 3, vol = TONE.DEFAULT_VOL, onstop = null }) {
    toneStop();
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return "This browser has no Web Audio.";
    try { freqs.forEach((f) => M.hz(f)); } catch (e) { return e.message; }
    if (!freqs.length || freqs.some((f) => f < TONE.MIN_HZ || f > TONE.MAX_HZ)) return "Sound plays only between 20 Hz and 4 kHz.";
    const secs = Math.min(Math.max(+seconds || 0, 1), TONE.MAX_SECONDS), v = Math.min(Math.max(+vol || 0, 0), TONE.MAX_VOL);
    const ctx = new Ctx(), g = ctx.createGain(); g.gain.value = 0; g.connect(ctx.destination);
    for (const f of freqs) { const o = ctx.createOscillator(); o.type = "sine"; o.frequency.value = f; o.connect(g); o.start(); o.stop(ctx.currentTime + secs + 0.1); }
    g.gain.setTargetAtTime(v / 2, ctx.currentTime, 0.04);
    g.gain.setTargetAtTime(0, ctx.currentTime + secs - 0.15, 0.05);
    audio = { ctx, g, onstop, t: setTimeout(toneStop, secs * 1000 + 200) };
    return null;
  }
  LUX.tone = { start: toneStart, stop: toneStop, setVolume: (v) => { if (audio) audio.g.gain.setTargetAtTime(Math.min(Math.max(+v || 0, 0), TONE.MAX_VOL) / 2, audio.ctx.currentTime, 0.04); },
               get active() { return !!audio; }, LIMITS: TONE };

  const AUDIO_NOTE = "Sound plays only when you press Play, for three seconds, quietly by default, between 20 Hz and 4 kHz.";
  const resetPlay = () => { const b = $("#h-play"); if (b) { b.textContent = "Play 3 s"; b.setAttribute("aria-pressed", "false"); } };
  function stopAudio() { if (audio && audio.owner === "harmonia") toneStop(); resetPlay(); }
  function play() {
    if (audio && audio.owner === "harmonia") return stopAudio();
    let iv; try { iv = M.interval(hst.f, hst.r); } catch (e) { $("#h-audio-msg").textContent = "Nothing to play: " + e.message; return; }
    const err = toneStart({ freqs: [iv.f1, iv.f2], seconds: 3, vol: hst.vol, onstop: resetPlay });
    if (err) { $("#h-audio-msg").textContent = err; return; }
    audio.owner = "harmonia"; $("#h-audio-msg").textContent = AUDIO_NOTE;
    $("#h-play").textContent = "Stop"; $("#h-play").setAttribute("aria-pressed", "true");
  }
  function drawWave(iv) {
    const cv = $("#h-wave"), x = cv.getContext("2d"), W = cv.width, H = cv.height;
    const ms = Math.min(Math.max(iv.common_period_ms * 2, 1000 * 4 / iv.f1), 80);
    const samples = M.waveform(iv.f1, iv.f2, ms, 900);
    x.fillStyle = LUX.css("--lapis-2"); x.fillRect(0, 0, W, H);
    x.strokeStyle = LUX.css("--lapis-3"); x.lineWidth = 1; x.beginPath(); x.moveTo(0, H / 2); x.lineTo(W, H / 2); x.stroke();
    const line = (arr, col, lw) => { x.strokeStyle = col; x.lineWidth = lw; x.beginPath(); arr.forEach((v, i) => { const px = (i / (arr.length - 1)) * W, py = H / 2 - v * H * 0.42; i ? x.lineTo(px, py) : x.moveTo(px, py); }); x.stroke(); };
    line(M.waveform(iv.f1, iv.f1, ms, 900), LUX.css("--vellum-dim"), 1);
    line(M.waveform(iv.f2, iv.f2, ms, 900), LUX.css("--r-hist") || LUX.css("--verdigris"), 1);
    line(samples, LUX.css("--gilt"), 2.2);
    $("#h-wave-cap").textContent = `${ms.toFixed(2)} ms shown. Gold: the sum of the two sines. The pattern repeats every ${iv.common_period_ms} ms (the common period, 1/${iv.f1} s × the ratio's denominator).`;
  }
  function harmonia() {
    let iv; const msg = $("#h-msg");
    try { iv = M.interval(hst.f, hst.r); msg.textContent = ""; }
    catch (e) { msg.textContent = e.message; $("#h-read").innerHTML = ""; $("#h-wave-cap").textContent = "No result: the input was rejected."; return; }
    const rows = [["Ratio", iv.ratio], ["Second frequency", `${fmt(iv.f2)} Hz`], ["Interval size", `${fmt(iv.cents)} cents`], ["Within one octave", iv.octave_reduced],
      ["Difference", `${fmt(iv.difference_hz)} Hz`], ["Periods", `${iv.period_ms.join(" ms · ")} ms`], ["Wavelengths in air", `${iv.wavelength_m.join(" m · ")} m`],
      ["Nearest equal-tempered notes", `${iv.notes.map((n) => `${n.name} (${n.cents_off > 0 ? "+" : ""}${n.cents_off}¢)`).join(" · ")}`]];
    $("#h-read").innerHTML = rows.map(([k, v]) => `<div><span>${esc(k)}</span><b>${esc(v)}</b></div>`).join("");
    $("#h-conv").textContent = `Conventions: ${iv.notes[0].reference}; sound speed ${iv.speed_of_sound}.`;
    drawWave(iv);
    $$("#h-ratios button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.r === iv.ratio || (b.dataset.r === "2/1" && iv.ratio === "2")));
  }
  function motifs() {
    const chk = M.harmoniaChecks(HR);
    const rx = AX.harmonia.ratios.extract;
    const mot = AX.harmonia.motifs.map((mo) => {
      const n = LUX.node.get(mo.node), x = LUX.extract.get(mo.extract), F = M.frequency(mo.hz);
      const sp = LUX.oraculum.spanQuote(x, [String(mo.hz)]);
      const c = sp.excerpts[0], t = sp.terms[0];
      const quote = c ? LUX.quoteHTML(c, t && t.where === "body" ? [[t.start - c.start, t.end - c.start + 3]] : []) : "";
      return `<li class="motif"><h4>${esc(mo.text)} · <button class="linkish" data-node="${esc(n.id)}">${esc(n.label)}</button></h4>
        <span class="chips">${LUX.chip("register", n.register)}${LUX.chip("canon_standing", n.canon_standing)}${LUX.chip("status", n.status)}</span>
        <blockquote class="cq">${quote}</blockquote>${xbtn(mo.extract)}
        <dl class="mprops"><dt>Period</dt><dd>${F.period_ms} ms</dd><dt>Wavelength in air</dt><dd>${F.wavelength_m} m</dd><dt>Nearest note</dt><dd>${esc(F.note.name)} (${F.note.cents_off > 0 ? "+" : ""}${F.note.cents_off}¢)</dd><dt>Octaves</dt><dd>${F.octaves.join(", ")} Hz</dd></dl>
        <p class="note">${esc(mo.note)} A symbolic record: these are the measurable properties of the number, and nothing in the corpus establishes an effect.</p>
        <button class="btn quiet" data-setf="${mo.hz}" type="button">Use ${mo.hz} Hz as the fundamental</button></li>`;
    }).join("");
    $("#h-records").innerHTML = `<section class="sect"><h3>The HARMONIA ratios (CHOIR SYMBOLICA README §5)</h3>
      <p class="note">The README states nine illustrative just-intonation ratios, that octave equivalence leaves seven pitch classes, and that the first two triples share relative ratios (1, 9/8, 5/4) while the third is (1, 16/15, 6/5). Recomputed here: ${chk.distinct} distinct ratios, ${chk.pitch_classes} pitch classes; triples ${chk.triples_relative.map((t) => `(${t.join(", ")})`).join(", ")}.</p>
      <div class="chips">${HR.map((r, i) => `<button class="tag" data-pr="${esc(r)}" type="button">${esc(r)} · ${chk.cents[i]}¢</button>`).join("")}</div> ${xbtn(rx)}</section>
      <section class="sect"><h3>Frequency motifs in the corpus</h3><ul class="plain motifs">${mot}</ul>
      <p class="note">Only these two frequencies are named in the corpus. Other frequency motifs from the wider archive are not in it, so they are not shown.</p></section>`;
    wire($("#h-records"));
    $$("#h-records [data-pr]").forEach((b) => (b.onclick = () => { hst.r = b.dataset.pr === "1" ? "1/1" : b.dataset.pr; $("#h-ratio").value = hst.r; harmonia(); }));
    $$("#h-records [data-setf]").forEach((b) => (b.onclick = () => { hst.f = +b.dataset.setf; $("#h-f").value = hst.f; harmonia(); $("#h-f").scrollIntoView({ block: "center" }); }));
  }
  $("#harmonia-body").innerHTML = `<header class="axhead"><p class="eyebrow">Harmonia · interval studio</p><h2>Harmonic order</h2>
    <p class="lede">Choose a fundamental and a ratio. Everything below is arithmetic on those two numbers. No biological, healing or spiritual effect is inferred from any frequency.</p>${ruleHTML}</header>
    <div class="hgrid"><div class="hctl">
      <label for="h-f">Fundamental frequency (Hz)</label><input id="h-f" type="number" min="1" max="20000" step="any" value="${hst.f}" inputmode="decimal">
      <label for="h-ratio">Ratio p/q</label><input id="h-ratio" type="text" value="${hst.r}" autocomplete="off" spellcheck="false">
      <div class="chips" id="h-ratios">${COMMON.map(([r, n]) => `<button class="tag" data-r="${r}" type="button">${r} ${n}</button>`).join("")}</div>
      <p class="note" id="h-msg" role="status"></p>
      <div class="audio"><button class="btn" id="h-play" type="button" aria-pressed="false">Play 3 s</button>
        <label for="h-vol">Volume <span class="valnum" id="h-volv">5%</span></label><input id="h-vol" type="range" min="0" max="25" value="5">
        <p class="note" id="h-audio-msg">${AUDIO_NOTE}</p></div>
    </div><div class="hout"><div class="readout hread" id="h-read"></div>
      <canvas id="h-wave" width="1200" height="320" aria-label="Waveform of the two tones and their sum"></canvas><p class="note" id="h-wave-cap"></p><p class="note" id="h-conv"></p></div></div>
    <div id="h-records"></div>`;
  $("#h-f").addEventListener("input", (e) => { hst.f = +e.target.value; stopAudio(); harmonia(); });
  $("#h-ratio").addEventListener("input", (e) => { hst.r = e.target.value; stopAudio(); harmonia(); });
  $$("#h-ratios button").forEach((b) => (b.onclick = () => { hst.r = b.dataset.r; $("#h-ratio").value = hst.r; stopAudio(); harmonia(); }));
  $("#h-play").onclick = play;
  $("#h-vol").oninput = (e) => { hst.vol = +e.target.value / 100; $("#h-volv").textContent = e.target.value + "%"; if (audio && audio.owner === "harmonia") LUX.tone.setVolume(hst.vol); };
  wire($("#harmonia-body"));
  LUX.views.harmonia = { show() { document.title = "Harmonia · Hermetic Axis · LUX ORDO"; harmonia(); if (!$("#h-records").innerHTML) motifs(); }, hide: stopAudio };
  addEventListener("hashchange", () => { if (location.hash !== "#harmonia") stopAudio(); });

  // ---------------------------------------------------------------- CORRESPONDENTIA
  let lastK = null;
  const excerptsHTML = (r) => r.excerpts.map((c, k) => `<blockquote class="cq">${LUX.quoteHTML(c, r.words.filter((w) => w.excerpt === k).map((w) => [w.start - c.start, w.end - c.start]))}</blockquote>`).join("");
  function renderK(r) {
    const P = (n) => r.passages[n - 1];
    const reading = (x) => `<li>${excerptsHTML(x)}<button class="loc cqloc" data-extract="${esc(x.extract)}">${esc(P(x.n).source_title)} · ${esc(P(x.n).locator)}</button></li>`;
    const card = (t) => `<article class="kcard ${t.status === "silent" ? "abst" : ""}" data-tradition="${esc(t.id)}"><header><h3>${esc(t.label)}</h3>
        <p class="eyebrow">${t.members} entr${t.members === 1 ? "y" : "ies"} · editorial grouping</p></header>
      ${t.lens ? `<details class="hist"><summary>HERMETIC's ${esc(t.label)} lens</summary><p class="note">${esc(t.lens.text)}</p>${xbtn(t.lens.extract)}</details>` : ""}
      ${t.status === "silent" ? `<p class="status">Silent</p><p class="note">${esc(t.silence)}</p>` : `
        ${t.entries.length ? `<h4>Entries that name it</h4><ul class="plain">${t.entries.map((e) => `<li><button class="linkish" data-node="${esc(e.id)}">${esc(e.label)}</button>${e.gloss ? ` <span class="note">${esc(e.gloss)}</span>` : ""}</li>`).join("")}</ul>` : ""}
        ${t.readings.length ? `<h4>Where its sources name it</h4><ul class="clist">${t.readings.map(reading).join("")}</ul>` : ""}`}
      ${t.silence === t.note ? "" : `<p class="note kn">${esc(t.note)}</p>`}</article>`;
    $("#k-out").innerHTML = `
      ${r.boundary ? `<p class="boundary" role="note">${esc(r.boundary)}</p>` : ""}
      ${LUX.frameHTML(r.frame)}
      <div class="kgrid">${r.traditions.map(card).join("")}</div>
      <section class="sect"><h3>Typed links between the traditions</h3>${r.links.length ? `<ul class="olist">${r.links.map((l) => `<li class="${l.editorial ? "editorial" : ""}"><span>${esc(l.text)}</span>
        <span class="chips">${LUX.chip("register", l.register)}${LUX.chip("evidence", l.evidence)}${LUX.chip("canon_standing", l.canon_standing)}${l.genealogy_level ? LUX.chip("genealogy", l.genealogy_level) : ""}</span>
        <span class="note">${l.cites.map((n) => xbtn(P(n).extract)).join(" ")}</span></li>`).join("")}</ul>` : `<p class="note">None touches this symbol.</p>`}</section>
      ${r.project_native.length ? `<section class="sect"><h3>LUX ORDO's own mythology · not a tradition</h3><p class="note">${esc(G.axis.project_native.note)}</p><ul class="clist">${r.project_native.map(reading).join("")}</ul></section>` : ""}
      <section class="sect"><h3>Unresolved</h3><ul class="olist">${r.unresolved.map((u) => `<li><span>${esc(u.text)}</span></li>`).join("")}</ul></section>
      ${r.notes.map((n) => `<p class="note">${esc(n)}</p>`).join("")}
      <div class="row"><button class="btn quiet" id="k-orac" type="button">Ask Oraculum about ${esc(r.symbol)}</button><button class="btn quiet" id="k-choir" type="button">Read it with the Choir</button></div>
      <p class="meta2">${esc(r.engine)}</p>`;
    wire($("#k-out"));
    $("#k-orac").onclick = () => LUX.askOraculum(`What does ${r.symbol} mean?`);
    $("#k-choir").onclick = () => LUX.convene(`What does ${r.symbol} mean?`);
  }
  function runK(s) { $("#k-q").value = s; lastK = K.compare(s); renderK(lastK); try { sessionStorage.setItem("lux-k", s); } catch (e) { /* none */ } }
  $("#correspondentia-body").innerHTML = `<header class="axhead"><p class="eyebrow">Correspondentia · comparative</p><h2>Correspondences</h2>
    <p class="lede">Choose a symbol. Six traditions are read for it through the entries the library already holds: where their sources name it, how the traditions are linked, and where they are silent. Nothing is merged, and no meaning is supplied.</p></header>
    <form id="k-form" class="orac-form" autocomplete="off"><label class="lbl" for="k-q">Symbol</label>
      <div class="orac-row"><input id="k-q" type="search" maxlength="80" placeholder="light"><button class="btn" type="submit">Compare</button></div>
      <div class="chips orac-ex" id="k-ex">${K.SYMBOLS.map((s) => `<button class="tag" type="button">${esc(s)}</button>`).join("")}</div></form>
    <div id="k-out" aria-live="polite"></div>`;
  $$("#k-ex button").forEach((b) => (b.onclick = () => runK(b.textContent)));
  $("#k-form").addEventListener("submit", (e) => { e.preventDefault(); const s = $("#k-q").value.trim(); if (s) runK(s); });
  LUX.views.correspondentia = { show() { document.title = "Correspondentia · Hermetic Axis · LUX ORDO"; if (!lastK) { let s = "wisdom"; try { s = sessionStorage.getItem("lux-k") || s; } catch (e) { /* none */ } runK(s); } } };
})();

/* ---- 80-vault-engine.js ---- */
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

/* ---- 85-sanctuary.js ---- */
/* SANCTUARY · the Interior Cathedral (v0.6). Six chambers over one private vault (80-vault-engine.js).
   The vault lives only in this closure's memory. Nothing here writes to the graph, to browser storage, to the URL or to
   the network; nothing here is passed to ORACULUM, the Choir or Correspondentia. It leaves the page only when the person
   exports it. Everything a person writes is escaped before it touches HTML, or set as plain text. */
(function () {
  "use strict";
  const { G, $, $$, esc } = LUX;
  const SA = G.sanctuary;
  const knows = (type, id) => (type === "passage" ? LUX.extract.has(id) : LUX.node.has(id));
  const V = window.LUX_VAULT({ knows });
  const CH = new Map(SA.chambers.map((c) => [c.id, c]));
  const st = { chamber: "chronicle", editing: null, q: "", draftAssoc: [], confirm: null, pendingImport: null };
  // Drafts are keyed by the editor they belong to and live in this closure only.
  const drafts = new Map(), selection = new Map();
  const fieldIds = ["ent-title", "ent-body", "ent-tags", "ent-stage", "ent-theme"];
  let currentEditor = null, baseline = new Map();
  const entryKey = () => `entry:${st.chamber}:${st.editing || "new"}`;
  const bookmarkKey = (id) => "bookmark:" + id;
  const fields = () => Object.fromEntries(fieldIds.filter((id) => $("#" + id)).map((id) => [id, $("#" + id).value]));
  const entryDraft = () => ({ fields: fields(), associations: st.draftAssoc.map((a) => ({ ...a })) });
  function track(key, value) {
    if (JSON.stringify(value) === baseline.get(key)) drafts.delete(key);
    else drafts.set(key, value);
  }
  function capture() {
    if (currentEditor) track(currentEditor, entryDraft());
    $$("[data-bmnote]", $("#sanct-chamber")).forEach((t) => track(bookmarkKey(t.dataset.bmnote), t.value));
  }
  function bindDrafts(c) {
    baseline = new Map();
    currentEditor = c.kind ? entryKey() : null;
    if (currentEditor) {
      baseline.set(currentEditor, JSON.stringify(entryDraft()));
      const saved = drafts.get(currentEditor);
      if (saved) {
        for (const [id, value] of Object.entries(saved.fields)) $("#" + id).value = value;
        st.draftAssoc = saved.associations.map((a) => ({ ...a }));
      }
    }
    $$("[data-bmnote]").forEach((t) => {
      const key = bookmarkKey(t.dataset.bmnote);
      baseline.set(key, JSON.stringify(t.value));
      if (drafts.has(key)) t.value = drafts.get(key);
    });
  }
  function resetDrafts() {
    drafts.clear(); selection.clear(); st.editing = null; st.draftAssoc = []; st.draftAssocFor = null;
  }
  const day = (iso) => iso.slice(0, 10);
  const when = (iso) => iso.slice(0, 16).replace("T", " ") + " UTC";
  const xbtn = (xid) => { const x = LUX.extract.get(xid); return x ? `<button class="loc" data-extract="${esc(xid)}">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</button>` : ""; };
  const nodeBtn = (id) => (LUX.node.has(id) ? `<button class="tag" data-node="${esc(id)}">${esc(LUX.node.get(id).label)}</button>` : "");
  const wire = (root) => {
    $$("[data-extract]", root).forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
    $$("[data-node]", root).forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
  };
  const say = (msg) => { const t = $("#vault-msg"); if (t) t.textContent = msg; };

  // ---------------------------------------------------------------- frame: header, vault bar, chamber switcher
  $("#sanctuary-body").innerHTML = `
    <header class="axhead"><p class="eyebrow">Sphere II · Interior Cathedral</p><h2>Sanctuary</h2>
      <p class="lede">A private place to reflect on what you read here. The Sacred Library is shared knowledge; what you write in the Sanctuary is yours, and it stays apart from the library.</p></header>
    <section class="vaultbar" aria-label="Your private vault">
      <div class="vstat"><b id="vault-status" role="status" aria-live="polite"></b>
        <details class="privacy" id="vault-privacy"><summary>Where your writing goes</summary>
          <p>${esc(SA.privacy.statement)}</p><p><b>${esc(SA.privacy.export)}</b></p><p>${esc(SA.privacy.deletion)}</p></details></div>
      <div class="row vbtns">
        <button class="btn" type="button" id="vault-export">Export vault</button>
        <button class="btn quiet" type="button" id="vault-import-btn">Import vault</button>
        <input type="file" id="vault-file" accept="application/json,.json" hidden>
        <button class="btn quiet" type="button" id="vault-text-btn">Copy or paste as text</button>
        <button class="btn quiet" type="button" id="vault-clear">Clear vault</button>
      </div>
      <button class="btn quiet" type="button" id="vault-confirm-file" hidden>Confirm I have the downloaded file</button>
      <p class="note" id="vault-msg" role="status" aria-live="polite"></p>
      <div id="vault-dialog"></div>
    </section>
    <nav class="sanctnav" aria-label="Sanctuary chambers"><div class="chambers">${SA.chambers.map((c) =>
      `<a href="#sanctuary/${esc(c.id)}" data-chamber="${esc(c.id)}"><b>${esc(c.label)}</b><small>${esc(c.sub)}</small></a>`).join("")}</div></nav>
    <div id="sanct-chamber"></div>
    <div id="quiet" hidden></div>`;

  function status() {
    const b = V.listBookmarks().length, n = V.size - b;
    $("#vault-status").textContent = `In this page's memory only · ${n} ${n === 1 ? "entry" : "entries"} · ${b} ${b === 1 ? "bookmark" : "bookmarks"}${V.dirty ? " · backup unconfirmed" : ""}`;
    $("#vault-status").classList.toggle("dirty", V.dirty);
  }
  // leaving with unexported writing: the browser asks first. Nothing is saved on the way out.
  addEventListener("beforeunload", (e) => { capture(); if (V.dirty || drafts.size) { e.preventDefault(); e.returnValue = ""; } });

  // ---------------------------------------------------------------- export and import
  const fileName = () => `lux-ordo-sanctuary-${day(new Date().toISOString())}.json`;
  $("#vault-export").onclick = () => {
    if (!V.size) { say("The vault is empty. There is nothing to export."); return; }
    if (!LUX.canSave) { textDialog(); return; }
    const confirm = $("#vault-confirm-file");
    confirm.hidden = true;
    try {
      const at = new Date().toISOString();
      const text = V.exportText(at);
      LUX.saveFile(fileName(), text);
      capture();
      say(`Download requested for ${fileName()}. ${SA.privacy.export}${drafts.size ? " Unsubmitted drafts are excluded." : ""}`);
      confirm.hidden = false;
      confirm.onclick = () => {
        if (V.exportText(at) !== text) {
          say("The vault changed after this download request. Export again to back up the current vault.");
        } else {
          V.markSaved(); status(); capture();
          say("You confirmed the downloaded file." + (drafts.size ? " Unsubmitted drafts are still only in this page." : ""));
        }
        confirm.hidden = true;
        confirm.onclick = null;
      };
    } catch {
      say("The download could not be initiated. You can copy the vault as text.");
    }
  };
  function clearFileConfirmation() {
    $("#vault-confirm-file").hidden = true;
    $("#vault-confirm-file").onclick = null;
  }
  $("#vault-import-btn").onclick = () => $("#vault-file").click();
  $("#vault-file").onchange = (e) => {
    const f = e.target.files && e.target.files[0]; e.target.value = "";
    if (!f) return;
    if (f.size > V.LIMITS.file_bytes) { importResult({ ok: false, error: `The file is larger than ${V.LIMITS.file_bytes / 1024 / 1024} MB.` }); return; }
    const r = new FileReader();
    r.onload = () => importResult(V.parse(String(r.result)));
    r.onerror = () => importResult({ ok: false, error: "The file could not be read." });
    r.readAsText(f);
  };
  function importResult(res) {
    const box = $("#vault-dialog");
    if (!res.ok) { st.pendingImport = null; box.innerHTML = `<div class="vdlg bad" role="alert"><p><b>Not imported.</b> ${esc(res.error)}</p><p class="note">Your current vault is unchanged.</p><button class="btn quiet" type="button" data-vclose>Close</button></div>`; wireDlg(); return; }
    st.pendingImport = res;

    box.innerHTML = `<div class="vdlg" role="dialog" aria-label="Import vault">
      <p><b>${res.entries.length} ${res.entries.length === 1 ? "entry" : "entries"} and ${res.bookmarks.length} ${res.bookmarks.length === 1 ? "bookmark" : "bookmarks"} can be imported.</b></p>
      ${res.rejected.length ? `<p>${res.rejected.length} ${res.rejected.length === 1 ? "record was" : "records were"} rejected and will not be imported:</p>
        <ul class="rej">${res.rejected.slice(0, 20).map((r) => `<li>${esc(r.kind)} ${r.index + 1}: ${esc(r.reason)}</li>`).join("")}${res.rejected.length > 20 ? `<li>… and ${res.rejected.length - 20} more</li>` : ""}</ul>` : ""}
      ${res.warnings.length ? `<ul class="warn">${res.warnings.slice(0, 20).map((w) => `<li>${esc(w)}</li>`).join("")}</ul>` : ""}
      <p class="note">Importing replaces the current vault and discards all unsubmitted drafts.</p>
      <div class="row"><button class="btn" type="button" id="vault-import-go">Replace and import</button><button class="btn quiet" type="button" data-vclose>Cancel</button></div></div>`;
    $("#vault-import-go").onclick = () => {
      const n = V.load(st.pendingImport); st.pendingImport = null; resetDrafts(); clearFileConfirmation();
      box.innerHTML = ""; status(); render(false); say(`Imported ${n.entries} entries and ${n.bookmarks} bookmarks into this page's memory.`);
    };
    wireDlg();
  }
  function textDialog() {
    capture();
    const box = $("#vault-dialog");
    box.innerHTML = `<div class="vdlg" role="dialog" aria-label="Vault as text">
      <p class="note">${esc(SA.privacy.export)} Anywhere you paste it can read it. Unsubmitted drafts are excluded.</p>
      <label class="lbl" for="vault-text">Vault as JSON</label>
      <textarea id="vault-text" class="json" spellcheck="false"></textarea>
      <div class="row"><button class="btn quiet" type="button" id="vault-copy">Copy</button>
        <button class="btn quiet" type="button" id="vault-paste-go">Import the text above</button>
        <button class="btn quiet" type="button" data-vclose>Close</button></div></div>`;
    const ta = $("#vault-text"); ta.value = V.size ? V.exportText() : "";
    $("#vault-copy").onclick = () => {
      const ok = () => say("Copied. The copy is not encrypted.");
      const fb = () => { ta.focus(); ta.select(); say("Selected. Press Ctrl+C or ⌘C to copy."); };
      try { navigator.clipboard.writeText(ta.value).then(ok, fb); } catch (e) { fb(); }
    };
    $("#vault-paste-go").onclick = () => importResult(V.parse(ta.value));
    wireDlg();
  }
  const wireDlg = () => $$("#vault-dialog [data-vclose]").forEach((b) => (b.onclick = () => { $("#vault-dialog").innerHTML = ""; st.pendingImport = null; }));
  $("#vault-text-btn").onclick = textDialog;
  $("#vault-clear").onclick = () => {
    const box = $("#vault-dialog");
    capture();
    if (!V.size && !drafts.size) { say("The vault is already empty."); return; }
    box.innerHTML = `<div class="vdlg" role="alertdialog" aria-label="Clear vault"><p><b>Clear everything in the Sanctuary?</b> ${V.dirty ? "Your current backup is unconfirmed. " : ""}This discards all unsubmitted drafts. Files you exported earlier are not affected.</p>
      <div class="row"><button class="btn danger" type="button" id="vault-clear-go">Clear</button><button class="btn quiet" type="button" data-vclose>Keep</button></div></div>`;
    $("#vault-clear-go").onclick = () => { V.clear(); resetDrafts(); clearFileConfirmation(); box.innerHTML = ""; status(); render(false); say("Cleared from this page's memory."); };
    wireDlg();
  };

  // ---------------------------------------------------------------- chamber header: what it is, and what in the library describes it
  function head(c) {
    return `<header class="chead"><h3>${esc(c.label)}</h3><p>${esc(c.about)}</p>
      <p class="srcs"><span class="lbl">In the library</span> ${c.nodes.map(nodeBtn).join(" ")} ${c.extracts.map(xbtn).join(" ")}</p></header>`;
  }
  const prompt = (text) => `<p class="prompt"><span class="ed">${esc(SA.prompts_label)}</span>${esc(text)}</p>`;

  // ---------------------------------------------------------------- entry chambers: chronicle, dreams, the Great Work, PENIEL
  function entryChamber(c) {
    const kind = c.kind, cur = st.editing ? V.get(st.editing) : null;
    if (cur && cur.kind !== kind) st.editing = null;
    const e = st.editing ? cur : null;
    let extra = "", above = "";
    if (kind === "work") {
      above = `<div class="stages">${SA.great_work.map((s) => {
        const x = LUX.extract.get(s.extract);
        return `<article class="stage" data-stage="${esc(s.id)}"><h4>${esc(x.text.split(/\s+—\s+/)[0])}</h4>
          <p class="names"><span>${esc(s.proposal_label)} <small>proposal</small></span>${s.brief_label !== s.proposal_label ? `<span>${esc(s.brief_label)} <small>v0.6 brief</small></span>` : ""}</p>
          ${prompt(s.prompt)}<p>${xbtn(s.extract)}</p><button class="btn quiet" type="button" data-usestage="${esc(s.id)}">Write with this theme</button></article>`; }).join("")}</div>
        <p class="note">${esc(SA.great_work_note)} The themes are shown in the proposal's order; you may use any, in any order, or none.</p>`;
      extra = `<label class="lbl" for="ent-stage">Theme (optional)</label><select id="ent-stage"><option value="">No theme</option>${SA.great_work.map((s) =>
        `<option value="${esc(s.id)}" ${e && e.stage === s.id ? "selected" : ""}>${esc(s.id[0].toUpperCase() + s.id.slice(1))}</option>`).join("")}</select>`;
    }
    if (kind === "peniel") {
      const gates = LUX.extract.get("sym:readme:6");
      above = `<div class="stages">${SA.peniel.map((t) => `<article class="stage" data-theme="${esc(t.id)}"><h4>${esc(t.label)}</h4>${prompt(t.prompt)}
          <div class="row"><button class="btn quiet" type="button" data-usetheme="${esc(t.id)}">Write about this</button>
          <button class="btn quiet" type="button" data-choir="${esc(t.id)}">Read “${esc(t.id)}” through the Choir</button></div></article>`).join("")}</div>
        <p class="note">The Choir button sends only the word, never your writing.</p>
        <details class="gates"><summary>The six gates, in the README's own words</summary><blockquote class="q">${esc(gates.text)}</blockquote><p>${xbtn("sym:readme:6")}</p><p class="note">${esc(SA.peniel_note)}</p></details>`;
      extra = `<label class="lbl" for="ent-theme">Theme (optional)</label><select id="ent-theme"><option value="">No theme</option>${SA.peniel.map((t) =>
        `<option value="${esc(t.id)}" ${e && e.theme === t.id ? "selected" : ""}>${esc(t.label)}</option>`).join("")}</select>`;
    }
    if (kind === "dream") {
      if (e && !st.draftAssocFor) { st.draftAssoc = e.associations.map((a) => ({ ...a })); st.draftAssocFor = e.id; }
      extra = `<fieldset class="assoc"><legend>Symbols you associate with this dream</legend>
        <p class="note">You choose these. Nothing reads your dream or suggests a meaning; the library entry keeps its own meaning and standing.</p>
        <div id="assoc-list"></div>
        <label class="lbl" for="assoc-q">Find a library entry by name</label><input id="assoc-q" type="search" maxlength="60" autocomplete="off" placeholder="serpent, Sophia, water">
        <div id="assoc-results" class="chips"></div></fieldset>`;
    }
    return `${head(c)}${above}
      <div class="egrid">
        <form id="ent-form" class="eform" autocomplete="off" aria-label="${e ? "Edit entry" : "New entry"}">
          <p class="eyebrow">${e ? `Editing · written ${esc(when(e.created))}${e.updated !== e.created ? ` · changed ${esc(when(e.updated))}` : ""}` : "New entry"}</p>
          <label class="lbl" for="ent-title">Title</label><input id="ent-title" maxlength="${V.LIMITS.title}">
          <label class="lbl" for="ent-body">${kind === "dream" ? "The dream" : "Your writing"}</label><textarea id="ent-body" rows="9" maxlength="${V.LIMITS.body}"></textarea>
          <label class="lbl" for="ent-tags">Tags <small>(comma-separated, optional)</small></label><input id="ent-tags" maxlength="400">
          ${extra}
          <div class="row"><button class="btn" type="submit" id="ent-save">${e ? "Save changes" : "Save entry"}</button>
            ${e ? `<button class="btn quiet" type="button" id="ent-new">New entry</button><button class="btn quiet danger" type="button" id="ent-delete">Delete</button>` : ""}</div>
          <p class="note" id="ent-msg" role="status" aria-live="polite"></p>
        </form>
        <section class="elist" aria-label="${esc(c.label)} entries">
          <label class="lbl" for="ent-q">Search your ${kind === "dream" ? "dreams" : "entries"} here</label>
          <input id="ent-q" type="search" maxlength="${V.LIMITS.query}" autocomplete="off">
          <div id="ent-list">${listHTML(kind)}</div>
        </section>
      </div>`;
  }
  // the list redraws on its own, so searching never disturbs an unsaved draft in the form
  function listHTML(kind) {
    const items = V.search(st.q, kind), all = V.list(kind).length;
    return `<p class="note" id="ent-count">${items.length} of ${all}</p>
      <ul class="ents">${items.slice().reverse().map((r) => `<li><button type="button" class="ent ${r.id === st.editing ? "sel" : ""}" data-ent="${esc(r.id)}">
        <b>${esc(r.title || r.body.split("\n")[0].slice(0, 80) || "Untitled")}</b>
        <small>${esc(day(r.created))}${r.stage ? " · " + esc(r.stage) : ""}${r.theme ? " · " + esc(r.theme) : ""}${r.associations && r.associations.length ? ` · ${r.associations.length} symbol${r.associations.length > 1 ? "s" : ""}` : ""}${r.tags.length ? " · " + esc(r.tags.join(", ")) : ""}</small>
        ${r.body ? `<span class="pv">${esc(r.body.slice(0, 160))}${r.body.length > 160 ? "…" : ""}</span>` : ""}</button></li>`).join("") || `<li class="empty">${all ? "Nothing matches." : "Nothing written here yet."}</li>`}</ul>`;
  }
  function wireList() {
    $$("[data-ent]").forEach((b) => (b.onclick = () => { st.editing = b.dataset.ent; st.draftAssocFor = null; st.draftAssoc = []; render(); $("#ent-title").focus(); }));
  }
  function wireEntry(c) {
    const kind = c.kind, e = st.editing ? V.get(st.editing) : null;
    $("#ent-title").value = e ? e.title : ""; $("#ent-body").value = e ? e.body : ""; $("#ent-tags").value = e ? e.tags.join(", ") : "";
    $("#ent-q").value = st.q;
    $("#ent-q").oninput = (ev) => {
      st.q = ev.target.value;
      try { $("#ent-list").innerHTML = listHTML(kind); } catch (e) { $("#ent-list").innerHTML = `<p class="note">${esc(e.message)}</p>`; }
      wireList();
    };
    wireList();
    $$("[data-usestage]").forEach((b) => (b.onclick = () => { $("#ent-stage").value = b.dataset.usestage; $("#ent-body").placeholder = SA.great_work.find((s) => s.id === b.dataset.usestage).prompt; $("#ent-body").focus(); }));
    $$("[data-usetheme]").forEach((b) => (b.onclick = () => { $("#ent-theme").value = b.dataset.usetheme; $("#ent-body").placeholder = SA.peniel.find((t) => t.id === b.dataset.usetheme).prompt; $("#ent-body").focus(); }));
    $$("[data-choir]").forEach((b) => (b.onclick = () => LUX.convene(`What does ${b.dataset.choir} ask of us?`)));
    bindDrafts(c);
    if (kind === "dream") wireAssoc();
    $("#ent-form").onsubmit = (ev) => {
      ev.preventDefault();
      const f = { title: $("#ent-title").value.trim(), body: $("#ent-body").value, tags: $("#ent-tags").value.split(",").map((t) => t.trim()).filter(Boolean) };
      if (kind === "work") f.stage = $("#ent-stage").value || null;
      if (kind === "peniel") f.theme = $("#ent-theme").value || null;
      if (kind === "dream") f.associations = st.draftAssoc.map((a) => ({ node: a.node, note: a.note || "" }));
      try {
        const r = st.editing ? V.update(st.editing, f) : V.create(kind, f);
        drafts.delete(currentEditor); st.editing = r.id; st.draftAssocFor = null; status(); render(false); $("#ent-msg").textContent = "Saved in this page's memory. Export the vault to keep it.";
      } catch (err) { $("#ent-msg").textContent = "Not saved: " + err.message + "."; }
    };
    if ($("#ent-new")) $("#ent-new").onclick = () => { st.editing = null; st.draftAssocFor = null; st.draftAssoc = []; render(); $("#ent-title").focus(); };
    if ($("#ent-delete")) $("#ent-delete").onclick = () => {
      const row = $("#ent-delete").parentElement;
      row.innerHTML = `<span class="confirm" role="alert">Delete this entry and its unsubmitted draft? This cannot be undone here.</span>
        <button class="btn danger" type="button" id="ent-delete-go">Delete</button><button class="btn quiet" type="button" id="ent-delete-no">Keep</button>`;
      $("#ent-delete-go").onclick = () => { V.remove(st.editing); drafts.delete(currentEditor); st.editing = null; st.draftAssocFor = null; st.draftAssoc = []; status(); render(false); $("#ent-msg").textContent = "Deleted from this page's memory. Copies you exported earlier are not affected."; };
      $("#ent-delete-no").onclick = () => render();
      $("#ent-delete-go").focus();
    };
  }
  // dream associations: the person searches, the person picks; the engine never proposes one
  function wireAssoc() {
    const list = () => {
      $("#assoc-list").innerHTML = st.draftAssoc.length ? `<ul class="alist">${st.draftAssoc.map((a, i) => {
        const n = LUX.node.get(a.node);
        return `<li><div>${n ? `<button class="tag" type="button" data-node="${esc(a.node)}">${esc(n.label)}</button> ${LUX.chip("register", n.register)}${LUX.chip("canon_standing", n.canon_standing)}` : `<span class="tag missing">${esc(a.node)}</span> <span class="note">not in this library version</span>`}</div>
          <label class="lbl" for="assoc-note-${i}">Your note</label><input id="assoc-note-${i}" data-anote="${i}" maxlength="${V.LIMITS.note}">
          <button class="btn quiet" type="button" data-adel="${i}">Remove</button></li>`; }).join("")}</ul>` : `<p class="empty">No symbols associated.</p>`;
      $$("[data-anote]").forEach((inp) => { inp.value = st.draftAssoc[+inp.dataset.anote].note || ""; inp.oninput = () => (st.draftAssoc[+inp.dataset.anote].note = inp.value); });
      $$("[data-adel]").forEach((b) => (b.onclick = () => { st.draftAssoc.splice(+b.dataset.adel, 1); list(); }));
      wire($("#assoc-list"));
    };
    list();
    $("#assoc-q").oninput = (ev) => {
      const q = LUX.oraculum.fold(ev.target.value.trim());
      const hits = q.length < 2 ? [] : G.nodes.filter((n) => LUX.oraculum.fold(n.label).includes(q) && !st.draftAssoc.some((a) => a.node === n.id)).slice(0, 8);
      $("#assoc-results").innerHTML = hits.map((n) => `<button class="tag" type="button" data-aadd="${esc(n.id)}">+ ${esc(n.label)}</button>`).join("") || (q.length >= 2 ? `<span class="empty">No library entry has that name.</span>` : "");
      $$("[data-aadd]").forEach((b) => (b.onclick = () => {
        if (st.draftAssoc.length >= V.LIMITS.associations) return;
        st.draftAssoc.push({ node: b.dataset.aadd, note: "" }); $("#assoc-q").value = ""; $("#assoc-results").innerHTML = ""; list(); $("#assoc-q").focus();
      }));
    };
  }

  // ---------------------------------------------------------------- Contemplative Library: bookmarks over passages and entries
  function refHTML(ref) {
    if (ref.type === "passage") {
      const x = LUX.extract.get(ref.id);
      if (!x) return `<p class="missing">Passage ${esc(ref.id)} is not in this library version.</p>`;
      return `<p class="eyebrow">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</p><blockquote class="q">${esc(x.text.length > 700 ? x.text.slice(0, 700) : x.text)}</blockquote>${x.text.length > 700 ? `<p class="note">Shortened here; the full passage opens below.</p>` : ""}<p>${xbtn(ref.id)}</p>`;
    }
    const n = LUX.node.get(ref.id);
    if (!n) return `<p class="missing">Entry ${esc(ref.id)} is not in this library version.</p>`;
    return `<p class="eyebrow">Library entry</p><p><b>${esc(n.label)}</b> ${LUX.chip("register", n.register)}${LUX.chip("canon_standing", n.canon_standing)}</p>${n.gloss ? `<p>${esc(n.gloss)}</p>` : ""}<p>${nodeBtn(ref.id)}</p>`;
  }
  function libraryChamber(c) {
    const bms = V.listBookmarks();
    return `${head(c)}
      <section class="clsearch"><label class="lbl" for="cl-q">Find a passage or entry to keep</label>
        <input id="cl-q" type="search" maxlength="120" autocomplete="off" placeholder="silence, reconciliation, Sophia"><div id="cl-results"></div></section>
      <section aria-label="Your bookmarks"><h4 class="sub">Kept · ${bms.length}</h4>
      <ul class="bms">${bms.slice().reverse().map((b) => `<li class="bm" data-bm="${esc(b.id)}">${refHTML(b.ref)}
        <div class="mine"><label class="lbl" for="bm-note-${esc(b.id)}">Your note <small>(yours, kept apart from the source)</small></label>
          <textarea id="bm-note-${esc(b.id)}" rows="3" maxlength="${V.LIMITS.note}" data-bmnote="${esc(b.id)}"></textarea>
          <div class="row"><button class="btn quiet" type="button" data-bmsave="${esc(b.id)}">Save note</button>
            ${b.ref.type === "passage" && LUX.extract.has(b.ref.id) ? `<button class="btn quiet" type="button" data-quiet="${esc(b.ref.id)}">Read in the Quiet Room</button>` : ""}
            <button class="btn quiet danger" type="button" data-bmdel="${esc(b.id)}">Remove</button></div></div></li>`).join("") || `<li class="empty">Nothing kept yet. Keep passages from here, from any library entry, or from any passage you open.</li>`}</ul></section>`;
  }
  function wireLibrary() {
    const bms = new Map(V.listBookmarks().map((b) => [b.id, b]));
    $$("[data-bmnote]").forEach((t) => (t.value = bms.get(t.dataset.bmnote).note));
    bindDrafts(CH.get("library"));
    $$("[data-bmsave]").forEach((b) => (b.onclick = () => { try { const key = bookmarkKey(b.dataset.bmsave);
      const value = $(`#bm-note-${CSS.escape(b.dataset.bmsave)}`).value;
      V.annotate(b.dataset.bmsave, value); drafts.delete(key); baseline.set(key, JSON.stringify(value)); status(); say("Note saved in this page's memory."); } catch (e) { say("Not saved: " + e.message + "."); } }));
    $$("[data-bmdel]").forEach((b) => (b.onclick = () => {
      const row = b.parentElement, id = b.dataset.bmdel;
      row.innerHTML = `<span class="confirm" role="alert">Remove this bookmark, its note and any unsubmitted changes?</span><button class="btn danger" type="button" data-bmdelgo>Remove</button><button class="btn quiet" type="button" data-bmdelno>Keep</button>`;
      $("[data-bmdelgo]", row).onclick = () => { capture(); V.unbookmark(id); drafts.delete(bookmarkKey(id)); status(); render(false); say("Removed from this page's memory."); };
      $("[data-bmdelno]", row).onclick = () => render();
    }));
    $$("[data-quiet]").forEach((b) => (b.onclick = () => openQuiet(b.dataset.quiet)));
    $("#cl-q").oninput = (ev) => {
      const q = ev.target.value.trim(), host = $("#cl-results");
      if (q.length < 2) { host.innerHTML = ""; return; }
      const kept = new Set(V.listBookmarks().map((b) => `${b.ref.type}:${b.ref.id}`));
      const fq = LUX.oraculum.fold(q);
      const nodes = G.nodes.filter((n) => LUX.oraculum.fold(n.label).includes(fq)).slice(0, 5);
      const xs = LUX.oraculum.searchPassages(q, 6).map((r) => LUX.extract.get(r.id)).filter(Boolean);
      host.innerHTML = `<ul class="hits">${nodes.map((n) => `<li><span><b>${esc(n.label)}</b> <small>library entry</small></span>${kept.has("entry:" + n.id) ? `<span class="note">kept</span>` : `<button class="btn quiet" type="button" data-keep="entry" data-id="${esc(n.id)}">Keep</button>`}</li>`).join("")}
        ${xs.map((x) => `<li><span><b>${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</b><small>${esc(x.text.slice(0, 140))}${x.text.length > 140 ? "…" : ""}</small></span>${kept.has("passage:" + x.id) ? `<span class="note">kept</span>` : `<button class="btn quiet" type="button" data-keep="passage" data-id="${esc(x.id)}">Keep</button>`}</li>`).join("")}</ul>
        ${nodes.length + xs.length ? "" : `<p class="empty">Nothing in the library matches.</p>`}`;
      $$("[data-keep]", host).forEach((b) => (b.onclick = () => { keep(b.dataset.keep, b.dataset.id); render(); $("#cl-q").value = q; $("#cl-q").dispatchEvent(new Event("input")); }));
    };
  }
  function keep(type, id) {
    if (V.listBookmarks().some((b) => b.ref.type === type && b.ref.id === id)) { say("Already kept."); return false; }
    try { V.addBookmark(type, id, ""); status(); say("Kept in your Contemplative Library, in this page's memory."); return true; }
    catch (e) { say("Not kept: " + e.message + "."); return false; }
  }

  // ---------------------------------------------------------------- Quiet Room: one passage, and an optional tone the person starts
  const quiet = { vol: LUX.tone.LIMITS.DEFAULT_VOL, f: 128, r: "3/2", secs: 30, xid: null };
  function quietChamber(c) {
    const own = V.listBookmarks().filter((b) => b.ref.type === "passage" && LUX.extract.has(b.ref.id));
    const offered = [...new Set([...own.map((b) => b.ref.id), ...c.extracts, "sym:readme:6"])];
    return `${head(c)}<section class="qpick" aria-label="Choose a passage"><h4 class="sub">Choose a passage</h4>
      <ul class="hits">${offered.map((xid) => { const x = LUX.extract.get(xid); return `<li><span><b>${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</b><small>${esc(x.text.slice(0, 140))}${x.text.length > 140 ? "…" : ""}</small></span>
        <button class="btn quiet" type="button" data-quiet="${esc(xid)}">Enter</button></li>`; }).join("")}</ul>
      <p class="note">${own.length ? "Your kept passages come first." : "Passages you keep in the Contemplative Library appear here too."}</p></section>`;
  }
  let quietReturn = null;
  function openQuiet(xid) {
    const x = LUX.extract.get(xid); if (!x) return;
    quiet.xid = xid; quietReturn = document.activeElement;
    const box = $("#quiet"); box.hidden = false; document.body.classList.add("quiet-on");
    box.innerHTML = `<div class="qroom" role="dialog" aria-modal="true" aria-labelledby="q-loc">
      <div class="qtext"><p class="eyebrow" id="q-loc">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</p><pre class="qpass">${esc(x.display || x.text)}</pre></div>
      <div class="qctl">
        <details><summary>Tone (optional)</summary>
          <div class="qtone"><label for="q-f">Fundamental Hz</label><input id="q-f" type="number" min="20" max="2000" step="1" value="${quiet.f}">
          <label for="q-r">Ratio</label><select id="q-r">${["1/1", "3/2", "4/3", "5/4", "2/1"].map((r) => `<option ${r === quiet.r ? "selected" : ""}>${r}</option>`).join("")}</select>
          <label for="q-secs">Length</label><select id="q-secs">${[10, 30, 60].map((s) => `<option value="${s}" ${s === quiet.secs ? "selected" : ""}>${s} s</option>`).join("")}</select>
          <label for="q-vol">Volume <span id="q-volv">${Math.round(quiet.vol * 100)}%</span></label><input id="q-vol" type="range" min="0" max="${LUX.tone.LIMITS.MAX_VOL * 100}" value="${Math.round(quiet.vol * 100)}">
          <button class="btn quiet" type="button" id="q-play" aria-pressed="false">Play</button></div>
          <p class="note" id="q-msg">Plays only when you press Play: sine tones, quiet by default, at most ${LUX.tone.LIMITS.MAX_VOL * 100}% volume and 60 seconds. It stops when you leave. No effect on body or mind is claimed.</p></details>
        <button class="btn" type="button" id="q-close">Leave the Quiet Room</button></div></div>`;
    const resetQ = () => { const b = $("#q-play"); if (b) { b.textContent = "Play"; b.setAttribute("aria-pressed", "false"); } };
    $("#q-play").onclick = () => {
      if ($("#q-play").getAttribute("aria-pressed") === "true") { LUX.tone.stop(); return; }
      quiet.f = +$("#q-f").value; quiet.r = $("#q-r").value; quiet.secs = +$("#q-secs").value;
      let iv; try { iv = LUX.axis.M.interval(quiet.f, quiet.r); } catch (e) { $("#q-msg").textContent = "Nothing to play: " + e.message; return; }
      const freqs = quiet.r === "1/1" ? [iv.f1] : [iv.f1, iv.f2];
      const err = LUX.tone.start({ freqs, seconds: quiet.secs, vol: quiet.vol, onstop: resetQ });
      if (err) { $("#q-msg").textContent = err; return; }
      $("#q-play").textContent = "Stop"; $("#q-play").setAttribute("aria-pressed", "true");
    };
    $("#q-vol").oninput = (e) => { quiet.vol = +e.target.value / 100; $("#q-volv").textContent = e.target.value + "%"; LUX.tone.setVolume(quiet.vol); };
    $("#q-close").onclick = closeQuiet;
    $("#q-close").focus();
  }
  function closeQuiet() {
    const box = $("#quiet"); if (box.hidden) return;
    LUX.tone.stop(); box.hidden = true; box.innerHTML = ""; document.body.classList.remove("quiet-on");
    if (quietReturn && quietReturn.isConnected && quietReturn.focus) quietReturn.focus();
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("#quiet").hidden) closeQuiet(); });

  // ---------------------------------------------------------------- render and routing
  function render(preserve = true) {
    if (preserve) capture();
    selection.set(st.chamber, st.editing);
    st.draftAssocFor = null; st.draftAssoc = [];
    currentEditor = null;
    const c = CH.get(st.chamber);
    $$(".sanctnav a").forEach((a) => (a.dataset.chamber === st.chamber ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
    const host = $("#sanct-chamber");
    host.dataset.chamber = c.id;
    host.innerHTML = c.kind ? entryChamber(c) : c.id === "library" ? libraryChamber(c) : quietChamber(c);
    wire(host);
    if (c.kind) wireEntry(c); else if (c.id === "library") wireLibrary(); else $$("[data-quiet]", host).forEach((b) => (b.onclick = () => openQuiet(b.dataset.quiet)));
  }
  LUX.views.sanctuary = {
    show(_, sub) {
      const next = CH.has(sub) ? sub : st.chamber;
      if (next !== st.chamber) { st.chamber = next; st.q = ""; st.editing = selection.get(next) || null; }
      document.title = `${CH.get(st.chamber).label} · Sanctuary · LUX ORDO`;
      status(); render();
    },
    hide() { closeQuiet(); LUX.tone.stop(); },
  };
  // the only way in from elsewhere: keep a library entry or passage (an identifier, never text)
  LUX.sanctuary = { keep: (type, id) => keep(type, id), get dirty() { return V.dirty; } };
  status();
})();

/* ---- 86-atlantis-engine.js ---- */
/* ATLANTIS PRIME · Editorial fiction and deterministic rules. No graph or vault dependency. */
(function (root, build) {
  if (typeof module === "object" && module.exports) module.exports = build();
  else root.LUX_ATLANTIS = build();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  const provenance = "Editorial fiction · v0.7";
  const mirrors = [
    { name: "Atlantis", domain: "Memory", virtue: "Knowledge can outlast its keepers.", shadow: "The archive can claim ownership of memory and make correction impossible." },
    { name: "Lemuria", domain: "Life", virtue: "Reciprocal care can sustain a community.", shadow: "Harmony can become compulsory, and care can become dependency." },
    { name: "Tartaria", domain: "Form", virtue: "Shared rules make obligations intelligible.", shadow: "A rigid order can prevent the revisions that would keep it alive." },
    { name: "The Unfilled Fourth", domain: "Unresolved", open: true },
  ];
  const scenarios = [
    {
      id: "mnemosyne", name: "MNEMOSYNE", theme: "Memory", title: "The flood ledger",
      premise: "In Atlantis, the public ledger credits the old council with opening the floodgates. A salvaged witness roll credits the harbor crews. The date of the annual commemoration is approaching.",
      query: "What does the text say about the Akashic Indexer?",
      initial: { "Archive access": "One public ledger", "Public record": "Council account in force" },
      steps: [
        {
          prompt: "Where should the conflicting roll be held?",
          assumption: "Publication widens scrutiny and exposes witnesses. Restricted access protects witnesses and limits independent review. Neither settles which testimony is accurate.",
          choices: [
            { id: "publish", label: "Publish both accounts", effect: { "Archive access": "Both accounts public" }, consequence: "Harbor crews can challenge the official account in public. Witnesses whose names appear on the roll lose anonymity." },
            { id: "protect", label: "Seal the names, share the dispute", effect: { "Archive access": "Accounts public with names withheld" }, consequence: "The public can assess the competing claims. Reviewers cannot independently interview the unnamed witnesses." },
          ],
        },
        {
          prompt: "What should the commemoration say?",
          assumption: "A provisional wording can guide a ceremony without adjudicating the archive. Deferring the wording leaves each ward to commemorate on its own.",
          choices: [
            { id: "revise", label: "Adopt a provisional wording", effect: { "Public record": "Joint credit, explicitly provisional" }, consequence: "The ceremony recognizes both groups. Descendants who want an official finding must still petition for one.", ending: "A revisable record" },
            { id: "defer", label: "Leave the account unresolved", effect: { "Public record": "Common wording deferred" }, consequence: "The wards mark the flood separately. A future assembly can revisit the wording with new testimony.", ending: "An open archive" },
          ],
        },
      ],
    },
    {
      id: "thanatos", name: "THANATOS", theme: "Mortality", title: "The sheltered crossing",
      premise: "A fictional Lemurian crossing guild can move everyone away from a failing platform. Its safest plan would place the whole harbor under a strict common timetable, including where families can live and when they can travel.",
      query: "What does protection require of a community?",
      initial: { "Crossing access": "Emergency plan pending", "Emergency authority": "Expires at the next assembly" },
      steps: [
        {
          prompt: "How should the guild allocate protected crossings?",
          assumption: "The central plan has capacity for everyone if schedules are binding. A voluntary plan preserves choice and leaves independent travelers exposed to uncertainty.",
          choices: [
            { id: "schedule", label: "Use one binding timetable", effect: { "Crossing access": "Universal boarding under a binding timetable" }, consequence: "Every household receives a place. People who travel outside their assigned slot lose access to the protected crossing." },
            { id: "opt-in", label: "Offer protected slots by consent", effect: { "Crossing access": "Protected slots alongside independent travel" }, consequence: "Households choose their route. The guild cannot promise protection for people traveling independently." },
          ],
        },
        {
          prompt: "What happens to emergency authority after the crossing?",
          assumption: "Renewal buys time for the guild to maintain capacity. A sunset preserves the assembly's freedom to choose later and can leave future coverage uncertain.",
          choices: [
            { id: "renew", label: "Renew under a public review date", effect: { "Emergency authority": "Renewed with a scheduled public review" }, consequence: "The guild can keep its rescue crews on duty. Residents must wait for the review to challenge the mandate.", ending: "Protection under review" },
            { id: "sunset", label: "Let the mandate expire", effect: { "Emergency authority": "Expired; future coverage unresolved" }, consequence: "Ordinary travel rules return. Another failure would require the assembly to agree on a new response.", ending: "An unsettled risk" },
          ],
        },
      ],
    },
    {
      id: "eleutheria", name: "ELEUTHERIA", theme: "Freedom", title: "The unfinished compact",
      premise: "Three Tartarian wards draw water through a common gate. Two want a reconciliation compact after years of unequal repairs. The third rejects the terms while admitting that it relies on the gate.",
      query: "Can reconciliation preserve freedom without abandoning justice?",
      initial: { "Participation": "All three wards invited", "Gate maintenance": "Emergency rota" },
      steps: [
        {
          prompt: "How should the compact handle dissent?",
          assumption: "Wards can decline political membership and still use the gate. The model treats a political compact and practical repair agreements as two distinct commitments.",
          choices: [
            { id: "compact", label: "Offer a voluntary compact", effect: { "Participation": "Two signatories; dissenting ward outside the compact" }, consequence: "Two wards accept shared oversight. The third retains its objections, and disputes with it require a separate process." },
            { id: "talks", label: "Keep talks open without signatures", effect: { "Participation": "All wards remain in talks; no compact signed" }, consequence: "The dissenting ward stays at the table. The two wards ready to begin shared oversight must wait." },
          ],
        },
        {
          prompt: "How should repairs proceed?",
          assumption: "A limited repair agreement can operate during political disagreement. Using a rotating watch keeps control local but leaves long-term funding undecided.",
          choices: [
            { id: "repair", label: "Offer a limited repair agreement", effect: { "Gate maintenance": "Six-month repair agreement with an exit clause" }, consequence: "Independent inspectors survey the gate. Who will pay for repairs after six months is still open.", ending: "Cooperation with an exit" },
            { id: "watch", label: "Keep the rotating watch", effect: { "Gate maintenance": "Rotating watch; long-term funding unresolved" }, consequence: "The wards keep their current duties without new obligations. Deferred repairs remain a common problem.", ending: "A compact left open" },
          ],
        },
      ],
    },
  ];

  // Each question owns its model fields. Applying a later choice preserves earlier fields.
  function replay(scenarioId, choices = []) {
    const scenario = scenarios.find((s) => s.id === scenarioId);
    if (!scenario) throw new Error("Unknown scenario");
    if (!Array.isArray(choices) || choices.length > scenario.steps.length) throw new Error("Invalid choice history");
    const state = { ...scenario.initial }, decisions = [];
    for (let i = 0; i < choices.length; i++) {
      const choice = scenario.steps[i].choices.find((c) => c.id === choices[i]);
      if (!choice) throw new Error("Choice is unavailable at this step");
      Object.assign(state, choice.effect);
      decisions.push(choice);
    }
    const step = scenario.steps[decisions.length] || null;
    return { state, decisions, step, ending: step ? null : decisions.at(-1).ending };
  }

  function freeze(value) {
    Object.values(value).forEach((child) => {
      if (child && typeof child === "object") freeze(child);
    });
    return Object.freeze(value);
  }
  return freeze({ provenance, mirrors, scenarios, replay });
});

/* ---- 87-atlantis.js ---- */
/* Atlantis Prime view. Only public theme queries leave this module. */
(function () {
  "use strict";
  const { $, $$, esc } = LUX;
  const { provenance, mirrors, scenarios, replay } = window.LUX_ATLANTIS;
  const runs = new Map(scenarios.map((s) => [s.id, { choices: [], cursor: 0 }]));
  const host = $("#atlantis-body");

  host.innerHTML = `
    <header class="atlantis-hero">
      <p class="eyebrow">Sphere III · Civilization Loom</p>
      <h2>Atlantis Prime</h2>
      <p class="lede">Explore what a civilization preserves, what it asks of its people, and what it leaves unresolved.</p>
      <p class="atlantis-provenance">${esc(provenance)}. These worlds are fictional. The original manuscripts remain unrecovered.</p>
    </header>
    <section aria-labelledby="mirrors-title">
      <h3 class="atlantis-heading" id="mirrors-title">The Four Civilizational Mirrors</h3>
      <div class="atlantis-mirrors">${mirrors.map((m) => `<article class="mirror${m.open ? " mirror-open" : ""}">
        <p class="eyebrow">${esc(m.domain)}</p><h4>${esc(m.name)}</h4>
        ${m.open ? "<p>Its identity and organizing principle remain open.</p>" :
          `<p>${esc(m.virtue)}</p><p class="mirror-shadow"><b>Shadow</b> ${esc(m.shadow)}</p>`}
        </article>`).join("")}</div>
    </section>
    <section class="atlantis-studio" aria-labelledby="investigations-title">
      <h3 class="atlantis-heading" id="investigations-title">The Atlantean Protocol</h3>
      <p class="note">Three editorial investigations inspired by reported trilogy themes.</p>
      <nav class="atlantis-scenarios" aria-label="Atlantean investigations">
        ${scenarios.map((s) => `<a class="btn quiet" data-scenario="${esc(s.id)}" href="#atlantis/${esc(s.id)}">${esc(s.name)} <small>${esc(s.theme)}</small></a>`).join("")}
      </nav>
      <div id="atlantis-run"></div>
    </section>`;

  let selected = scenarios[0];
  function render({ focus = false, keepDetails = false } = {}) {
    const s = selected, run = runs.get(s.id);
    const reading = replay(s.id, run.choices.slice(0, run.cursor));
    const { state, decisions, step, ending } = reading;
    const panel = $("#atlantis-run");
    const showRules = keepDetails && $("#atlantis-rules")?.open;
    $$("[data-scenario]", host).forEach((a) => {
      if (a.dataset.scenario === s.id) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    panel.innerHTML = `
      <div class="atlantis-board">
        <div class="atlantis-story">
          <p class="eyebrow">${esc(provenance)}</p>
          <h4>${esc(s.title)}</h4>
          <p>${esc(s.premise)}</p>
          <h5 id="atlantis-prompt" tabindex="-1">${esc(step ? step.prompt : ending)}</h5>
          ${step ? `<div class="atlantis-choices">${step.choices.map((c) => `<button class="btn" type="button" data-choice="${esc(c.id)}">${esc(c.label)}</button>`).join("")}</div>` :
            '<p class="note">You can revisit either decision. Each outcome leaves questions open.</p>'}
          <div class="row atlantis-actions">
            <button class="btn quiet" type="button" id="atlantis-undo" ${run.cursor ? "" : "disabled"}>Undo</button>
            <button class="btn quiet" type="button" id="atlantis-redo" ${run.cursor < run.choices.length ? "" : "disabled"}>Replay next choice</button>
            <button class="btn quiet" type="button" id="atlantis-reset" ${run.choices.length ? "" : "disabled"}>Reset investigation</button>
          </div>
        </div>
        <section class="atlantis-state" aria-label="Fictional state" aria-live="polite">
          <h4>Fictional state</h4>
          <dl>${Object.entries(state).map(([key, value]) => `<div><dt>${esc(key)}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>
          <h5>Decisions and modeled consequences</h5>
          ${decisions.length ? `<ol>${decisions.map((choice) => `<li><b>${esc(choice.label)}</b><p>${esc(choice.consequence)}</p></li>`).join("")}</ol>` : '<p class="note">Your decisions and their consequences appear here.</p>'}
        </section>
      </div>
      <details class="atlantis-details" id="atlantis-rules" ${showRules ? "open" : ""}>
        <summary>Model assumptions and alternatives</summary>
        <p>Each decision changes the fictional state in the way listed below. Earlier decisions remain in effect. Replaying the same choices produces the same result.</p>
        ${s.steps.map((phase) => `<section><h5>${esc(phase.prompt)}</h5><p>${esc(phase.assumption)}</p>
          <ul>${phase.choices.map((choice) => `<li><b>${esc(choice.label)}</b> ${esc(choice.consequence)}</li>`).join("")}</ul></section>`).join("")}
      </details>
      <section class="atlantis-details" aria-labelledby="atlantis-reading">
        <h4 id="atlantis-reading">Read alongside the Sacred Library</h4>
        <p>Explore a public theme through existing source citations and interpretations. The reading receives only this question.</p>
        <p class="atlantis-query">${esc(s.query)}</p>
        <div class="row">
          <button type="button" class="btn quiet" id="atlantis-orac">Ask ORACULUM</button>
          <button type="button" class="btn quiet" id="atlantis-choir">Convene the CHOIR</button>
        </div>
      </section>`;
    $$("[data-choice]", panel).forEach((button) => (button.onclick = () => {
      const choices = [...run.choices.slice(0, run.cursor), button.dataset.choice];
      replay(s.id, choices);
      run.choices = choices;
      run.cursor = choices.length;
      render({ focus: true, keepDetails: true });
    }));
    $("#atlantis-undo").onclick = () => { run.cursor--; render({ focus: true, keepDetails: true }); };
    $("#atlantis-redo").onclick = () => { run.cursor++; render({ focus: true, keepDetails: true }); };
    $("#atlantis-reset").onclick = () => { run.choices = []; run.cursor = 0; render({ focus: true, keepDetails: true }); };
    $("#atlantis-orac").onclick = () => LUX.askOraculum(s.query);
    $("#atlantis-choir").onclick = () => LUX.convene(s.query);
    if (focus) $("#atlantis-prompt").focus({ preventScroll: true });
  }

  LUX.views.atlantis = {
    show(_, sub) {
      const next = scenarios.find((s) => s.id === sub) || scenarios[0];
      const changed = next !== selected;
      selected = next;
      document.title = `${selected.name} · ATLANTIS PRIME · LUX ORDO`;
      render({ keepDetails: !changed });
    },
  };
})();

/* ---- 90-main.js ---- */
/* Boot. */
(function () {
  "use strict";
  addEventListener("hashchange", LUX.route);
  LUX.route();
  document.documentElement.dataset.ready = "1";
})();
