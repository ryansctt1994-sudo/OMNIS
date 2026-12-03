#!/usr/bin/env node
// HERMETIC AXIS from the command line, over the same engine files the app uses.
//   npm run axis -- compare light        (CORRESPONDENTIA)
//   npm run axis -- interval 256 3/2     (HARMONIA)
//   npm run axis -- construct ninefold   (GEOMETRIA: vesica-piscis, flower-of-life, pentagram, hexagram, ninefold, mandala-144, platonic-solids)
import { loadFactory, plain } from "./lib/engines.mjs";
import { graphBundle } from "./oraculum.mjs";

export function axis(graph) {
  const sb = {};
  const createOraculum = loadFactory("45-oraculum-engine.js", sb);
  const O = createOraculum(graph);
  const M = loadFactory("70-axis-math.js", sb)();
  const K = loadFactory("71-correspondentia-engine.js", sb)(graph, O);
  const C = M.constructions;
  const construct = { "vesica-piscis": C.vesica, "flower-of-life": () => C.flower(2), "seed-of-life": () => C.flower(1), pentagram: C.pentagram,
                      hexagram: C.hexagram, ninefold: C.ninefold, "mandala-144": C.mandala144, "platonic-solids": M.solids };
  return { compare: plain(K.compare), SYMBOLS: [...K.SYMBOLS], math: M, construct: Object.fromEntries(Object.entries(construct).map(([k, f]) => [k, plain(f)])),
           interval: plain(M.interval), frequency: plain(M.frequency), harmoniaChecks: plain(M.harmoniaChecks), ENGINE: K.ENGINE };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [cmd, ...rest] = process.argv.slice(2);
  const A = axis(graphBundle());
  let r;
  try {
  if (cmd === "compare") r = A.compare(rest.join(" "));
  else if (cmd === "interval") r = A.interval(+rest[0], rest[1]);
  else if (cmd === "frequency") r = A.frequency(+rest[0]);
  else if (cmd === "construct" && A.construct[rest[0]]) r = A.construct[rest[0]]();
  else { console.error("usage: node tools/axis.mjs compare <symbol> | interval <hz> <p/q> | frequency <hz> | construct <id>"); process.exit(2); }
  } catch (e) { console.error(`axis: ${e.message}`); process.exit(2); }
  console.log(JSON.stringify(r, (k, v) => (k === "shapes" || k === "vertices" || k === "edges" ? undefined : v), 1));
}
