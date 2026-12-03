#!/usr/bin/env node
// Build LUX ORDO OS: validate the graph, then write dist/.
//   dist/index.html  dist/app.css  dist/app.js  dist/graph.js   (open index.html directly; no server needed)
//   dist/graph.json                                              (the same bundle as plain JSON)
// The build refuses to write anything if validation finds an error.
import { readFileSync, writeFileSync, mkdirSync, readdirSync, copyFileSync } from "node:fs";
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
// Fonts are bundled (OFL 1.1) so the app makes no network request at all.
writeFileSync(join(out, "app.css"), readFileSync(join(src, "fonts.css"), "utf8") + "\n" + readFileSync(join(src, "styles.css"), "utf8"));
mkdirSync(join(out, "fonts"), { recursive: true });
for (const f of readdirSync(join(src, "fonts"))) copyFileSync(join(src, "fonts", f), join(out, "fonts", f));
const tpl = readFileSync(join(src, "index.html"), "utf8")
  .replace("<!--STYLE-->", '<link rel="stylesheet" href="app.css">')
  .replace("<!--SCRIPTS-->", '<script src="graph.js"></script>\n<script src="app.js"></script>');
const [head, body] = tpl.split("<!--BODY-->");
if (body === undefined) throw new Error("app/src/index.html lost its <!--BODY--> marker");
// v1.0.0: the browser itself refuses every connection, form, frame, worker, plugin and external image, so "nothing leaves
// the page" does not rest on the code alone. Only directives that need no 'self' are used, because file:// origins differ
// between browsers. The artifact fragment gets none: its host owns the document and its headers.
const CSP = "connect-src 'none'; form-action 'none'; frame-src 'none'; child-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; img-src data:; media-src 'none'; manifest-src 'none'";
// dist/index.html: a complete, well-formed document for opening straight from disk.
writeFileSync(join(out, "index.html"), `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="${CSP}">
${head.trim()}
</head>
<body>
${body.trim()}
</body>
</html>
`);
// dist/artifact/index.html: the same page as a body fragment, for hosts that add their own
// document skeleton (the claude.ai artifact service does). Publishing the full document there
// nested one document inside another.
mkdirSync(join(out, "artifact"), { recursive: true });
writeFileSync(join(out, "artifact", "index.html"), `${head.trim()}\n${body.trim()}\n`);

const s = data.stats;
console.log(`built dist/: ${s.nodes} nodes, ${s.edges} edges, ${s.extracts} passages, ${s.sources} sources, ${s.interpretations} versioned interpretations`);
console.log(`graph.js ${(Buffer.byteLength(json) / 1024).toFixed(0)} KB`);
