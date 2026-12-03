// Load the app's engine files (classic scripts with a CommonJS fallback) into one sandbox, as the browser does.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";
import { ROOT } from "./graph.mjs";

export function loadFactory(file, sandbox = {}) {
  sandbox.module = { exports: {} };
  vm.runInNewContext(readFileSync(join(ROOT, "app/src/js", file), "utf8"), sandbox, { filename: file });
  return sandbox.module.exports;
}
// results cross back out of the sandbox as plain data, so they compare as ordinary objects
export const plain = (f) => (...a) => JSON.parse(JSON.stringify(f(...a)));
