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
