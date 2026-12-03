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
