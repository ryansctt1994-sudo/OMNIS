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
