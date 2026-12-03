#!/usr/bin/env node
// Package a release: release/lux-ordo-os-<v>-repo.zip (the complete, reproducible repository at HEAD: original sources,
// graph data, extraction tools, validators, tests, README, build scripts) and release/lux-ordo-os-<v>-portable.zip (the
// built app alone: open index.html). Refuses to package uncommitted work, so the repo ZIP is exactly a commit.
// Before packaging it runs the documented prerequisites: build, npm test, and the browser suite.
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { ROOT } from "./lib/graph.mjs";

const run = (cmd, args, opts = {}) => execFileSync(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "inherit"], ...opts }).toString();
const v = JSON.parse(readFileSync(join(ROOT, "package.json"), "utf8")).version;
if (run("git", ["status", "--porcelain", "--untracked-files=no"]).trim()) { console.error("Commit first: the repository ZIP must be a commit."); process.exit(1); }
const commit = run("git", ["rev-parse", "--short", "HEAD"]).trim();

// The documented prerequisites run first, in order; any failure stops packaging. Their output is kept with the release.
const log = [];
const step = (label, cmd, args) => {
  process.stdout.write(`${label} … `);
  try { const o = execFileSync(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], maxBuffer: 64 << 20 }).toString(); log.push(`$ ${[cmd, ...args].join(" ")}\n${o}`); console.log("ok"); return o; }
  catch (e) { console.log("FAILED"); console.error((e.stdout || "").toString() + (e.stderr || "").toString()); console.error(`${label} failed: nothing packaged.`); process.exit(1); }
};
step("build", "node", ["tools/build.mjs"]);
if (run("git", ["status", "--porcelain", "--untracked-files=no"]).trim()) { console.error("The build changed tracked files (dist/ is stale in the commit). Commit the rebuilt dist/ first."); process.exit(1); }
const unit = step("extraction check + data tests", "npm", ["test", "--silent"]);
const e2e = step("browser tests (file://)", "node", ["tests/e2e/app.e2e.cjs"]);
const e2eHttp = step("browser tests (loopback http)", "env", ["LUX_E2E_HTTP=1", "node", "tests/e2e/app.e2e.cjs"]);
const passed = (o) => (o.match(/\d+ passed, \d+ failed/) || ["?"])[0];
const summary = [/^# pass \d+/m, /^# fail \d+/m].map((re) => (unit.match(re) || ["?"])[0]).join(", ") +
  ` · browser file://: ${passed(e2e)} · browser loopback: ${passed(e2eHttp)} · ${(e2e.match(/^# playwright .*?node v[\d.]+/m) || [""])[0].slice(2)}`;

const out = join(ROOT, "release");
rmSync(out, { recursive: true, force: true }); mkdirSync(out);
const repo = `lux-ordo-os-${v}-repo.zip`, app = `lux-ordo-os-${v}-portable.zip`;
run("git", ["archive", "--format=zip", `--prefix=lux-ordo-os-${v}/`, "-o", join(out, repo), "HEAD"]);
// the portable app: dist/ without the artifact-host fragment
const stage = join(out, `lux-ordo-os-${v}-portable`);
run("cp", ["-r", join(ROOT, "dist"), stage]);
rmSync(join(stage, "artifact"), { recursive: true, force: true });
// v1.0.0: the person holding only the portable folder gets the user guide and release notes too
for (const d of ["USER-GUIDE.md", `RELEASE-NOTES-${v}.md`]) if (existsSync(join(ROOT, "docs", d))) run("cp", [join(ROOT, "docs", d), join(stage, d)]);
writeFileSync(join(stage, "README.txt"), `LUX ORDO OS ${v} (commit ${commit}), portable build.
Open index.html in a browser. No server, install or network is needed; it makes no network request.
graph.json is the same data as graph.js, as plain JSON. Fonts in fonts/ are under the SIL Open Font License 1.1 (fonts/OFL-*.txt).
The full repository (original sources, tools, tests) is ${repo}.
Sanctuary: what you write is kept only in the open page's memory. It is never saved by the browser, never added to the library
and never sent anywhere. Close or reload the page and it is gone unless you exported it. Exported vault files are plain,
unencrypted JSON: anyone who can open the file can read it.
ORACULUM, the Choir and Correspondentia remember the last question typed until the tab closes (browser session storage);
the Sanctuary is never stored. USER-GUIDE.md describes every experience; RELEASE-NOTES-${v}.md what changed.
SILENT THRONE: every correspondence here is a research claim you can inspect and dispute. None is a revelation.
`);
run("zip", ["-X", "-q", "-r", join(out, app), `lux-ordo-os-${v}-portable`], { cwd: out });
rmSync(stage, { recursive: true });
const sums = [repo, app].map((f) => `${createHash("sha256").update(readFileSync(join(out, f))).digest("hex")}  ${f}`).join("\n") + "\n";
writeFileSync(join(out, "SHA256SUMS"), sums);
writeFileSync(join(out, "TEST-RESULTS.txt"), `LUX ORDO OS ${v} · commit ${commit} · ${summary}\nnode ${process.version}\n\n${log.join("\n")}`);
process.stdout.write(`release/ (commit ${commit}) · ${summary}\n${sums}`);
