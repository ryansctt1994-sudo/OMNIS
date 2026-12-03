# Developer and reproduction guide · v1.0.0

## Requirements

| Tool | Version used for qualification | Used for |
| --- | --- | --- |
| Node.js | 22.23.5 (`engines`: ≥ 20) | build, data tests, browser tests, packaging |
| Python 3 | 3.13.18 (standard library only) | corpus extraction and its check |
| Playwright | 1.63.0, pinned in `package.json` and `package-lock.json` | browser tests only |
| Chromium | 158.0.8127.36 | browser tests |
| `git`, `zip` | any | packaging |

The application itself has **no runtime dependencies**. Playwright is a development dependency and is never shipped.

## Layout

```
app/src/index.html, styles.css, js/NN-*.js   the application; classic scripts concatenated in numeric order into dist/app.js
corpus/, legacy/, data/                      sources, the frozen v0.1, graph data and schemas (protected: never edited by releases)
tools/                                       build, extraction, validators, CLI tools, packaging
tests/*.test.mjs                             data tests (node:test); tests/e2e/app.e2e.cjs: browser suite
dist/                                        the built app (committed): index.html, app.js, app.css, graph.js, graph.json, fonts/, artifact/
docs/                                        this guide, user guide, release notes, accessibility, security and privacy, rollback
```

## Build and test

```
npm ci                    # the pinned Playwright, nothing else
npm run build             # validate the graph, then write dist/ (nothing is written if validation fails)
npm test                  # extraction check + 95 data tests
npm run test:e2e          # build, then 73 browser checks from file://
npm run test:e2e:http     # the same 73 checks from a loopback-only server (127.0.0.1)
npm run package           # build, verify dist is committed, npm test, both browser modes, then release/ ZIPs, SHA256SUMS, TEST-RESULTS.txt
```

If Playwright's own Chromium is missing, run `npx playwright install chromium` once. Or point the suite at another
Chromium with `LUX_CHROMIUM=/path/to/chrome`. The first line of browser output names the Playwright, Chromium and Node
versions and the mode.

**The build is reproducible.** Rebuilding from the committed sources reproduces the committed `dist/` byte for byte;
`npm run package` refuses to continue if it does not. The repository ZIP is `git archive` of the commit. The portable ZIP
holds `dist/` without the artifact fragment, plus a README.

## Test inventory (v1.0.0)

- **Data: 95 tests.** Covers graph integrity and provenance, corpus expansion, ORACULUM, the Choir, the v0.4 baseline,
  Hermetic Axis mathematics, v0.5.1 regressions, the Sanctuary vault (budget, calendar dates, import validation,
  prototype pollution, separation), Atlantis determinism, and v1.0.0's seeded fuzzing (3000 adversarial vault files).
- **Browser: 73 checks per mode.** 64 inherited from the v1.0 candidate (62 of them from v0.7), plus nine added at v1.0.0
  release review:
  - text contrast across every route and its used states;
  - target sizes;
  - Choir labels;
  - landmarks and focus;
  - sphere focus ring;
  - all twelve Atlantis paths;
  - 200% text;
  - transmission refusal by the page policy;
  - the phone header.

**The historical "62 vs 64" difference is resolved.** The v1.0 handoff asked to re-run "62 inherited browser checks",
which is v0.7's count. Running v0.7's own suite on its own build gives 62 checks: 61 pass and 1 fails, the
history-navigation check that v1.0 corrected. v1.0 added two checks (Directory deep links, and Thread adaptations),
which makes 64.

## Rules a change must keep

These rules come from the project instructions (`AGENTS.md`) and the README, and the tests enforce most of them:

- **Protect the sources.** Don't edit `corpus/`, `legacy/`, `data/` or `tests/baseline/`. Don't change graph IDs, typed
  edges, classifications, versioned interpretations or unrecovered-source markers.
- **Don't promote.** No canonical promotion, and no conclusion promoted to canon.
- **Keep the layers apart.** Mythology, historical evidence, mathematical properties and physical mechanisms stay
  separate. New scenario material is labelled editorial fiction.
- **Keep private writing private.** The vault stays memory-only. Nothing private reaches the graph, exports, URLs,
  fiction or inquiry.
- **Nothing leaves the page.** No telemetry, network calls or external AI. Keep the page security policy.
- **Treat sources as text.** HTML sources are read as text and never executed.
- **Don't weaken a test to pass it.** When a check fails, fix the cause. A test may only be corrected when it is
  demonstrably wrong (for example, a race), and the reason goes in the commit.

## Release process

1. All changes are committed; `npm run package` passes in full.
2. Human acceptance review of the release candidate (see the acceptance report).
3. Only after authorization: tag `v1.0.0`, publish, and replace the hosted v0.6 page. Nothing is pushed or published
   before that.
4. Smoke-test the hosted edition and record its security and storage boundaries before replacing the old page.

**For 1.0.0:** all four steps were completed on 2026-12-03.
