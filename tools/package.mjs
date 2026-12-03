#!/usr/bin/env node
// Package a release: release/lux-ordo-os-<v>-repo.zip (the complete, reproducible repository at HEAD: original sources,
// graph data, extraction tools, validators, tests, README, build scripts) and release/lux-ordo-os-<v>-portable.zip (the
// built app alone: open index.html). Refuses to package uncommitted work, so the repo ZIP is exactly a commit.
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { ROOT } from "./lib/graph.mjs";

const run = (cmd, args, opts = {}) => execFileSync(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "inherit"], ...opts }).toString();
const v = JSON.parse(readFileSync(join(ROOT, "package.json"), "utf8")).version;
if (run("git", ["status", "--porcelain", "--untracked-files=no"]).trim()) { console.error("Commit first: the repository ZIP must be a commit."); process.exit(1); }
const commit = run("git", ["rev-parse", "--short", "HEAD"]).trim();

const out = join(ROOT, "release");
rmSync(out, { recursive: true, force: true }); mkdirSync(out);
const repo = `lux-ordo-os-${v}-repo.zip`, app = `lux-ordo-os-${v}-portable.zip`;
run("git", ["archive", "--format=zip", `--prefix=lux-ordo-os-${v}/`, "-o", join(out, repo), "HEAD"]);
// the portable app: dist/ without the artifact-host fragment
const stage = join(out, `lux-ordo-os-${v}-portable`);
run("cp", ["-r", join(ROOT, "dist"), stage]);
rmSync(join(stage, "artifact"), { recursive: true, force: true });
writeFileSync(join(stage, "README.txt"), `LUX ORDO OS ${v} (commit ${commit}), portable build.
Open index.html in a browser. No server, install or network is needed; it makes no network request.
graph.json is the same data as graph.js, as plain JSON. Fonts in fonts/ are under the SIL Open Font License 1.1 (fonts/OFL-*.txt).
The full repository (original sources, tools, tests) is ${repo}.
SILENT THRONE: every correspondence here is a research claim you can inspect and dispute. None is a revelation.
`);
run("zip", ["-X", "-q", "-r", join(out, app), `lux-ordo-os-${v}-portable`], { cwd: out });
rmSync(stage, { recursive: true });
const sums = [repo, app].map((f) => `${createHash("sha256").update(readFileSync(join(out, f))).digest("hex")}  ${f}`).join("\n") + "\n";
writeFileSync(join(out, "SHA256SUMS"), sums);
process.stdout.write(`release/ (commit ${commit})\n${sums}`);
