#!/usr/bin/env node
// Build LUX ORDO OS: validate the graph, then write dist/.
//   dist/index.html  dist/app.css  dist/app.js  dist/graph.js   (open index.html directly; no server needed)
//   dist/graph.json                                              (the same bundle as plain JSON)
// The build refuses to write anything if validation finds an error.
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { ROOT, load, validate, bundle } from "./lib/graph.mjs";

const g = load();
const { errors, warnings } = validate(g);
for (const w of warnings) console.warn("warning:", w);
if (errors.length) {
  console.error(errors.map((e) => "error: " + e).join("\n"));
  console.error(`\n${errors.length} validation error(s); nothing written.`);
  process.exit(1);
}
const data = bundle(g);
const slugs = new Set();
for (const n of data.nodes) {
  const s = "n-" + n.id.replace(/[^A-Za-z0-9]+/g, "-").replace(/-+$/, "");
  if (slugs.has(s)) { console.error(`error: node link name collides: ${s}`); process.exit(1); }
  slugs.add(s);
}

const out = join(ROOT, "dist");
mkdirSync(out, { recursive: true });
const json = JSON.stringify(data);
// "</" is escaped so the data can never close a <script> element early.
writeFileSync(join(out, "graph.js"), "window.LUX_GRAPH=" + json.replace(/<\//g, "<\\/") + ";\n");
writeFileSync(join(out, "graph.json"), JSON.stringify(data, null, 1) + "\n");

const src = join(ROOT, "app", "src");
const js = readdirSync(join(src, "js")).filter((f) => f.endsWith(".js")).sort()
  .map((f) => `/* ---- ${f} ---- */\n` + readFileSync(join(src, "js", f), "utf8")).join("\n");
writeFileSync(join(out, "app.js"), js);
writeFileSync(join(out, "app.css"), readFileSync(join(src, "styles.css"), "utf8"));
const tpl = readFileSync(join(src, "index.html"), "utf8");
// The template is a body fragment; the document skeleton is added here so dist/index.html is
// complete on its own (charset, phone viewport) when opened straight from disk.
const page = tpl
  .replace("<!--STYLE-->", '<link rel="stylesheet" href="app.css">')
  .replace("<!--SCRIPTS-->", '<script src="graph.js"></script>\n<script src="app.js"></script>');
writeFileSync(join(out, "index.html"), `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
${page}`);

const s = data.stats;
console.log(`built dist/: ${s.nodes} nodes, ${s.edges} edges, ${s.extracts} passages, ${s.sources} sources, ${s.interpretations} versioned interpretations`);
console.log(`graph.js ${(Buffer.byteLength(json) / 1024).toFixed(0)} KB`);
