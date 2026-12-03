# LUX ORDO OS 1.0.0 · Living Cathedral · release notes

**Status: released on 2026-12-03.**

- **Accepted:** by an independent acceptance review.
- **Tagged:** `v1.0.0`, on commit `c40b776`.
- **Hosted:** the private claude.ai edition was replaced after a hosted smoke test (`HOSTED-SMOKE-TEST.md` in the
  release bundle).
- **Pushed:** nowhere. There is no remote repository.

## What 1.0.0 is

The v1.0 Living Cathedral candidate (received as an archive, verified, and adopted unmodified), together with a
release review that fixed what rendering, accessibility, security and qualification testing found. It contains no new
framework, no new knowledge kernel and no corpus change. The graph is the same as in v0.6.0, byte for byte: 295
entries, 462 typed links, 405 passages and 13 versioned readings. `dist/graph.json` sha256 is `b76333b6…fb23`.

## Provenance

| Commit | What |
| --- | --- |
| `cc553fd` (tag `v0.6.0`) | Rollback baseline: v0.6.0 Sanctuary |
| `14744a3` | v0.7.0 ATLANTIS PRIME, imported byte for byte from the handoff archive (sha256 `c25beffc…30c1`; upstream commit `b7e79f1c`) |
| `9c658cf` | v1.0 Living Cathedral candidate, imported byte for byte (archive sha256 `3efb5247…5a2e`; upstream commit `e8051a2b`) |
| `fad8501` … | The v1.0.0 release review: the commits listed below |

The upstream history (`224c9eb` → `4eff87a` → `b7e79f1`) was not supplied and has not been fabricated. Each import
commit names its archive.

## From the candidates (summary)

- **v0.6.1:**
  - one exact UTF-8 vault budget for create, export and import;
  - strict calendar dates;
  - drafts that survive switching entries and chambers;
  - an explicit backup acknowledgement.
- **v0.7 ATLANTIS PRIME:** four civilizational mirrors (Atlantis, Lemuria, Tartaria and the unresolved Fourth), and
  three deterministic editorial investigations with Undo, Replay and Reset. Everything is labelled editorial fiction.
- **v1.0 Living Cathedral:** an experience Directory, thread lecterns, focus return from passage drawers,
  Back/Forward over public routes, and a skip control.

## Changes in the 1.0.0 release review

**Accessibility (WCAG 2.2 AA target).** Details are in `ACCESSIBILITY.md`.

- **Text contrast:** new text tokens `--gilt-text` and `--rubric-text`, and opacity dimming replaced by dashed edges.
- **Focus:**
  - the mandala spheres show a focus ring;
  - the view focused after navigation no longer draws a ring around the page;
  - controls stay clear of the sticky header.
- **Target sizes:** citation buttons, sliders, toggles and checkboxes enlarged.
- **Landmarks and roles:** corrected.
- **200% text:** Geometria's readout no longer overflows.

**Phone.** The header no longer stays fixed over a third of the screen, and the title fits on one line.

**Choir.** Lens labels repeated identical versioned readings ("Love / Love"). Each distinct reading now appears once,
differing readings stay side by side, and no record changed.

**Security.** The standalone page carries a Content-Security-Policy, so the browser itself refuses any transmission.
Details are in `SECURITY-PRIVACY.md`.

**Repository.** A Python bytecode file had been tracked since v0.6.0. It is now untracked and ignored.

**Tests.**

- **Data:** 94 → **95**, with seeded fuzzing of 3000 adversarial vault files.
- **Browser:** 64 → **73** checks per mode. The nine new checks cover contrast, targets, Choir labels, landmarks and
  focus, the sphere ring, all twelve Atlantis paths, 200% text, transmission refusal and the phone header.
- **Race fixed:** one inherited import check read the dialog before the file had been read. It now waits for that
  file's verdict, and its assertions are unchanged.

## Qualification (recorded in the release bundle)

**Environment:** Node 22.23.5, Python 3.13.18, Playwright 1.63.0, Chromium 158.0.8127.36.

- **Data tests:** 95/95.
- **Browser, file://:** 73/73.
- **Browser, loopback:** 73/73.
- **Rebuild:** byte-identical.
- **Protected files:** unchanged.
- **Rollback baseline (v0.6.0):** 87/87 data tests; 56/56 browser checks in each mode.

## Known limitations

- **Chromium only.** Firefox and WebKit are untested.
- **No physical devices or screen readers were used.**
- **Exported vaults are plaintext.**
- **The Sanctuary is memory-only.**
- **The inquiry tools remember the last question for the tab's lifetime.**
- **Inherited limitations:** see the README's Limitations section (word-matching inquiry, thin traditions, unrecovered
  sources).
