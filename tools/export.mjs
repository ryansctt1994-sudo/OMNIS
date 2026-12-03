#!/usr/bin/env node
// Export the graph, or the neighbourhood of one entry, as JSON with full provenance.
//
//   npm run export                              whole graph to stdout
//   npm run export -- --out graph.json          whole graph to a file
//   npm run export -- --node concept:sophia --depth 2 --out sophia.json
//
// Every exported link keeps its locator, register, relationship, evidence and canon standing;
// the passages it cites and their sources travel with it. Nothing from the excluded layer is included.
import { writeFileSync } from "node:fs";
import { load, validate, neighbourhood, bundle } from "./lib/graph.mjs";

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
if (args.includes("--help") || args.includes("-h")) {
  console.log("usage: node tools/export.mjs [--node <id>] [--depth <n>] [--out <file>]");
  process.exit(0);
}

const g = load();
const { errors } = validate(g);
if (errors.length) { console.error(`refusing to export: ${errors.length} validation error(s). Run npm run build to see them.`); process.exit(1); }
const full = bundle(g);

let data = full;
const focus = opt("--node");
if (focus) {
  if (!g.nodes.some((n) => n.id === focus)) { console.error(`no entry with id ${focus}`); process.exit(1); }
  const depth = Math.max(1, Number(opt("--depth", 1)) || 1);
  const nb = neighbourhood(g, focus, depth);
  const ids = new Set(nb.nodes), edgeIds = new Set(nb.edges.map((e) => e.id));
  const edges = full.edges.filter((e) => edgeIds.has(e.id));
  const nodes = full.nodes.filter((n) => ids.has(n.id));
  const xs = new Set();
  nodes.forEach((n) => n.refs.forEach((r) => xs.add(r.extract)));
  edges.forEach((e) => { xs.add(e.locator.extract); (e.locator.also || []).forEach((a) => xs.add(a)); });
  const interpretations = full.interpretations.filter((i) => ids.has(i.subject) || edgeIds.has(i.subject));
  interpretations.forEach((i) => i.variants.forEach((v) => xs.add(v.extract)));
  const extracts = full.extracts.filter((x) => xs.has(x.id));
  const srcs = new Set(extracts.map((x) => x.source));
  data = { format: full.format, scope: "neighbourhood", focus, depth, vocab: full.vocab,
           sources: full.sources.filter((s) => srcs.has(s.id)), nodes, edges, interpretations, extracts };
}

const text = JSON.stringify(data, null, 1) + "\n";
const out = opt("--out");
if (out) {
  writeFileSync(out, text);
  console.error(`wrote ${out}: ${data.nodes.length} entries, ${data.edges.length} links, ${data.extracts.length} passages`);
} else process.stdout.write(text);
