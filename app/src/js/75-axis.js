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
