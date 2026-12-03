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
