# LUX ORDO OS v1.0.0 · User guide

LUX ORDO OS is a library and a set of instruments for the CATHEDRAL corpus. It shows what the sources say, where they say
it, and where they are silent. It makes no prophecy and no supernatural claim, and it does not tell you what to do.
**SILENT THRONE: every correspondence here is a research claim you can inspect and dispute. None is a revelation.**

## Opening it

- **Portable folder:** unzip `lux-ordo-os-1.0.0-portable.zip` and open `index.html` in a browser. Nothing to install, no
  server, no network. It works offline.
- **Repository:** open `dist/index.html`.

Every page has an address (`#library`, `#sanctuary/peniel`, …), so Back, Forward and bookmarks work. **Skip to current
experience** is the first thing the Tab key reaches.

## The ten experiences

| Experience | Where | What you can do |
| --- | --- | --- |
| **Living Cathedral** | Cathedral | The mandala of Seven Spheres, twelve Threads and nine Orders. Select a sphere (click, or Tab and Enter) to read its proposal passage and its links into the library. **Directory** lists every experience. |
| **Sacred Library** | Sacred Library | Search entries; read each entry's senses, sources and versioned readings; follow typed links in the neighbourhood graph; filter by register, evidence, relationship, standing and shelf; open a passage with its file hash; export an entry with full provenance. |
| **ORACULUM** | Oraculum | Ask about a symbol, figure, tradition or proposition. The answer is assembled from typed links and the passages they cite, and each citation opens its passage. Questions about the future, powers or harm get a boundary notice instead of an answer. |
| **Celestial Choir** | Choir | Nine designed lenses read one question against the passages ORACULUM reaches. Each shows where its virtue and its shadow are named, or abstains. They are not angels and give no verdict. |
| **GEOMETRIA** | Hermetic Axis → Geometria | Construct polygons, star figures and the First Light forms; read exact vertex, edge and angle counts. |
| **HARMONIA** | Hermetic Axis → Harmonia | Ratios and intervals as arithmetic. Sound only plays when you press Play: sine waves between 20 Hz and 4 kHz, at most 60 seconds, 5% volume by default and at most 25%. Escape stops it. No effect on body or mind is claimed. |
| **CORRESPONDENTIA** | Hermetic Axis → Correspondentia | Choose a symbol; six traditions are read through the entries the library holds, including where they are silent. Nothing is merged. |
| **Sanctuary** | Sanctuary | Private writing in six chambers: Private Chronicle, Oneiric Switchboard, The Great Work, PENIEL, Contemplative Library, Quiet Room. See *Your private writing* below. |
| **ATLANTIS PRIME** | Atlantis Prime | Editorial fiction: four civilizational mirrors (Atlantis, Lemuria, Tartaria and the unresolved Fourth) and three investigations with reversible choices: Undo, Replay and Reset. These worlds are fictional; the original manuscripts remain unrecovered. |
| **Sources** | Sources | Every source file with its status and SHA-256, the passages it supplies, unrecovered works (no text is shown for them), and what was excluded and why. |

## Your private writing (Sanctuary)

- **It lives only in this open page.** Nothing is saved by the browser, added to the library, or sent anywhere. Close or
  reload the page and it is gone, unless you exported it. The page warns you first, but that warning is best effort.
- **Export vault** saves a JSON file you choose. **The file is plain, unencrypted text. Anyone who can open the file can
  read it.** Keep it somewhere you trust.
- **Import vault** reads a file back after showing you what it contains. Bad files are refused whole, and bad records
  are refused one by one with the reason. Importing replaces the vault.
- **Deleting** removes an entry from the page's memory. It does not reach copies you already exported, and it is not
  a secure erase.
- **Limits:** 5 MiB per vault file and 5000 entries; dates must be real calendar times.
- Nothing in the Sanctuary interprets dreams, predicts, diagnoses, scores or ranks.
- ORACULUM, the Choir and Correspondentia remember your last question until the tab closes. Don't paste private
  writing into them if that matters to you.

## Keyboard

- **Tab and Shift+Tab** move between controls, and every control shows a gold focus ring. On the mandala, a focused
  sphere shows a cream ring.
- **Enter or Space** activates the focused control.
- **Escape** closes a passage drawer, and focus returns to the control that opened it. Escape also stops any sound.

## Accessibility and comfort

- **Contrast:** text meets WCAG 2.2 AA contrast.
- **Zoom:** the layout works at 320px width and with text enlarged to 200%.
- **Motion:** if your system asks for reduced motion, transitions are switched off.
- **Small screens:** on a phone the header scrolls away instead of staying on screen.
- **Not yet verified:** Chromium is the only browser this release was tested in. Physical devices and screen readers
  were not tested (see `ACCESSIBILITY.md`).
