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
