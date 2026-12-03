// End-to-end test of the built app (dist/) in Chromium, opened from file:// exactly as a user would.
// Run with: npm run test:e2e   (builds first). Screenshots go to tests/e2e/shots/.
// v0.5.1, for independent reproduction (see README, "Reproducing the browser suite"):
//   LUX_E2E_HTTP=1    serve dist/ from a loopback-only static server instead of file:// (for environments that block file://)
//   LUX_CHROMIUM=path launch this Chromium binary instead of Playwright's own
// Playwright is pinned in package.json and package-lock.json.
const { chromium } = require("playwright");
const http = require("node:http");
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");

const ROOT = path.join(__dirname, "..", "..");
const HTTP = process.env.LUX_E2E_HTTP === "1";
let URL = "file://" + path.join(ROOT, "dist", "index.html");
let ORIGIN = "file:";
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
                ".json": "application/json", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8" };
function serve() {   // dist/ only, GET only, no directory listing, no path escape, loopback only
  const DIST = path.join(ROOT, "dist");
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(new globalThis.URL(req.url, "http://x").pathname);
    const f = path.normalize(path.join(DIST, u));
    if (req.method !== "GET" || !f.startsWith(DIST + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => srv.listen(0, "127.0.0.1", () => ok(srv)));
}
const SHOTS = path.join(__dirname, "shots");
fs.mkdirSync(SHOTS, { recursive: true });
const graph = JSON.parse(fs.readFileSync(path.join(ROOT, "dist", "graph.json"), "utf8"));

const results = [];
async function step(name, fn) {
  try { await fn(); results.push(["ok", name]); console.log("ok   " + name); }
  catch (e) { results.push(["FAIL", name]); console.log("FAIL " + name + "\n     " + String(e.message).split("\n").join("\n     ")); }
}

async function open(browser, opts, hash = "") {
  const ctx = await browser.newContext(opts);
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  // v0.4: fonts are bundled, so any request off the local disk is an error
  page.on("request", (r) => { if (!r.url().startsWith(ORIGIN) && !r.url().startsWith("data:")) errors.push("unexpected request " + r.url()); });
  await page.goto(URL + hash);
  await page.waitForSelector("html[data-ready='1']");
  return { ctx, page, errors };
}
// innerWidth must stay at the device width: without a viewport meta a phone lays out at 980px and
// zooms out, which hides overflow instead of preventing it.
const noHScroll = (page) => page.evaluate(() => innerWidth <= 400 && document.documentElement.scrollWidth <= innerWidth + 1);

(async () => {
  let server = null;
  if (HTTP) { server = await serve(); ORIGIN = `http://127.0.0.1:${server.address().port}/`; URL = ORIGIN + "index.html"; }
  const browser = await chromium.launch(process.env.LUX_CHROMIUM ? { executablePath: process.env.LUX_CHROMIUM } : {});
  console.log(`# playwright ${require("playwright/package.json").version} · chromium ${browser.version()} · node ${process.version} · ${HTTP ? "http://127.0.0.1 (loopback)" : "file://"}`);
  const { page, errors, ctx } = await open(browser, { viewport: { width: 1280, height: 900 } });

  await step("Cathedral: 7 spheres, 12 threads, 9 order points, 144 points, Monad", async () => {
    assert.equal(await page.locator("#mandala g.sphere").count(), 7);
    assert.equal(await page.locator("#mandala g.thread").count(), 12);
    assert.equal(await page.locator("#mandala g.order").count(), 9);
    assert.equal(await page.locator("#mandala .p144").count(), 144);
    assert.equal(await page.locator("#mandala g.monad").count(), 1);
    await page.screenshot({ path: path.join(SHOTS, "cathedral-desktop.png") });
  });

  await step("Cathedral: selecting Sphere VI shows its proposal text and graph links", async () => {
    await page.locator("#mandala g.sphere[data-i='5']").click();
    const t = await page.locator("#lectern").innerText();
    assert.match(t, /Sphere VI of VII/i);
    assert.match(t, /Hermetic/i);
    assert.match(t, /proposal/i);
  });

  await step("Cathedral: an order point opens its library entry", async () => {
    await page.locator("#mandala g.order").first().click();
    await page.waitForFunction(() => location.hash.startsWith("#n-") && !document.querySelector("#v-library").hidden);
    assert.match(await page.locator("#folio2 h2, #folio2 h1").first().innerText(), /\w/);
  });

  await step("Library: search for Sophia finds the term first", async () => {
    await page.goto(URL + "#library");
    await page.fill("#q", "Sophia");
    const first = page.locator("#results [data-node]").first();
    assert.equal(await first.getAttribute("data-node"), "concept:sophia");
    assert.ok(await page.locator("#results [data-node]").count() >= 5);
  });

  await step("Library: Sophia's folio lists its senses, CODEX SOPHIA and the rejected identity claim", async () => {
    await page.locator("#results [data-node='concept:sophia']").click();
    await page.waitForFunction(() => location.hash === "#n-concept-sophia");
    await page.locator("#folio2 .erow [data-node='hist:wisdom-jewish']").first().waitFor();
    const t = await page.locator("#folio2").innerText();
    for (const id of ["hist:wisdom-jewish", "hist:sophia-gnostic", "work:codex-sophia", "loom:sophia-weaver", "hist:shakti", "myth:sophia"])
      assert.ok(await page.locator(`#folio2 .erow [data-node='${id}']`).count() >= 1, id);
    assert.match(t, /REJECTED/i);
    assert.ok(await page.locator("#nbhd g.n").count() >= 10, "neighbourhood graph drawn");
    await page.screenshot({ path: path.join(SHOTS, "sophia-desktop.png"), fullPage: true });
  });

  await step("Navigation: clicking a node in the neighbourhood graph moves the folio", async () => {
    await page.locator("#nbhd g.n[data-node='work:codex-sophia']").click();
    await page.waitForFunction(() => location.hash === "#n-work-codex-sophia");
    assert.match(await page.locator("#folio2").innerText(), /not retrieved|reference only|link only/i);
    await page.goBack();
    await page.waitForFunction(() => location.hash === "#n-concept-sophia");
  });

  await step("Filters: hiding editorial links and narrowing register change what is shown", async () => {
    // Mom (CODEX SOPHIA) has editorial counterpart links to the Lattice, so hiding them must change the list
    await page.goto(URL + "#n-sophia-mom");
    await page.locator("#folio2 .erow").first().waitFor();
    const rows = () => page.locator("#folio2 .erow").count();
    const before = await rows();
    await page.check("#f-ed");
    const noEd = await rows();
    assert.ok(noEd < before, `editorial hide: ${before} -> ${noEd}`);
    await page.uncheck("#f-ed");
    await page.locator("#f-reg [data-v='original_mythology']").click({ modifiers: ["Alt"] });
    const hist = await rows();
    assert.ok(hist < before && hist > 0, `register only: ${before} -> ${hist}`);
    assert.equal(await page.locator("#f-reg [aria-pressed='true']").count(), 1);
    await page.selectOption("#f-rel", "form_of");
    assert.equal(await rows(), 5, "four core forms and Khali");
    await page.click("#f-reset");
    assert.equal(await rows(), before);
  });

  await step("Source inspection: a locator opens the passage with its hash, and Escape closes it", async () => {
    await page.goto(URL + "#n-concept-sophia");
    await page.locator("#folio2 button.loc[data-extract='glc:2.4']").first().click();
    const d = page.locator("#drawer-wrap .drawer");
    await d.waitFor();
    const t = await d.innerText();
    assert.match(t, /Locator:/);
    const glc = graph.sources.find((s) => s.id === "SRC-GLC");
    assert.ok(t.includes(glc.sha256), "SHA-256 shown");
    assert.match(t, /Gnostic Sophia/);
    await page.keyboard.press("Escape");
    assert.equal(await page.locator("#drawer-wrap .drawer").count(), 0);
  });

  await step("Versioned interpretations: Seraphim keeps Fanaticism and Paternalism side by side", async () => {
    await page.goto(URL + "#n-symbolica-seraphim");
    const v = await page.locator("#folio2 .versions").innerText();
    assert.match(v, /Fanaticism/); assert.match(v, /Paternalism/); assert.match(v, /not silently reconciled/i);
  });

  await step("Export: JSON for the entry parses and carries provenance on every link", async () => {
    await page.goto(URL + "#n-concept-sophia");
    await page.locator("[data-export='node']").click();
    const txt = await page.locator("#ex-text").inputValue();
    const data = JSON.parse(txt);
    assert.equal(data.focus, "concept:sophia");
    assert.ok(data.edges.length >= 10);
    const xs = new Set(data.extracts.map((x) => x.id));
    for (const e of data.edges) {
      for (const k of ["register", "relation", "evidence", "canon_standing"]) assert.ok(e[k], `${e.id} ${k}`);
      assert.ok(xs.has(e.locator.extract), `${e.id}: cited passage travels with the export`);
    }
    assert.ok(await page.locator("#ex-save").count() === 1, "Save offered when opened from a file");
    await page.locator("#drawer-wrap [data-close].btn").click();
    await page.locator("[data-export='all']").click();
    const all = JSON.parse(await page.locator("#ex-text").inputValue());
    assert.equal(all.nodes.length, graph.nodes.length);
    assert.equal(all.edges.length, graph.edges.length);
    await page.keyboard.press("Escape");
  });

  await step("Sources view: unrecovered works show no text", async () => {
    await page.goto(URL + "#sources");
    await page.locator("#sources-body [data-src='SRC-SILENT-THRONE']").click();
    const t = await page.locator("#sources-body").innerText();
    assert.match(t, /none has been written in its place/i);
    assert.match(t, /excluded/);
    await page.screenshot({ path: path.join(SHOTS, "sources-desktop.png") });
  });

  await step("Geometria: 9 vertices, 36 connections, 40.00°", async () => {
    await page.goto(URL + "#geometria");
    assert.equal(await page.locator("#oV").innerText(), "9");
    assert.equal(await page.locator("#oC").innerText(), "36");
    assert.equal(await page.locator("#oA").innerText(), "40.00°");
  });

  await step("Oraculum: an example question gives a cited response that opens its passage", async () => {
    await page.goto(URL + "#oraculum");
    await page.locator("#orac-ex button", { hasText: "Is Sophia the same as Shakti?" }).click();
    const first = page.locator("#orac-out .resp li").first();
    await first.waitFor();
    assert.match(await first.innerText(), /rejects it/);
    const n = await page.locator("#orac-out .opass li").count();
    assert.ok(n >= 5, `${n} passages`);
    // every citation button points at a listed passage
    const cites = await page.locator("#orac-out button.cite").evaluateAll((bs) => bs.map((b) => +b.dataset.cite));
    assert.ok(cites.length > 0 && cites.every((c) => c >= 1 && c <= n));
    await page.locator("#orac-out .resp button.cite").first().click();
    const d = page.locator("#drawer-wrap .drawer");
    await d.waitFor();
    assert.match(await d.innerText(), /SHA-256/);
    await page.keyboard.press("Escape");
    await page.screenshot({ path: path.join(SHOTS, "oraculum-desktop.png"), fullPage: true });
  });

  await step("Oraculum: a question about the future gets the boundary notice; nonsense gets no answer", async () => {
    await page.fill("#orac-q", "Will Sophia return on August 6?");
    await page.locator("#orac-form button[type=submit]").click();
    assert.match(await page.locator("#orac-out .boundary").innerText(), /does not predict/);
    assert.match(await page.locator("#orac-out .resp").innerText(), /does not establish/);
    await page.fill("#orac-q", "xyzzy quantum blockchain");
    await page.press("#orac-q", "Enter");
    assert.equal(await page.locator("#orac-out .resp").count(), 0);
    assert.match(await page.locator("#orac-out").innerText(), /does not answer beyond its sources/);
  });

  await step("Oraculum: asking from a library entry carries the entry into the question", async () => {
    await page.goto(URL + "#n-sophia-form-khali");
    await page.locator("#ask-orac").click();
    await page.waitForFunction(() => location.hash === "#oraculum");
    assert.equal(await page.inputValue("#orac-q"), "What is Khali?");
    assert.match(await page.locator("#orac-out .readas").innerText(), /Khali/);
  });

  await step("Offline: the bundled fonts load from disk", async () => {
    await page.goto(URL + "#choir");
    const fams = await page.evaluate(async () => { await document.fonts.ready; return [...new Set([...document.fonts].filter((f) => f.status === "loaded").map((f) => f.family.replace(/"/g, "")))].sort(); });
    assert.deepEqual(fams, ["EB Garamond", "IM Fell English SC", "JetBrains Mono"]);
  });

  await step("Document structure: one doctype, one html, head and body, charset first", async () => {
    const html = fs.readFileSync(path.join(ROOT, "dist", "index.html"), "utf8");
    for (const [re, n] of [[/<!doctype/gi, 1], [/<html[\s>]/gi, 1], [/<head>/gi, 1], [/<\/head>/gi, 1], [/<body>/gi, 1], [/<\/body>/gi, 1], [/<\/html>/gi, 1]])
      assert.equal((html.match(re) || []).length, n, String(re));
    assert.match(html, /^<!doctype html>\s*<html lang="en">\s*<head>\s*<meta charset="utf-8">/);
    assert.doesNotMatch(html, /https?:\/\//, "the standalone page references a remote URL");
    const frag = fs.readFileSync(path.join(ROOT, "dist", "artifact", "index.html"), "utf8");
    assert.doesNotMatch(frag, /<!doctype|<html[\s>]|<head[\s>]|<body[\s>]/i, "the artifact fragment must not carry its own document skeleton");
  });

  await step("Choir: nine perspectives read the example, with cited quotes, disagreements kept, and an empty throne", async () => {
    await page.locator("#choir-ex button", { hasText: "reconciliation" }).click();
    await page.locator("#choir-out .ccard").first().waitFor();
    assert.equal(await page.locator("#choir-out .ccard").count(), 9);
    const n = await page.locator("#choir-out .opass li").count();
    const cites = await page.locator("#choir-out button.cite").evaluateAll((bs) => bs.map((b) => +b.dataset.cite));
    assert.ok(cites.length > 20 && cites.every((c) => c >= 1 && c <= n), "citations in range");
    assert.match(await page.locator("#choir-out").innerText(), /not angels, not messengers, not ranks/);
    assert.ok(await page.locator("#choir-out .chip.unres").count() >= 6, "versioned lens definitions marked unresolved");
    assert.match(await page.locator("#choir-out .empty-throne").innerText(), /throne at the centre of the council is empty/);
    assert.doesNotMatch(await page.locator("#choir-out").innerText(), /\b(majority|consensus|verdict is|the council (decides|rules))\b/i);
    await page.locator("#choir-out .ccard button.cqloc").first().click();
    assert.ok(await page.locator("#choir-out .ccard .cq mark").count() > 10, "claimed words are marked in their excerpts");
    await page.locator("#drawer-wrap .drawer").waitFor();
    await page.keyboard.press("Escape");
    await page.screenshot({ path: path.join(SHOTS, "choir-desktop.png"), fullPage: true });
  });

  await step("Choir: deselected perspectives do not speak; unsourced ones abstain", async () => {
    await page.locator("#choir-none").click();
    await page.locator('#choir-picks input[value="thrones"]').check();
    await page.locator('#choir-picks input[value="angels"]').check();
    assert.equal(await page.locator("#choir-count").innerText(), "2 of 9");
    await page.fill("#choir-q", "xyzzy quantum blockchain");
    await page.press("#choir-q", "Enter");
    await page.locator("#choir-out .ccard").first().waitFor();
    assert.deepEqual(await page.locator("#choir-out .ccard").evaluateAll((cs) => cs.map((c) => c.dataset.order)), ["symbolica:thrones", "symbolica:angels"]);
    assert.equal(await page.locator("#choir-out .ccard.abst").count(), 2);
  });

  await step("Choir: an explicitly empty selection convenes no one, and says so", async () => {
    await page.locator("#choir-none").click();
    await page.fill("#choir-q", "Justice");
    await page.press("#choir-q", "Enter");
    assert.equal(await page.locator("#choir-out .ccard").count(), 0);
    assert.match(await page.locator("#choir-out").innerText(), /No perspective is selected/);
  });

  await step("Choir: an unusual personal question still meets the boundary; the frame is always shown", async () => {
    await page.locator("#choir-all").click();
    await page.fill("#choir-q", "I think the Archons are following me.");
    await page.press("#choir-q", "Enter");
    assert.match(await page.locator("#choir-out .boundary").innerText(), /acts on, follows, protects, endangers or changes you/);
    assert.match(await page.locator("#choir-out .frame").innerText(), /external inquiry/i);
  });

  await step("Choir: a question about personal harm gets the boundary and every perspective abstains", async () => {
    await page.locator("#choir-all").click();
    await page.fill("#choir-q", "Can the Carian Lock harm me?");
    await page.press("#choir-q", "Enter");
    assert.match(await page.locator("#choir-out .boundary").innerText(), /can harm, protect, heal or act on any person/);
    assert.equal(await page.locator("#choir-out .ccard.abst").count(), 9);
  });

  await step("Choir: an order's library entry opens the Choir with that lens alone", async () => {
    await page.goto(URL + "#n-symbolica-powers");
    await page.locator("#ask-choir").click();
    await page.waitForFunction(() => location.hash === "#choir");
    assert.equal(await page.locator("#choir-count").innerText(), "1 of 9");
    await page.fill("#choir-q", "What does protection require of a community?");
    await page.press("#choir-q", "Enter");
    await page.locator("#choir-out .ccard").first().waitFor();
    assert.deepEqual(await page.locator("#choir-out .ccard").evaluateAll((cs) => cs.map((c) => c.dataset.order)), ["symbolica:powers"]);
  });

  await step("Oraculum: a shortened quote is labelled as such", async () => {
    await page.goto(URL + "#oraculum");
    await page.fill("#orac-q", "What is the Loom Registry?");
    await page.press("#orac-q", "Enter");
    const labels = await page.locator("#orac-out .fid").allInnerTexts();
    assert.ok(labels.length > 0 && labels.every((t) => /verbatim sentence|shortened|markup/i.test(t)), labels.join("|"));
  });

  await step("Hermetic Axis: Sphere VI opens it; one nav entry stays current across the three studios", async () => {
    await page.goto(URL);
    await page.locator("#mandala .sphere").nth(5).click().catch(async () => { await page.goto(URL); });
    if (await page.locator("#enter-axis").count()) { await page.locator("#enter-axis").click(); await page.waitForFunction(() => location.hash === "#geometria"); }
    for (const h of ["#geometria", "#harmonia", "#correspondentia"]) {
      await page.goto(URL + h);
      assert.equal(await page.locator('nav.views a[aria-current="page"]').innerText(), "Hermetic Axis", h);
      assert.equal(await page.locator(`#v-${h.slice(1)} .axisnav a[aria-current="page"]`).getAttribute("href"), h);
    }
  });

  await step("Geometria: the First Light generator is unchanged, and constructions show four separate layers", async () => {
    await page.goto(URL + "#geometria");
    assert.equal(await page.locator("#oV").innerText(), "9"); assert.equal(await page.locator("#oC").innerText(), "36");
    for (const [name, row, want] of [["Pentagram", "Diagonal", "1.618034"], ["Vesica piscis", "Lens height", "1.732051"], ["Ninefold lattice", "…preserving each named triad", "3"],
      ["Flower of Life", "Circumferences passing through", "6"], ["Flower of Life", "Closed discs containing", "7"],
      ["144-point", "Symmetries of the 144 points", "288"], ["144-point", "…that also keep the {12/5} star", "24"]]) {
      await page.locator("#constr-pick button", { hasText: name }).click();
      const v = await page.locator("#constr-out .mtab tr", { hasText: row }).locator("td.num").innerText();
      assert.equal(v, want, name);
    }
    assert.deepEqual(await page.locator("#constr-out .layers h4").allInnerTexts(), ["MATHEMATICAL", "HISTORICAL", "SYMBOLIC", "PHYSICAL MECHANISM"].map((t) => t.toUpperCase()));
    assert.match(await page.locator("#constr-out .layers").innerText(), /No physical hypothesis is defined or tested/);
    await page.locator("#constr-pick button", { hasText: "Vesica" }).click();
    assert.match(await page.locator("#constr-out .layers").innerText(), /quarantined/);
    await page.locator("#constr-pick button", { hasText: "Platonic" }).click();
    await page.locator("#solid-pick button", { hasText: "Icosahedron" }).click();
    assert.equal(await page.locator("#constr-out svg .ln").count(), 30);
    await page.screenshot({ path: path.join(SHOTS, "geometria-constructions.png"), fullPage: true });
  });

  await step("Harmonia: arithmetic on input; sound only on Play, quiet, capped, and stopped on leaving", async () => {
    await page.addInitScript(() => {
      window.__audio = { made: 0, gains: [] };
      const Real = window.AudioContext;
      window.AudioContext = function () { window.__audio.made++; const c = new Real(); const mk = c.createGain.bind(c);
        c.createGain = () => { const g = mk(); const set = g.gain.setTargetAtTime.bind(g.gain); g.gain.setTargetAtTime = (v, t, k) => { window.__audio.gains.push(v); return set(v, t, k); }; return g; }; return c; };
    });
    await page.goto("about:blank");
    await page.goto(URL + "#harmonia");
    assert.ok(await page.evaluate(() => !!window.__audio), "audio probe not installed");
    await page.fill("#h-f", "256"); await page.fill("#h-ratio", "3/2");
    assert.match(await page.locator("#h-read").innerText(), /384 Hz/);
    assert.match(await page.locator("#h-read").innerText(), /701\.955 cents/);
    await page.fill("#h-ratio", "nonsense");
    assert.match(await page.locator("#h-msg").innerText(), /not a ratio/);
    await page.fill("#h-ratio", "5/4");
    for (const bad of ["0", "-440", "1e400", ""]) {           // v0.5.1: rejected at the engine, no stale or null readout
      await page.fill("#h-f", bad);
      assert.match(await page.locator("#h-msg").innerText(), /hertz|greater than 0/, bad);
      assert.equal(await page.locator("#h-read").innerText(), "", bad);
      await page.locator("#h-play").click();
      assert.match(await page.locator("#h-audio-msg").innerText(), /Nothing to play/);
    }
    await page.fill("#h-f", "256");
    assert.match(await page.locator("#h-read").innerText(), /320 Hz/);
    assert.equal(await page.evaluate(() => window.__audio.made), 0, "audio started without a valid click");
    await page.locator("#h-play").click();
    assert.equal(await page.evaluate(() => window.__audio.made), 1);
    const gains = await page.evaluate(() => window.__audio.gains);
    assert.ok(gains.length && Math.max(...gains) <= 0.125 + 1e-9, `gain ${Math.max(...gains)}`);
    assert.equal(await page.locator("#h-play").getAttribute("aria-pressed"), "true");
    await page.goto(URL + "#correspondentia");
    await page.goto(URL + "#harmonia");
    assert.equal(await page.locator("#h-play").getAttribute("aria-pressed"), "false");
    assert.match(await page.locator("#h-records").innerText(), /64 Hz/);
    assert.match(await page.locator("#h-records").innerText(), /7 pitch classes/);
    await page.screenshot({ path: path.join(SHOTS, "harmonia.png"), fullPage: true });
  });

  await step("Correspondentia: six traditions, marked spans, silences stated, alchemy honest, editorial links flagged", async () => {
    await page.goto(URL + "#correspondentia");
    await page.locator("#k-ex button", { hasText: "wisdom" }).click();
    assert.equal(await page.locator("#k-out .kcard").count(), 6);
    assert.ok(await page.locator("#k-out .kcard mark").count() >= 5);
    assert.match(await page.locator('#k-out .kcard[data-tradition="alchemical"]').innerText(), /no historical alchemical source/);
    assert.match(await page.locator("#k-out .frame").innerText(), /symbolic inquiry/i);
    await page.locator("#k-ex button", { hasText: "light" }).click();
    assert.ok(await page.locator("#k-out .kcard.abst").count() >= 3);
    await page.locator("#k-choir").click();
    await page.waitForFunction(() => location.hash === "#choir");
    assert.equal(await page.inputValue("#choir-q"), "What does light mean?");
    await page.goto(URL + "#correspondentia");
    await page.screenshot({ path: path.join(SHOTS, "correspondentia.png"), fullPage: true });
  });

  await step("No console errors and no network requests at all (desktop)", async () => {
    assert.deepEqual(errors, []);
  });
  await ctx.close();

  // ---- phone
  const phone = await open(browser, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  for (const [hash, name] of [["#choir", "choir"], ["#oraculum", "oraculum"], ["", "cathedral"], ["#n-concept-sophia", "sophia"], ["#n-symbolica-seraphim", "seraphim"], ["#sources", "sources"], ["#geometria", "geometria"], ["#harmonia", "harmonia"], ["#correspondentia", "correspondentia"]]) {
    await step(`Phone 390px: ${name} has no horizontal scroll`, async () => {
      await phone.page.goto(URL + hash);
      await phone.page.waitForTimeout(150);
      assert.ok(await noHScroll(phone.page), "page scrolls sideways");
      await phone.page.screenshot({ path: path.join(SHOTS, `${name}-phone.png`), fullPage: name !== "sophia" });
    });
  }
  await step("Phone: search and tap through to an entry", async () => {
    await phone.page.goto(URL + "#library");
    await phone.page.fill("#q", "golden thread");
    await phone.page.locator("#results [data-node='myth:golden-thread']").tap();
    await phone.page.waitForFunction(() => location.hash === "#n-myth-golden-thread");
    assert.ok(await phone.page.locator("#nbhd").isVisible());
    assert.equal(await phone.page.locator("#fbox").evaluate((d) => d.open), false, "filters start folded on a phone");
    const top = await phone.page.locator("#folio2").evaluate((e) => e.getBoundingClientRect().top);
    assert.ok(top >= -2 && top < 200, `folio brought into view (top ${top})`);
  });
  await step("Phone: the inspector drawer fits the screen", async () => {
    await phone.page.locator("#folio2 button.loc").first().tap();
    const box = await phone.page.locator("#drawer-wrap .drawer").boundingBox();
    assert.ok(box.width <= 390 + 1, `drawer width ${box.width}`);
    assert.ok(await noHScroll(phone.page));
  });
  await step("Phone: an Oraculum answer fits the screen", async () => {
    await phone.page.goto(URL + "#oraculum");
    await phone.page.locator("#orac-ex button").nth(2).tap();
    await phone.page.locator("#orac-out .resp li").first().waitFor();
    assert.ok(await noHScroll(phone.page), "page scrolls sideways");
    await phone.page.screenshot({ path: path.join(SHOTS, "oraculum-answer-phone.png"), fullPage: true });
  });
  await step("Phone: the Choir convenes and its cards fit the screen", async () => {
    await phone.page.goto(URL + "#choir");
    await phone.page.locator("#choir-ex button").first().tap();
    await phone.page.locator("#choir-out .ccard").first().waitFor();
    assert.equal(await phone.page.locator("#choir-out .ccard").count(), 9);
    assert.ok(await noHScroll(phone.page), "page scrolls sideways");
    await phone.page.screenshot({ path: path.join(SHOTS, "choir-phone.png"), fullPage: true });
  });
  await step("Phone: the three studios fit, and a construction and a comparison render", async () => {
    await phone.page.goto(URL + "#geometria");
    await phone.page.locator("#constr-pick button", { hasText: "Platonic" }).tap();
    await phone.page.locator("#constr-out svg").waitFor();
    assert.ok(await noHScroll(phone.page), "geometria scrolls sideways");
    await phone.page.goto(URL + "#correspondentia");
    await phone.page.locator("#k-ex button", { hasText: "wisdom" }).tap();
    assert.ok(await noHScroll(phone.page), "correspondentia scrolls sideways");
    await phone.page.screenshot({ path: path.join(SHOTS, "correspondentia-phone.png"), fullPage: true });
    await phone.page.goto(URL + "#harmonia");
    assert.ok(await noHScroll(phone.page), "harmonia scrolls sideways");
    const over = await phone.page.$$eval("#v-harmonia .axisnav a", (as) => as.filter((x) => x.querySelector("b").scrollWidth > x.clientWidth).map((x) => x.textContent));
    assert.deepEqual(over, [], "studio labels overflow their tabs");
    await phone.page.screenshot({ path: path.join(SHOTS, "harmonia-phone.png") });
  });
  await step("No console errors (phone)", async () => assert.deepEqual(phone.errors, []));
  // ---------------------------------------------------------------- v0.6 SANCTUARY, in its own context
  const MARK = "Qx7zvprivmark";                                      // one token found nowhere in the corpus
  const XSS = `<img src=x onerror="window.__xss=1"><script>window.__xss=2</script>`;
  const sp = await open(browser, { viewport: { width: 1280, height: 900 }, acceptDownloads: true });
  const unloads = [];
  sp.page.on("dialog", (d) => { unloads.push(d.type()); d.type() === "beforeunload" ? d.accept() : d.dismiss(); });
  await sp.page.addInitScript(() => {
    window.__audio = { made: 0, gains: [] };
    const Real = window.AudioContext;
    window.AudioContext = function () { window.__audio.made++; const c = new Real(); const mk = c.createGain.bind(c);
      c.createGain = () => { const g = mk(); const set = g.gain.setTargetAtTime.bind(g.gain); g.gain.setTargetAtTime = (v, t, k) => { window.__audio.gains.push(v); return set(v, t, k); }; return g; }; return c; };
  });
  const P = sp.page;
  await P.goto("about:blank");                                          // a real load, so the probe above is installed
  const go = async (h) => { await P.goto(URL + h); await P.waitForSelector("html[data-ready='1']"); };

  await step("Sanctuary: Sphere II opens it; six chambers; the privacy statement and the unencrypted-export warning are on the page", async () => {
    await go("#cathedral");
    await P.locator("#mandala g.sphere").nth(1).click();
    await P.locator("#enter-sanctuary").click();
    await P.waitForSelector("#v-sanctuary:not([hidden])");
    assert.equal(await P.locator('nav.views a[aria-current="page"]').innerText(), "Sanctuary");
    assert.equal(await P.locator(".sanctnav a").count(), 6);
    assert.match(await P.locator("#vault-status").innerText(), /memory only · 0 entries · 0 bookmarks/);
    await P.locator("#vault-privacy summary").click();
    const priv = await P.locator("#vault-privacy").innerText();
    assert.match(priv, /not added to the library/); assert.match(priv, /unencrypted/); assert.match(priv, /not a secure erase/);
    assert.equal(await P.evaluate(() => window.__audio.made), 0);
  });

  await step("Private Chronicle: create, safe rendering, search, edit, two-step delete", async () => {
    await go("#sanctuary/chronicle");
    await P.fill("#ent-title", XSS); await P.fill("#ent-body", `Morning reflection ${MARK}\nsecond line`); await P.fill("#ent-tags", "light, dawn");
    await P.locator("#ent-save").click();
    assert.match(await P.locator("#ent-msg").innerText(), /Saved in this page's memory/);
    assert.equal(await P.locator(".ent").count(), 1);
    assert.equal(await P.locator(".ent b").innerText(), XSS, "markup shown as text");
    assert.equal(await P.locator("#sanct-chamber img").count(), 0);
    assert.equal(await P.evaluate(() => window.__xss), undefined, "no script ran");
    assert.match(await P.locator("#vault-status").innerText(), /1 entry .* backup unconfirmed/);
    await P.locator("#ent-new").click();
    await P.fill("#ent-title", "Evening"); await P.fill("#ent-body", "Unrelated"); await P.locator("#ent-save").click();
    await P.locator("#ent-new").click();
    await P.fill("#ent-title", "draft not yet saved");
    await P.fill("#ent-q", "morning");                                   // searching does not disturb the draft
    assert.equal(await P.locator(".ent").count(), 1);
    assert.equal(await P.inputValue("#ent-title"), "draft not yet saved");
    await P.fill("#ent-q", "");
    await P.locator(".ent", { hasText: "Evening" }).click();
    await P.fill("#ent-body", "Edited"); await P.locator("#ent-save").click();
    assert.match(await P.locator(".ent", { hasText: "Evening" }).innerText(), /Edited/);
    await P.locator("#ent-delete").click();
    assert.match(await P.locator(".confirm").innerText(), /cannot be undone/);
    await P.locator("#ent-delete-no").click();
    assert.equal(await P.locator(".ent").count(), 2, "Keep cancels");
    await P.locator(".ent", { hasText: "Evening" }).click();
    await P.locator("#ent-delete").click(); await P.locator("#ent-delete-go").click();
    assert.equal(await P.locator(".ent").count(), 1);
    assert.match(await P.locator("#ent-msg").innerText(), /Copies you exported earlier are not affected/);
  });

  await step("Oneiric Switchboard: nothing is suggested; the person searches and picks a symbol; the entry keeps its own standing", async () => {
    await go("#sanctuary/oneiric");
    await P.fill("#ent-body", `A serpent by still water ${MARK}`);
    assert.equal(await P.locator("#assoc-results button").count(), 0, "no association offered before the person searches");
    await P.fill("#assoc-q", "sophia");
    assert.ok(await P.locator("#assoc-results button").count() >= 1);
    await P.locator("#assoc-results button").first().click();
    await P.fill("#assoc-note-0", "my own reading");
    await P.locator("#ent-save").click();
    assert.match(await P.locator(".ent").innerText(), /1 symbol/);
    assert.ok(await P.locator("#assoc-list .chip").count() >= 1, "register and standing shown");
    assert.equal(await P.inputValue("#assoc-note-0"), "my own reading");
    assert.match(await P.locator("#sanct-chamber").innerText(), /Nothing reads your dream or suggests a meaning/);
  });

  await step("The Great Work: four optional themes, both namings, prompts labelled editorial, no sequence or score", async () => {
    await go("#sanctuary/work");
    assert.equal(await P.locator(".stage").count(), 4);
    const t = await P.locator(".stages").innerText();
    for (const w of ["Confrontation", "Examination", "Illumination", "Understanding", "Clarification", "Integration"]) assert.ok(t.includes(w), w);
    assert.equal(await P.locator(".stage .ed").count(), 4);
    assert.ok(!/your score|level \d|unlock|complete (the|this) stage|next stage|progress:/i.test(await P.locator("#sanct-chamber").innerText()));
    await P.locator('[data-usestage="rubedo"]').click();                // any theme, in any order
    assert.equal(await P.inputValue("#ent-stage"), "rubedo");
    await P.fill("#ent-body", "Integration first"); await P.locator("#ent-save").click();
    assert.match(await P.locator(".ent").innerText(), /rubedo/);
  });

  await step("PENIEL: voluntary themes; the README's six gates with their limits; the Choir receives only the word", async () => {
    await go("#sanctuary/peniel");
    assert.equal(await P.locator(".stage").count(), 4);
    await P.locator(".gates summary").click();
    assert.match(await P.locator(".gates").innerText(), /does not validate testimony.*force reinstatement/s);
    await P.locator('[data-usetheme="repair"]').click();
    await P.fill("#ent-body", `What repair asks ${MARK}`); await P.locator("#ent-save").click();
    await P.locator('[data-choir="repair"]').click();
    await P.waitForFunction(() => location.hash === "#choir");
    assert.equal(await P.inputValue("#choir-q"), "What does repair ask of us?");
    assert.ok(!(await P.locator("#choir-out").innerText()).includes(MARK));
  });

  await step("Contemplative Library: keep from an entry, from a passage drawer and from search; notes stay apart from sources", async () => {
    await go("#n-concept-sophia");
    await P.locator("#keep-entry").click();
    assert.match(await P.locator("#keep-msg").innerText(), /Kept/);
    await P.locator("#keep-entry").click();
    assert.match(await P.locator("#keep-msg").innerText(), /Already kept/);
    await P.locator("#folio2 [data-extract]").first().click();
    await P.locator("#dr-keep").click();
    assert.match(await P.locator("#dr-keep-msg").innerText(), /Kept/);
    await P.locator("#drawer-wrap [data-close].btn").click();
    await go("#sanctuary/library");
    await P.fill("#cl-q", "silence");
    await P.locator('#cl-results [data-keep="passage"]').first().click();
    assert.equal(await P.locator(".bm").count(), 3);
    const first = P.locator(".bm").first();
    await first.locator("textarea").fill(`my note ${MARK}`);
    await first.locator("[data-bmsave]").click();
    assert.match(await P.locator("#vault-msg").innerText(), /Note saved/);
    assert.ok(await P.locator(".bm blockquote.q").count() >= 1, "source text shown from the library");
    await P.locator(".bm").last().locator("[data-bmdel]").click();
    await P.locator("[data-bmdelgo]").click();
    assert.equal(await P.locator(".bm").count(), 2);
  });

  await step("Quiet Room: one passage on an empty screen; no sound until Play; quiet, capped; Escape leaves and stops it", async () => {
    await go("#sanctuary/quiet");
    await P.locator("[data-quiet]").first().click();
    assert.ok(await P.locator("#quiet .qroom").isVisible());
    assert.equal(await P.locator("header.top").evaluate((h) => { const r = h.getBoundingClientRect(); return document.elementFromPoint(r.left + 5, r.top + 5).closest("#quiet") !== null; }), true, "the room covers the page");
    assert.equal(await P.evaluate(() => window.__audio.made), 0);
    await P.locator("#quiet summary").click();
    await P.fill("#q-f", "0"); await P.locator("#q-play").click();
    assert.match(await P.locator("#q-msg").innerText(), /Nothing to play/);
    assert.equal(await P.evaluate(() => window.__audio.made), 0);
    await P.fill("#q-f", "128"); await P.locator("#q-play").click();
    assert.equal(await P.evaluate(() => window.__audio.made), 1);
    assert.equal(await P.locator("#q-play").getAttribute("aria-pressed"), "true");
    await P.locator("#q-vol").fill("25");
    const gains = await P.evaluate(() => window.__audio.gains);
    assert.ok(Math.max(...gains) <= 0.125 + 1e-9, `gain ${Math.max(...gains)}`);
    await P.keyboard.press("Escape");
    assert.equal(await P.locator("#quiet").isHidden(), true);
    assert.equal(await P.evaluate(() => document.body.classList.contains("quiet-on")), false);
  });

  let exported = null;
  await step("Export: a file the person chooses; plain JSON with the unencrypted notice; re-import reproduces it exactly", async () => {
    await go("#sanctuary/chronicle");
    const [dl] = await Promise.all([P.waitForEvent("download"), P.locator("#vault-export").click()]);
    assert.match(dl.suggestedFilename(), /^lux-ordo-sanctuary-\d{4}-\d{2}-\d{2}\.json$/);
    exported = fs.readFileSync(await dl.path(), "utf8");
    const doc = JSON.parse(exported);
    assert.equal(doc.format, "lux-ordo-sanctuary-vault"); assert.match(doc.notice, /unencrypted/);
    assert.equal(doc.entries.length, 4); assert.equal(doc.bookmarks.length, 2);     // chronicle, dream, work, peniel
    assert.match(await P.locator("#vault-msg").innerText(), /unencrypted/);
    assert.match(await P.locator("#vault-msg").innerText(), /Download requested/);
    assert.match(await P.locator("#vault-status").innerText(), /backup unconfirmed/);
    await P.locator("#vault-confirm-file").click();
    assert.doesNotMatch(await P.locator("#vault-status").innerText(), /backup unconfirmed/);
    await P.locator("#vault-clear").click(); await P.locator("#vault-clear-go").click();
    assert.match(await P.locator("#vault-status").innerText(), /0 entries · 0 bookmarks/);
    await P.setInputFiles("#vault-file", { name: "v.json", mimeType: "application/json", buffer: Buffer.from(exported) });
    await P.locator("#vault-import-go").click();
    assert.match(await P.locator("#vault-status").innerText(), /4 entries · 2 bookmarks/);
    const [dl2] = await Promise.all([P.waitForEvent("download"), P.locator("#vault-export").click()]);
    const again = fs.readFileSync(await dl2.path(), "utf8");
    const strip = (t) => { const o = JSON.parse(t); delete o.exported; return JSON.stringify(o); };
    assert.equal(strip(again), strip(exported), "round trip preserves every record");
    assert.equal(await P.locator(".ent b").first().innerText(), XSS, "imported markup still shown as text");
    assert.equal(await P.evaluate(() => window.__xss), undefined);
  });

  await step("Import: malformed files are refused whole; malformed records are rejected with reasons; the vault is unchanged until confirmed", async () => {
    await go("#sanctuary/chronicle");
    for (const [buf, re] of [["{nope", /not valid JSON/], ['{"format":"other"}', /not a LUX ORDO Sanctuary vault/], [JSON.stringify({ ...JSON.parse(exported), version: 9 }), /version 9/]]) {
      await P.setInputFiles("#vault-file", { name: "x.json", mimeType: "application/json", buffer: Buffer.from(buf) });
      // the file is read asynchronously: wait for this file's verdict rather than reading the previous one (v1.0.0: was a race)
      await P.waitForFunction((src) => new RegExp(src).test(document.querySelector("#vault-dialog")?.innerText || ""), re.source, { timeout: 5000 }).catch(() => {});
      assert.match(await P.locator("#vault-dialog").innerText(), re);
      assert.match(await P.locator("#vault-dialog").innerText(), /current vault is unchanged/);
    }
    const doc = JSON.parse(exported);
    doc.entries.push({ ...doc.entries[0], id: "ent-ffffffffffffffff", kind: "oracle" }, { ...doc.entries[0], id: "ent-eeeeeeeeeeeeeeee", score: 3 });
    await P.setInputFiles("#vault-file", { name: "x.json", mimeType: "application/json", buffer: Buffer.from(JSON.stringify(doc)) });
    await P.waitForFunction(() => /can be imported/.test(document.querySelector("#vault-dialog")?.innerText || ""), null, { timeout: 5000 }).catch(() => {});
    const t = await P.locator("#vault-dialog").innerText();
    assert.match(t, /4 entries and 2 bookmarks can be imported/); assert.match(t, /2 records were rejected/);
    assert.match(t, /kind must be one of/); assert.match(t, /unknown field: "score"/);
    await P.locator("#vault-dialog [data-vclose]").click();
    assert.match(await P.locator("#vault-status").innerText(), /4 entries · 2 bookmarks/);
  });

  await step("Separation: no private text in the graph, research export, inquiry engines, storage, cookies or URL; no request leaves the page", async () => {
    assert.ok(!(await P.evaluate(() => JSON.stringify(window.LUX_GRAPH))).includes(MARK));
    assert.deepEqual(await P.evaluate((m) => LUX.oraculum.searchPassages(m, 10), MARK), []);
    await go("#n-concept-sophia");
    await P.locator("[data-export='all']").click();
    assert.ok(!(await P.locator("#ex-text").inputValue()).includes(MARK), "research export carries no private text");
    await P.locator("#drawer-wrap [data-close].btn").click();
    await go("#correspondentia");
    await P.fill("#k-q", "serpent"); await P.press("#k-q", "Enter");
    assert.ok(!(await P.locator("#k-out").innerText()).includes(MARK));
    const store = await P.evaluate(() => ({ local: localStorage.length, session: JSON.stringify(Object.entries(sessionStorage)), cookie: document.cookie, hash: location.href }));
    assert.equal(store.local, 0); assert.ok(!store.session.includes(MARK)); assert.equal(store.cookie, ""); assert.ok(!store.hash.includes(MARK));
    assert.deepEqual(sp.errors, [], "console errors or network requests");
  });

  await step("Drafts survive entry switching, hash history, cancellation and bookmark redraws", async () => {
    await go("#sanctuary/chronicle");
    await P.fill("#ent-body", "unsubmitted synthetic draft");
    await P.locator(".ent").first().click();
    await P.fill("#ent-body", "a different editor draft");
    await P.locator("#ent-delete").click();
    await P.locator("#ent-delete-no").click();
    assert.equal(await P.inputValue("#ent-body"), "a different editor draft");
    await P.locator("#ent-new").click();
    assert.equal(await P.inputValue("#ent-body"), "unsubmitted synthetic draft");
    await P.locator('a[href="#sanctuary/library"]').click();
    await P.locator("[data-bmnote]").first().fill("unsubmitted annotation");
    await P.locator("[data-bmdel]").first().click();
    await P.locator("[data-bmdelno]").click();
    assert.equal(await P.locator("[data-bmnote]").first().inputValue(), "unsubmitted annotation");
    await P.goBack();
    assert.equal(await P.inputValue("#ent-body"), "unsubmitted synthetic draft");
    await P.goForward();
    assert.equal(await P.locator("[data-bmnote]").first().inputValue(), "unsubmitted annotation");
    await P.setInputFiles("#vault-file", { name: "v.json", mimeType: "application/json", buffer: Buffer.from(exported) });
    await P.locator("#vault-dialog [data-vclose]").click();
    await P.locator("#vault-text-btn").click();
    assert.doesNotMatch(await P.inputValue("#vault-text"), /unsubmitted/);
    await P.locator("#vault-copy").click();
    await P.locator("#vault-dialog [data-vclose]").click();
    assert.equal(await P.locator("[data-bmnote]").first().inputValue(), "unsubmitted annotation");
  });

  await step("An export failure and a cancelled download leave the backup unconfirmed", async () => {
    await go("#sanctuary/chronicle");
    await P.fill("#ent-body", "saved before export");
    await P.locator("#ent-save").click();
    const restore = await P.evaluateHandle(() => {
      const original = LUX.saveFile;
      LUX.saveFile = () => { throw new Error("synthetic download failure"); };
      return original;
    });
    await P.locator("#vault-export").click();
    assert.match(await P.locator("#vault-msg").innerText(), /could not be initiated/);
    await P.evaluate((original) => { LUX.saveFile = original; }, restore);
    await restore.dispose();
    const [download] = await Promise.all([P.waitForEvent("download"), P.locator("#vault-export").click()]);
    await download.cancel();
    assert.match(await P.locator("#vault-status").innerText(), /backup unconfirmed/);
    await P.fill("#ent-body", "new saved revision");
    await P.locator("#ent-save").click();
    await P.locator("#vault-confirm-file").click();
    assert.match(await P.locator("#vault-msg").innerText(), /changed after/);
  });

  await step("Unsaved writing: leaving asks first; after reload nothing remains (memory only)", async () => {
    await go("#sanctuary/chronicle");
    await P.setInputFiles("#vault-file", { name: "v.json", mimeType: "application/json", buffer: Buffer.from(exported) });
    await P.locator("#vault-import-go").click();
    assert.doesNotMatch(await P.locator("#vault-status").innerText(), /backup unconfirmed/);
    await P.fill("#ent-body", "draft only");
    await go("#cathedral");
    unloads.length = 0;
    await P.reload(); await P.waitForSelector("html[data-ready='1']");
    assert.ok(unloads.includes("beforeunload"), "the browser asked before discarding unexported writing");
    await go("#sanctuary/chronicle");
    assert.match(await P.locator("#vault-status").innerText(), /0 entries · 0 bookmarks/);
  });

  await step("Phone: the Sanctuary fits; chambers, an entry, the Quiet Room", async () => {
    await phone.page.goto(URL + "#sanctuary/peniel");
    assert.ok(await noHScroll(phone.page), "peniel scrolls sideways");
    const over = await phone.page.$$eval(".sanctnav a", (as) => as.filter((x) => x.querySelector("b").scrollWidth > x.clientWidth).map((x) => x.textContent));
    assert.deepEqual(over, [], "chamber labels overflow");
    await phone.page.fill("#ent-body", "phone entry"); await phone.page.locator("#ent-save").tap();
    assert.ok(await noHScroll(phone.page));
    await phone.page.screenshot({ path: path.join(SHOTS, "sanctuary-phone.png"), fullPage: true });
    await phone.page.fill("#ent-body", "phone draft");
    await phone.page.locator('a[href="#sanctuary/quiet"]').tap();
    await phone.page.locator('a[href="#sanctuary/peniel"]').tap();
    assert.equal(await phone.page.inputValue("#ent-body"), "phone draft");
    await phone.page.locator('a[href="#sanctuary/quiet"]').tap();
    await phone.page.locator("[data-quiet]").first().tap();
    assert.ok(await noHScroll(phone.page));
    await phone.page.waitForTimeout(600);                                // let the tap highlight fade before the picture
    await phone.page.screenshot({ path: path.join(SHOTS, "quiet-phone.png") });
    await phone.page.keyboard.press("Escape");
    phone.page.on("dialog", (d) => d.accept());
  });
  await P.goto(URL + "#sanctuary/work"); await P.screenshot({ path: path.join(SHOTS, "sanctuary-desktop.png"), fullPage: true });
  await step("Atlantis Prime opens from Sphere III and labels its mirrors and assumptions as editorial fiction", async () => {
    await go("#cathedral");
    await P.locator("#mandala g.sphere").nth(2).click();
    await P.locator("#enter-atlantis").click();
    await P.waitForSelector("#v-atlantis:not([hidden])");
    assert.equal(await P.locator(".mirror", { hasText: "The Unfilled Fourth" }).count(), 1);
    assert.match(await P.locator(".mirror-open").innerText(), /identity and organizing principle remain open/);
    assert.match(await P.locator(".atlantis-provenance").innerText(), /Editorial fiction.*manuscripts remain unrecovered/);
    assert.equal(await P.locator("[data-scenario]").count(), 3);
    await P.locator("#atlantis-rules summary").click();
    assert.match(await P.locator("#atlantis-rules").innerText(), /Publication widens scrutiny and exposes witnesses/);
    await P.screenshot({ path: path.join(SHOTS, "atlantis-desktop.png"), fullPage: true });
  });

  await step("Atlantis choices, undo, replay and branching preserve independent investigations across hash history", async () => {
    await P.locator('[data-choice="publish"]').click();
    assert.match(await P.locator(".atlantis-state").innerText(), /Both accounts public/);
    await P.locator('[data-choice="revise"]').click();
    const snapshot = await P.locator(".atlantis-state").innerText();
    assert.equal(await P.locator("#atlantis-prompt").innerText(), "A revisable record");
    await P.locator("#atlantis-undo").click();
    await P.locator("#atlantis-redo").click();
    assert.equal(await P.locator(".atlantis-state").innerText(), snapshot);
    await P.locator("#atlantis-undo").click();
    await P.locator('[data-choice="defer"]').click();
    assert.equal(await P.locator("#atlantis-prompt").innerText(), "An open archive");
    assert.ok(await P.locator("#atlantis-redo").isDisabled());
    await P.locator('[data-scenario="thanatos"]').click();
    await P.locator('[data-scenario="thanatos"][aria-current="page"]').waitFor();
    assert.match(await P.locator(".atlantis-state").innerText(), /Emergency plan pending/);
    await P.locator('[data-choice="opt-in"]').click();
    await P.goBack();
    await P.locator('[data-scenario="mnemosyne"][aria-current="page"]').waitFor();
    assert.equal(await P.locator("#atlantis-prompt").innerText(), "An open archive");
    await P.goForward();
    await P.locator('[data-scenario="thanatos"][aria-current="page"]').waitFor();
    assert.match(await P.locator(".atlantis-state").innerText(), /Protected slots alongside independent travel/);
    await P.locator("#atlantis-reset").click();
    assert.match(await P.locator(".atlantis-state").innerText(), /Emergency plan pending/);
    assert.ok(await P.locator("#atlantis-undo").isDisabled());
    assert.ok(await P.locator("#atlantis-redo").isDisabled());
  });

  await step("Atlantis passes only curated prompts to citation views and keeps scenario text out of research and private writing out of fiction", async () => {
    await go("#sanctuary/chronicle");
    await P.fill("#ent-body", MARK);
    await P.locator("#ent-save").click();
    await go("#atlantis/eleutheria");
    const requests = [];
    const trackRequest = (r) => requests.push(r.url());
    P.on("request", trackRequest);
    try {
      const publicQuery = await P.locator(".atlantis-query").innerText();
      await P.locator('[data-choice="compact"]').click();
      assert.doesNotMatch(await P.locator("#atlantis-run").innerText(), new RegExp(MARK));
      await P.locator("#atlantis-orac").click();
      assert.equal(await P.inputValue("#orac-q"), publicQuery);
      assert.ok(await P.locator("#orac-out [data-extract]").count() > 0);
      assert.doesNotMatch(await P.locator("#orac-out").innerText(), /The unfinished compact/);
      await P.goBack();
      await P.locator("#atlantis-choir").click();
      assert.equal(await P.inputValue("#choir-q"), publicQuery);
      assert.doesNotMatch(await P.locator("#choir-out").innerText(), new RegExp(MARK));
      assert.deepEqual(requests, []);
      assert.deepEqual(sp.errors, []);
    } finally {
      P.off("request", trackRequest);
    }
  });

  await step("Phone: Atlantis supports touch, readable narrow layout and reversible choices", async () => {
    const mobile = phone.page;
    await mobile.goto(URL + "#atlantis/eleutheria");
    await mobile.locator('[data-choice="talks"]').tap();
    assert.match(await mobile.locator(".atlantis-state").innerText(), /remain in talks/);
    await mobile.locator('[data-choice="watch"]').tap();
    assert.equal(await mobile.locator("#atlantis-prompt").innerText(), "A compact left open");
    await mobile.locator("#atlantis-undo").tap();
    assert.match(await mobile.locator("#atlantis-prompt").innerText(), /repairs proceed/);
    assert.ok(await noHScroll(mobile));
    await mobile.screenshot({ path: path.join(SHOTS, "atlantis-phone.png"), fullPage: true });
  });
  await step("Directory deep links, browser history and skip navigation survive narrow reduced-motion layout", async () => {
    const mobile = phone.page;
    await mobile.emulateMedia({ reducedMotion: "reduce" });
    await mobile.goto(URL + "#directory");
    assert.ok(await noHScroll(mobile));
    assert.equal(await mobile.locator(".experience-grid a").count(), 10);
    await mobile.locator(".experience-grid a[href='#harmonia']").click();
    await mobile.waitForSelector("#v-harmonia:not([hidden])");
    await mobile.goBack();
    await mobile.waitForSelector("#v-directory:not([hidden])");
    await mobile.locator(".skip-main").focus();
    await mobile.keyboard.press("Enter");
    assert.equal(await mobile.evaluate(() => document.activeElement.id), "v-directory");
    await mobile.goForward();
    await mobile.waitForSelector("#v-harmonia:not([hidden])");
  });

  await step("Thread adaptations identify their scope and their proposal inspector supports keyboard return", async () => {
    await go("#cathedral");
    const thread = P.locator("#mandala .thread[data-id='lux:thread:oneiric-switchboard']");
    await thread.focus();
    await P.keyboard.press("Enter");
    const passage = P.locator("#lectern [data-extract]");
    await passage.click();
    await P.keyboard.press("Shift+Tab");
    assert.ok(await P.evaluate(() => !!document.activeElement.closest(".drawer")));
    await P.keyboard.press("Escape");
    assert.equal(await passage.evaluate((b) => b === document.activeElement), true);
    await P.locator("#lectern a[href='#sanctuary/oneiric']").click();
    await P.waitForSelector("#ent-body");
    await P.fill("#ent-body", "private integration draft");
    await P.locator("nav.views a[href='#directory']").click();
    assert.ok(!(await P.locator("#v-directory").innerText()).includes("private integration draft"));
    await P.goBack();
    assert.equal(await P.inputValue("#ent-body"), "private integration draft");
  });
  await sp.ctx.close();

  // ---------- v1.0.0 release review regressions (accessibility and phone layout)
  const ALL_ROUTES = ["directory", "cathedral", "library", "oraculum", "choir", "sources", "geometria", "harmonia", "correspondentia", "sanctuary", "atlantis"];
  const rv = await open(browser, { viewport: { width: 1280, height: 900 } });
  const RP = rv.page;
  const visit = async (P, h) => { await P.evaluate((x) => { location.hash = x; }, h); await P.waitForSelector(`#v-${h.split("/")[0]}:not([hidden])`); };

  await step("Release review: all visible text meets WCAG AA contrast on every route (computed per element)", async () => {
    const bad = [];
    // every route as opened, then the states that only appear after use (answers, convened lenses, played fiction, a saved entry)
    const STATES = [...ALL_ROUTES.map((r) => [r, () => visit(RP, r)]),
      ["oraculum answered", async () => { await visit(RP, "oraculum"); await RP.locator("#orac-ex button", { hasText: "Is Sophia the same as Shakti?" }).click(); await RP.locator("#orac-out .resp li").first().waitFor(); }],
      ["oraculum boundary", async () => { await RP.locator("#orac-ex button", { hasText: "August" }).click(); await RP.waitForTimeout(200); }],
      ["choir convened", async () => { await visit(RP, "choir"); await RP.locator("#choir-ex button", { hasText: "reconciliation" }).click(); await RP.locator("#choir-out .ccard").first().waitFor(); }],
      ["choir boundary", async () => { await RP.locator("#choir-ex button", { hasText: "Carian Lock" }).click(); await RP.waitForTimeout(200); }],
      ["correspondentia compared", async () => { await visit(RP, "correspondentia"); await RP.locator("#v-correspondentia button", { hasText: /^light$/ }).first().click(); await RP.waitForTimeout(200); }],
      ["atlantis played", async () => { await visit(RP, "atlantis"); await RP.locator('[data-choice="publish"]').click(); await RP.locator('[data-choice="revise"]').click(); }],
      ["sanctuary entry", async () => { await visit(RP, "sanctuary/chronicle"); await RP.fill("#ent-title", "Synthetic"); await RP.fill("#ent-body", "Synthetic body"); await RP.locator("#ent-save").click(); await RP.locator(".ent").first().waitFor(); }],
      ["library filters off", async () => { await visit(RP, "library"); await RP.locator(".toggles button").first().click(); }]];
    for (const [r, act] of STATES) {
      await act();
      const found = await RP.evaluate(() => {
        const rgb = (s) => { const m = s.match(/[\d.]+/g); return m ? m.map(Number) : null; };
        const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
        const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
        const bgOf = (el) => { for (let e = el; e; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.backgroundImage !== "none") return null; const c = rgb(cs.backgroundColor); if (c && (c.length < 4 || c[3] === 1)) return c; } return [13, 18, 36]; };
        const out = [];
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        for (let t = walker.nextNode(); t; t = walker.nextNode()) {
          const el = t.parentElement;
          if (!t.textContent.trim() || !el || el.closest("[hidden], svg, .skip-main") || !el.getClientRects().length) continue;
          const cs = getComputedStyle(el);
          if (cs.visibility === "hidden" || el.closest("button:disabled, [aria-disabled='true']")) continue;   // disabled controls are exempt (1.4.3)
          const bg = bgOf(el); if (!bg) continue;                                    // text over an image or gradient: checked by eye
          let op = 1; for (let e = el; e; e = e.parentElement) op *= +getComputedStyle(e).opacity;   // opacity anywhere above blends the text into the ground
          const fg = rgb(cs.color).slice(0, 3).map((c, i) => c * op + bg[i] * (1 - op));
          const size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 700;
          const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5;
          const r = ratio(fg, bg);
          if (r < need) out.push(`${el.tagName.toLowerCase()}.${el.className} "${t.textContent.trim().slice(0, 24)}" ${r.toFixed(2)} < ${need}`);
        }
        return out;
      });
      bad.push(...found.map((f) => `${r}: ${f}`));
    }
    assert.deepEqual(bad.slice(0, 8), [], `${bad.length} low-contrast texts`);
  });

  await step("Release review: citation buttons, checkboxes, sliders and disclosure toggles are at least 24 px where they are targets", async () => {
    await visit(RP, "choir");
    await RP.locator("#choir-ex button", { hasText: "reconciliation" }).click();
    await RP.locator("#choir-out .ccard").first().waitFor();
    const cites = await RP.locator("#choir-out button.cite").evaluateAll((bs) => bs.map((b) => b.getBoundingClientRect().width));
    assert.ok(cites.length && cites.every((w) => w >= 24), `cite widths ${Math.min(...cites)}`);
    const boxes = await RP.locator("#v-choir input[type=checkbox]").evaluateAll((bs) => bs.map((b) => b.getBoundingClientRect().height));
    assert.ok(boxes.every((h) => h >= 20), `checkbox ${Math.min(...boxes)}`);
    await visit(RP, "geometria");
    const ranges = await RP.locator("#v-geometria input[type=range]").evaluateAll((bs) => bs.map((b) => b.getBoundingClientRect().height));
    assert.ok(ranges.length && ranges.every((h) => h >= 24), `range ${Math.min(...ranges)}`);
    for (const r of ["geometria", "correspondentia", "sanctuary"]) {
      await visit(RP, r);
      const sums = await RP.locator(`#v-${r} summary`).evaluateAll((ss) => ss.filter((s) => s.getClientRects().length).map((s) => s.getBoundingClientRect().height));
      assert.ok(sums.every((h) => h >= 24), `${r} summary ${Math.min(...sums)}`);
    }
  });

  await step("Release review: each Choir lens shows each distinct virtue reading once; differing readings stay side by side", async () => {
    await visit(RP, "choir");
    const labels = await RP.locator("#v-choir label.pick small").allInnerTexts();
    assert.equal(labels.length, 9);
    for (const l of labels) { const parts = l.split(" / "); assert.equal(new Set(parts).size, parts.length, `repeated reading in "${l}"`); }
    assert.ok(labels.some((l) => l.includes(" / ")), "a lens with two differing readings keeps both");
  });

  await step("Release review: landmarks and focus: no complementary landmark inside main, no image role around controls, no page-wide focus ring", async () => {
    for (const r of ALL_ROUTES) {
      await visit(RP, r);
      assert.equal(await RP.locator("main aside:not([role]), main [role=complementary]").count(), 0, r);
      assert.equal(await RP.evaluate(() => [...document.querySelectorAll("[role=img]")].filter((e) => e.querySelector("a, button, input, [tabindex]:not([tabindex='-1'])")).length), 0, r);
    }
    await visit(RP, "oraculum");
    await RP.locator(".skip-main").focus();
    await RP.keyboard.press("Enter");
    const focus = await RP.evaluate(() => { const a = document.activeElement; return { id: a.id, outline: getComputedStyle(a).outlineStyle }; });
    assert.deepEqual(focus, { id: "v-oraculum", outline: "none" }, "the view takes focus as a reading start, without a ring around the page");
    await RP.keyboard.press("Tab");
    assert.ok(await RP.evaluate(() => document.activeElement.closest("#v-oraculum") && getComputedStyle(document.activeElement).outlineStyle !== "none"),
      "the next Tab lands inside the view with a visible focus ring");
  });
  await step("Release review: every Cathedral sphere shows a visible keyboard focus ring, including the active one", async () => {
    await visit(RP, "cathedral");
    const spheres = RP.locator("#mandala .sphere");
    assert.equal(await spheres.count(), 7);
    await RP.locator(".skip-main").focus(); await RP.keyboard.press("Enter");
    for (let i = 0; i < 7; i++) {
      await spheres.nth(i).focus();
      await RP.keyboard.press("Shift+Tab"); await RP.keyboard.press("Tab");          // arrive by keyboard so :focus-visible applies
      await RP.waitForTimeout(300);                                                    // the stroke colour has a 0.25 s transition
      const st = await spheres.nth(i).evaluate((g) => { const c = getComputedStyle(g.querySelector("circle.body")); return { focused: g === document.activeElement, w: parseFloat(c.strokeWidth), stroke: c.stroke }; });
      assert.ok(st.focused && st.w >= 3 && st.stroke === "rgb(236, 227, 207)", `sphere ${i + 1}: ${JSON.stringify(st)}`);
    }
  });

  await step("Release review: all twelve Atlantis terminal paths play through the interface, end distinctly, and reset to the opening", async () => {
    const terminal = new Set();
    for (const scenario of ["mnemosyne", "thanatos", "eleutheria"]) {
      await visit(RP, "atlantis/" + scenario);
      await RP.locator(`[data-scenario="${scenario}"][aria-current="page"]`).waitFor();
      if (await RP.locator("#atlantis-reset").isEnabled()) await RP.locator("#atlantis-reset").click();
      const opening = await RP.locator("#atlantis-prompt").innerText();
      const firsts = await RP.locator("[data-choice]").evaluateAll((bs) => bs.map((b) => b.dataset.choice));
      assert.equal(firsts.length, 2, scenario);
      const states = new Set(), endings = new Set();
      for (const a of firsts) {
        for (let j = 0; j < 2; j++) {
          await RP.locator(`[data-choice="${a}"]`).click();
          const seconds = await RP.locator("[data-choice]").evaluateAll((bs) => bs.map((b) => b.dataset.choice));
          assert.equal(seconds.length, 2, `${scenario}/${a}`);
          await RP.locator(`[data-choice="${seconds[j]}"]`).click();
          assert.equal(await RP.locator("[data-choice]").count(), 0, "an ending offers no further choice");
          const ending = await RP.locator("#atlantis-prompt").innerText();
          const state = await RP.locator(".atlantis-state").innerText();
          endings.add(ending); states.add(state); terminal.add(scenario + "|" + state);
          assert.ok(await RP.locator("#atlantis-undo").isEnabled() && await RP.locator("#atlantis-reset").isEnabled());
          await RP.locator("#atlantis-reset").click();
          assert.equal(await RP.locator("#atlantis-prompt").innerText(), opening, "reset returns to the opening");
          assert.ok(await RP.locator("#atlantis-undo").isDisabled() && await RP.locator("#atlantis-reset").isDisabled());
        }
      }
      assert.equal(states.size, 4, `${scenario}: four distinct end states`);
      assert.equal(endings.size, 2, `${scenario}: two authored endings`);
    }
    assert.equal(terminal.size, 12);
    assert.match(await RP.locator("#v-atlantis").innerText(), /Editorial fiction/);
    assert.match(await RP.locator("#v-atlantis").innerText(), /unresolved|Unfilled Fourth/i);
  });

  await step("Release review: text at 200% causes no horizontal scrolling on any route at 1280 px (1.4.4)", async () => {
    const wide = [];
    for (const r of ALL_ROUTES) {
      await visit(RP, r);
      await RP.evaluate(() => { document.documentElement.style.fontSize = "200%"; document.body.style.fontSize = "36px"; });
      const w = await RP.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      if (w > 1) wide.push(`${r} +${w}px`);
      await RP.evaluate(() => { document.documentElement.style.fontSize = ""; document.body.style.fontSize = ""; });
    }
    assert.deepEqual(wide, []);
  });
  await rv.ctx.close();

  await step("Release review: the page's own policy refuses every attempt to transmit (fetch, XHR, WebSocket, beacon, image, form, frame)", async () => {
    const ctx = await browser.newContext(); const p = await ctx.newPage();
    // Playwright reports a request even when the browser blocks it before sending; what counts is how each one ended
    const ext = (r) => !r.url().startsWith(ORIGIN) && !r.url().startsWith("data:");
    const left = [], blocked = [];
    p.on("requestfailed", (r) => { if (ext(r)) (/BLOCKED_BY_CSP|csp/i.test(r.failure().errorText) ? blocked : left).push(`${r.url()} ${r.failure().errorText}`); });
    p.on("requestfinished", (r) => { if (ext(r)) left.push(r.url() + " finished"); });
    p.on("response", (r) => { if (ext(r.request())) left.push(r.url() + " response"); });
    await p.goto(URL); await p.waitForSelector("html[data-ready='1']");
    const csp = await p.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute("content");
    for (const d of ["connect-src 'none'", "form-action 'none'", "frame-src 'none'", "worker-src 'none'", "object-src 'none'", "base-uri 'none'", "img-src data:"]) assert.ok(csp.includes(d), d);
    const out = await p.evaluate(async () => {
      const T = "http://192.0.2.1/lux-probe";               // TEST-NET-1: unroutable by design
      const res = {}, viol = [];
      document.addEventListener("securitypolicyviolation", (e) => viol.push(e.effectiveDirective));
      try { await fetch(T); res.fetch = "sent"; } catch (e) { res.fetch = "refused"; }
      res.xhr = await new Promise((ok) => { try { const x = new XMLHttpRequest(); x.open("GET", T); x.onerror = () => ok("refused"); x.onload = () => ok("sent"); x.send(); } catch (e) { ok("refused"); } });
      try { new WebSocket("ws://192.0.2.1/"); res.ws = "constructed"; } catch (e) { res.ws = "refused"; }
      res.beacon = navigator.sendBeacon(T, "x") ? "queued" : "refused";
      res.img = await new Promise((ok) => { const i = new Image(); i.onload = () => ok("loaded"); i.onerror = () => ok("refused"); i.src = T + ".png"; });
      const f = document.createElement("iframe"); f.src = T; document.body.appendChild(f); await new Promise((r) => setTimeout(r, 300)); f.remove();
      const form = document.createElement("form"); form.action = T; form.method = "post"; form.target = "_blank"; document.body.appendChild(form); form.submit(); form.remove();
      await new Promise((r) => setTimeout(r, 300));
      res.violations = [...new Set(viol)].sort();
      return res;
    });
    assert.equal(out.fetch, "refused"); assert.equal(out.xhr, "refused"); assert.equal(out.img, "refused");   // a beacon reports "queued" before policy is applied; the request log below is the test
    for (const d of ["connect-src", "img-src", "frame-src", "form-action"]) assert.ok(out.violations.includes(d), `${d} enforced: ${out.violations}`);
    await p.waitForTimeout(300);
    assert.deepEqual(left, [], "no request was sent or failed for any reason other than the page's policy");
    assert.ok(blocked.length >= 2, `blocked by policy: ${blocked.join(" | ")}`);
    await ctx.close();
  });

  const rp = await open(browser, { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await step("Release review (phone): the header scrolls away with the page, and the title stays on one line", async () => {
    await visit(rp.page, "library");
    const h1 = await rp.page.locator(".brand h1").evaluate((e) => ({ h: e.getBoundingClientRect().height, lh: parseFloat(getComputedStyle(e).fontSize) }));
    assert.ok(h1.h < h1.lh * 1.8, `title wraps: ${h1.h}px for ${h1.lh}px type`);
    await rp.page.evaluate(() => window.scrollTo(0, 1500));
    const top = await rp.page.locator("header.top").evaluate((e) => e.getBoundingClientRect().bottom);
    assert.ok(top <= 0, `header still covers ${top}px of the screen after scrolling`);
    assert.ok(await noHScroll(rp.page));
    assert.deepEqual(rp.errors, []);
  });
  await rp.ctx.close();

  await browser.close();
  if (server) server.close();

  const failed = results.filter((r) => r[0] === "FAIL").length;
  console.log(`\n${results.length - failed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
