// v0.4 baseline: every record of the v0.4 graph (commit a77f2c0) survives unchanged. Run with: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { ROOT, load, bundle } from "../tools/lib/graph.mjs";

const base = JSON.parse(readFileSync(join(ROOT, "tests/baseline/v0.4-graph.json"), "utf8"));
const g = bundle(load());
const canon = (v) => JSON.stringify(v, (k, x) => x && typeof x === "object" && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, x[k]])) : x);
const h = (v) => createHash("sha256").update(canon(v)).digest("hex");

test("v0.4 baseline: no node, link, passage, source or versioned reading was changed or dropped", () => {
  for (const kind of ["nodes", "edges", "extracts", "sources", "interpretations"]) {
    const now = new Map(g[kind].map((r) => [r.id, r]));
    for (const [id, digest] of Object.entries(base[kind])) {
      assert.ok(now.has(id), `${kind}: ${id} dropped`);
      // strict: a future release that must amend a v0.4 record replaces this baseline deliberately, with the reason in its history
      assert.equal(h(now.get(id)), digest, `${kind}: ${id} changed`);
    }
  }
  assert.equal(h(g.vocab), base.vocab, "controlled vocabularies changed");
});
