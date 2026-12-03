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
      format: G.format, exported_from: "LUX ORDO OS v0.2 Golden Thread", scope: mode, focus: id || null,
      filters: mode === "all" ? null : { registers: [...st.registers], evidence: [...st.evidence], relation: st.relation, canon_standing: st.standing, hide_editorial: st.hideEditorial },
      vocab: G.vocab, sources: G.sources.filter((s) => srcIds.has(s.id)), nodes, edges, interpretations: ints, extracts,
    };
  }

  LUX.exportGraph = function (mode, id) {
    const data = subgraph(mode, id);
    const text = JSON.stringify(data, null, 1);
    const local = location.protocol === "file:";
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
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([text], { type: "application/json" })); a.download = name; a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000); $("#ex-msg").textContent = "Saved";
    };
  };
  LUX.subgraph = subgraph;
})();
