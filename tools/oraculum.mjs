#!/usr/bin/env node
// ORACULUM from the command line, over the same graph and the same engine file the app uses.
//   npm run ask -- "Is Sophia the same as Shakti?"
//   npm run ask -- --json "What is the Golden Thread?"
import { readFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";
import { ROOT, load, validate, bundle } from "./lib/graph.mjs";

export function engine(graph) {
  const code = readFileSync(join(ROOT, "app/src/js/45-oraculum-engine.js"), "utf8");
  const sandbox = { module: { exports: {} } };
  vm.runInNewContext(code, sandbox, { filename: "45-oraculum-engine.js" });
  const o = sandbox.module.exports(graph);
  // results cross back out of the sandbox as plain data
  const plain = (f) => (...a) => JSON.parse(JSON.stringify(f(...a)));
  return { ask: plain(o.ask), scoreNodes: plain(o.scoreNodes), searchPassages: plain(o.searchPassages), boundaryKinds: plain(o.boundaryKinds), spanQuote: plain(o.spanQuote), ENGINE: o.ENGINE };
}

export function graphBundle() {
  const g = load();
  const { errors } = validate(g);
  if (errors.length) throw new Error(`graph has ${errors.length} validation error(s); run npm run build`);
  return bundle(g);
}

function render(r) {
  const L = [];
  L.push(`ORACULUM · ${r.question}`, "");
  if (r.boundary) L.push("Boundary: " + r.boundary, "");
  L.push("Read as: " + r.intent.join(", ") + (r.anchors.length ? " · about " + r.anchors.map((a) => `${a.label} [${a.id}]`).join(", ") : ""), "");
  if (r.response.length) { L.push("Response"); for (const s of r.response) L.push(`  ${s.text} ${s.cites.map((n) => `[${n}]`).join("")}`); L.push(""); }
  if (r.contradictions.length) {
    L.push("Competing readings and contradictions");
    for (const c of r.contradictions) {
      if (c.kind === "versioned_reading") { L.push(`  ${c.question} (${c.resolution})`); for (const v of c.variants) L.push(`    - ${v.value} — ${v.version} [${v.cites[0]}]`); }
      else L.push(`  ${c.kind.replace(/_/g, " ")}: ${c.text} ${(c.cites || []).map((n) => `[${n}]`).join("")}`);
    }
    L.push("");
  }
  if (r.paths.length) { L.push("Paths"); for (const p of r.paths) { L.push("  " + p.text); for (const s of p.steps) L.push(`    → ${s.text} ${s.cites.map((n) => `[${n}]`).join("")}`); } L.push(""); }
  if (r.editorial.length) { L.push("Editorial links (not established)"); for (const e of r.editorial) L.push("  " + e.text); L.push(""); }
  if (r.unresolved.length) { L.push("Unresolved"); for (const u of r.unresolved) L.push("  " + u.text); L.push(""); }
  if (r.passages.length) { L.push("Passages"); for (const p of r.passages) L.push(`  [${p.n}] ${p.source_title} · ${p.locator}${p.sha256 ? " · sha256 " + p.sha256.slice(0, 12) + "…" : ""}\n      “${p.quote}”${p.fidelity === "shortened" ? "… (shortened: literal opening)" : ""}`); L.push(""); }
  for (const n of r.notes) L.push("Note: " + n);
  return L.join("\n");
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const args = process.argv.slice(2);
  const json = args.includes("--json");
  const q = args.filter((a) => a !== "--json").join(" ");
  if (!q) { console.error('usage: node tools/oraculum.mjs [--json] "question"'); process.exit(2); }
  const r = engine(graphBundle()).ask(q);
  console.log(json ? JSON.stringify(r, null, 1) : render(r));
}
