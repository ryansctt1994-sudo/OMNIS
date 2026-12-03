# Security and privacy review · v1.0.0

**Scope:** the built application (`dist/`), its sources, its handling of imported data, and the separation between
public knowledge and private writing. The threat model is an honest user on an honest browser. The review does not
claim privacy against a compromised browser, a hostile extension, or anyone with access to the device or to exported
files.

## Findings

| Area | Result | Evidence |
| --- | --- | --- |
| **Network** | The page makes **no request** beyond its own files. **New in v1.0.0:** the standalone page carries a Content-Security-Policy under which the browser refuses every connection, form, frame, worker, plugin, `<base>` change and non-`data:` image. | Browser suite: an attempt via fetch, XHR, WebSocket, sendBeacon, image, iframe and form post is refused, and nothing is sent. The same check fails on a build without the policy. Every browser step also fails on any unexpected request. |
| **Code execution** | No `eval`, `new Function`, string timers, `document.write`, `insertAdjacentHTML`, `outerHTML`, `srcdoc`, workers or `postMessage`. | Static sweep of `dist/app.js`. |
| **Rendering untrusted text** | Graph text, source passages, search queries, questions and Sanctuary writing are all rendered as text. | Dynamic injection test: an executable markup payload was appended to all 2637 prose strings in the graph and typed into every text input. Across 52 states on every route, no payload element appeared and no payload handler ran. A positive control (a real unescaped insertion) was detected, so the probe works. |
| **Imported vault files** | Treated as untrusted. Files over 5 MiB, non-JSON, unknown format or version, and unknown top-level fields are refused whole. Each record is then validated (shape, kind, types, lengths, real UTC calendar dates, control characters, unknown fields including `__proto__`, duplicates), and malformed records are rejected with a reason and never repaired. Nothing loads until the user confirms. | Data tests, plus seeded fuzzing of 3000 adversarial files: parse never throws, never changes the open vault or `Object.prototype`, and anything accepted re-imports cleanly. Outcomes: 1945 refused whole, 322 accepted in part, 733 accepted clean. |
| **Vault size and dates** (defects found in v0.6.0) | Corrected since v0.6.1: one exact UTF-8 budget for creation, export and import, and strict calendar validation. | Independent probe: the v0.6.0 engine accepted 60 × 100k-character entries and exported 6,013,504 bytes it could not re-import, and accepted 2026-02-30, 2025-02-29, 2026-04-31 and T24:00. The v1.0.0 engine refuses the 53rd such entry, its 5,208,276-byte export re-imports, all those dates are rejected, and the real leap day 2024-02-29 is accepted. |
| **Private writing never enters the public side** | The vault engine never receives the graph. Private text does not reach the graph, research exports, inquiry engines, fiction, URLs, cookies or browser storage. | Browser suite "Separation", using a unique marker string, and data tests on engine isolation. |
| **Browser storage** | **Disclosed:** ORACULUM, the Choir and Correspondentia keep the last question typed in that tab in `sessionStorage`, so a reload shows the same answer. The browser discards it when the tab closes. The vault never uses storage. | Static sweep: 6 uses, all in those three views (unchanged since v0.3–v0.5). Disclosed in the README and the user guide. |
| **External links** | One kind: a source's own URL, shown in the source register. It is escaped, opens only on click, and uses `rel="noopener"`. | Static sweep. |
| **Dependencies** | **No runtime dependencies.** Playwright 1.63.0 is pinned for tests and never shipped. | `package.json`, `package-lock.json`. |
| **Supply** | Fonts are bundled (SIL OFL 1.1). Nothing is loaded from a CDN. | The only URL in `dist/` is the SVG namespace string. |
| **Claims** | No feature claims divine communication, supernatural detection, healing, prediction or metaphysical authority. Questions of that kind receive the boundary notice. | Phrase sweep of the interface text: every match is a disclaimer, a boundary pattern or a code identifier. Browser checks cover the boundary notices. |
| **Repository hygiene** (fixed) | A Python bytecode file had been tracked since v0.6.0, so it shipped in the repository ZIP. It is now untracked and ignored. | Commit `fad8501`. |

## Residual risks and limits

- **Exported vault files are plaintext JSON.** Anyone with the file can read it. There is no encryption, and deletion
  is not a secure erase.
- **The policy covers the standalone page only.** The page security policy is not applied to the claude.ai artifact
  fragment, whose host owns the document.
- **The `file://` policy uses no `'self'`.** So scripts, styles and fonts are not restricted by it: escaping, not the
  policy, is the defence against injection (tested above).
- **Text in the three inquiry tools stays in the tab until it closes** (see *Browser storage*).
- **The hosted edition (claude.ai)** was smoke-tested in an emulation of the artifact viewer, not on the live host.
  - **The host's policy is broader than the standalone one.** It allows CDN scripts, `unsafe-eval`, and connections to
    the font hosts. The app uses none of these, makes no request beyond its own files, and relies on escaping.
  - **Downloads are not allowed in the host frame.** Sanctuary export therefore becomes a copy-as-text dialog, and the
    copied plaintext then sits on the system clipboard.
  - **The host runs its own scripts in the frame.** The app can neither see nor limit them.
  - **Use the portable edition for sensitive writing.
- **Out of scope for a page:** malicious browser extensions, a compromised device, and shoulder surfing.
