import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { loadFactory, plain } from "../tools/lib/engines.mjs";
import { engine, graphBundle } from "../tools/oraculum.mjs";
import { choir } from "../tools/choir.mjs";

const A = loadFactory("86-atlantis-engine.js");
const replay = plain(A.replay);

test("every Atlantis path is deterministic, preserves prior decisions and reaches distinct state", () => {
  for (const scenario of A.scenarios) {
    const { id, steps } = scenario;
    const outcomes = new Set();
    const endings = new Set();
    const start = replay(id);
    assert.equal(start.ending, null);
    assert.equal(start.decisions.length, 0);
    for (const first of steps[0].choices) {
      const midpoint = replay(id, [first.id]);
      assert.deepEqual(midpoint.state, { ...start.state, ...first.effect });
      for (const second of steps[1].choices) {
        const path = [first.id, second.id];
        const finish = replay(id, path);
        assert.deepEqual(finish, replay(id, path));
        assert.equal(finish.step, null);
        assert.equal(finish.ending, second.ending);
        assert.deepEqual(finish.state, { ...midpoint.state, ...second.effect });
        assert.deepEqual(finish.decisions.map((c) => c.id), path);
        outcomes.add(JSON.stringify(finish.state));
        endings.add(finish.ending);
        assert.deepEqual(replay(id, path.slice(0, -1)), midpoint);
        assert.deepEqual(replay(id, []), start);
      }
    }
    assert.equal(outcomes.size, 4);
    assert.equal(endings.size, 2);
    assert.ok([...endings].some((name) => /open|unsettled/i.test(name)));
  }
});

test("the reducer rejects choices in the wrong scenario or phase, after an ending, and from invalid input", () => {
  const allIds = A.scenarios.flatMap((s) => s.steps.flatMap((step) => step.choices.map((c) => c.id)));
  for (const s of A.scenarios) {
    assert.throws(() => replay(s.id, "publish"), /Invalid choice history/);
    for (const choice of [null, {}, "__proto__", ...allIds]) {
      if (!s.steps[0].choices.some((c) => c.id === choice)) assert.throws(() => replay(s.id, [choice]), /unavailable/);
      for (const first of s.steps[0].choices) {
        if (!s.steps[1].choices.some((c) => c.id === choice)) assert.throws(() => replay(s.id, [first.id, choice]), /unavailable/);
      }
    }
    assert.throws(() => replay(s.id, [null, null, null]), /Invalid choice history/);
  }
  assert.throws(() => replay("unfilled-fourth"), /Unknown scenario/);
  assert.throws(() => replay("__proto__"), /Unknown scenario/);
});

test("the four mirrors are editorial and the Fourth has no assigned principle or playable verdict", () => {
  assert.equal(A.provenance, "Editorial fiction · v0.7");
  assert.deepEqual(Array.from(A.mirrors, (m) => m.name), ["Atlantis", "Lemuria", "Tartaria", "The Unfilled Fourth"]);
  assert.deepEqual(JSON.parse(JSON.stringify(A.mirrors.at(-1))), { name: "The Unfilled Fourth", domain: "Unresolved", open: true });
  assert.throws(() => { A.scenarios[0].initial["Archive access"] = "mutated"; }, TypeError);
  for (const s of A.scenarios) {
    assert.ok(s.steps.every((step) => step.assumption && step.choices.every((choice) => choice.consequence)));
    assert.ok(Object.keys(s.initial).every((key) => !/score|rank|spiritual/i.test(key)));
  }
});

test("only curated public themes cross to citation engines and the published graph matches v0.6", () => {
  const graph = graphBundle();
  const published = readFileSync(new URL("../dist/graph.json", import.meta.url));
  const graphHash = createHash("sha256").update(published).digest("hex");
  assert.equal(graphHash, "b76333b680d0c8194c4dc603c96bcc9a3b4aa5acab2c0c7013e089397137fb23");
  const before = JSON.stringify(graph);
  const passageIds = new Set(graph.extracts.map((p) => p.id));
  const read = engine(graph), council = choir(graph);
  for (const s of A.scenarios) {
    assert.ok(!before.includes(s.premise));
    const response = read.ask(s.query);
    assert.equal(response.question, s.query);
    assert.ok(response.passages.length > 0, s.id);
    assert.ok(response.passages.every((c) => passageIds.has(c.extract)));
    assert.equal(council.convene(s.query).question, s.query);
  }
  assert.equal(JSON.stringify(graph), before);
});
