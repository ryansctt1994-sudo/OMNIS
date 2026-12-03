#!/usr/bin/env node
// The Council of Nine from the command line, over the same engine files the app uses.
//   npm run choir -- "Can reconciliation preserve freedom without abandoning justice?"
//   npm run choir -- --orders thrones,seraphim --json "..."
import { readFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";
import { ROOT } from "./lib/graph.mjs";
import { graphBundle } from "./oraculum.mjs";

export function choir(graph) {
  const sandbox = { module: { exports: {} } };
  vm.runInNewContext(readFileSync(join(ROOT, "app/src/js/45-oraculum-engine.js"), "utf8"), sandbox, { filename: "45-oraculum-engine.js" });
  const createOraculum = sandbox.module.exports;
  sandbox.module = { exports: {} };
  vm.runInNewContext(readFileSync(join(ROOT, "app/src/js/47-choir-engine.js"), "utf8"), sandbox, { filename: "47-choir-engine.js" });
  const c = sandbox.module.exports(graph, createOraculum(graph));
  const plain = (f) => (...a) => JSON.parse(JSON.stringify(f(...a)));
  return { convene: plain(c.convene), LENSES: JSON.parse(JSON.stringify(c.LENSES)), ENGINE: c.ENGINE };
}

function render(r) {
  const L = [`CHOIR · ${r.question}`, ""];
  const refs = (cs) => (cs || []).map((n) => `[${n}]`).join("");
  for (const m of r.method) L.push(`${m.text} ${refs(m.cites)}`);
  L.push("");
  if (r.boundary) { L.push("Boundary: " + r.boundary, ""); for (const s of r.limits || []) L.push(`  ${s.text} ${refs(s.cites)}`); L.push(""); }
  for (const p of r.perspectives) {
    const lens = p.lens;
    L.push(`${p.label} · ${p.triad} · ${lens.virtue.variants.map((v) => v.value).join(" / ")} · shadow ${lens.shadow.variants.map((v) => v.value).join(" / ")} · “${lens.covenant}” ${refs(lens.cites)}`);
    if (p.status === "abstains") { L.push(`  abstains: ${p.text}`, ""); continue; }
    for (const i of p.reading) L.push(`  reads: ${i.text}`);
    L.push(`  shadow: ${p.shadow.prompt}`);
    for (const s of p.shadow.passages) L.push(`    ${s.text}`);
    if (p.shadow.empty) L.push(`    ${p.shadow.empty}`);
    L.push("");
  }
  const block = (t, xs) => { if (xs.length) { L.push(t); for (const x of xs) L.push(`  ${x.text} ${refs(x.cites)}`); L.push(""); } };
  block("Complementary", r.complementary); block("Tensions", r.tensions); block("Disagreements", r.disagreements); block("Unresolved", r.unresolved);
  if (r.passages.length) { L.push("Passages"); for (const p of r.passages) L.push(`  [${p.n}] ${p.source_title} · ${p.locator}\n      “${p.quote}”${p.fidelity === "shortened" ? "…" : ""}`); L.push(""); }
  for (const n of r.notes) L.push("Note: " + n);
  L.push("", "SILENT THRONE: the throne is empty. You decide.");
  return L.join("\n");
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const args = process.argv.slice(2);
  const json = args.includes("--json");
  const oi = args.indexOf("--orders");
  const orders = oi >= 0 ? (args[oi + 1] || "").split(",").filter(Boolean) : undefined;   // omitted = all nine
  const q = args.filter((a, i) => a !== "--json" && (oi < 0 || (i !== oi && i !== oi + 1))).join(" ");
  if (!q) { console.error('usage: node tools/choir.mjs [--json] [--orders a,b] "question"'); process.exit(2); }
  const r = choir(graphBundle()).convene(q, orders === undefined ? {} : { orders });
  console.log(json ? JSON.stringify(r, null, 1) : render(r));
}
