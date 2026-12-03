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
