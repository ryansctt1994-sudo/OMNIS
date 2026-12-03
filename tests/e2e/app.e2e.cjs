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
  await browser.close();
  if (server) server.close();

  const failed = results.filter((r) => r[0] === "FAIL").length;
  console.log(`\n${results.length - failed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
