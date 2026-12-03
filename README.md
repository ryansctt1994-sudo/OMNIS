# LUX ORDO OS · v1.0.0 Living Cathedral

**Status: released 2026-12-03.** Tag `v1.0.0` (commit `c40b776`) is the accepted build; tag `v0.6.0` is the rollback baseline.
The private claude.ai hosted edition was replaced with 1.0.0 the same day, after a hosted smoke test. For sensitive Sanctuary writing, use the portable edition.

A local-first, source-backed knowledge graph of the CATHEDRAL corpus, with a deterministic inquiry engine, a council of nine interpretive lenses
three studios for geometry, harmony and correspondence, a private Sanctuary for reflection, and an editorial fiction studio inside the First Light interface
(Cathedral mandala, Seven Spheres, Geometria).

Open `dist/index.html` directly in a browser. No server, build or network is needed: the fonts (SIL Open Font License) are bundled, and the page makes no network request.

| Version | What it added |
| --- | --- |
| v0.1 First Light | Mandala, Seven Spheres, Geometria (frozen in `legacy/v0.1/`) |
| v0.2 Golden Thread | Graph from the handoff corpus: typed links, provenance, versioned readings, library, sources, export |
| v0.2.1 Corpus Expansion | CODEX SOPHIA 1.0 and the Loom Registry v0.1, recovered and indexed |
| v0.3 Oraculum | Deterministic, source-bound inquiry over the graph |
| v0.4 Celestial Choir | Review fixes (literal quotes, wider boundary, offline fonts, well-formed page); the Council of Nine |
| v0.4.1 Corrective | Claimed words tied to their spans; title-only words named; three inquiry modes and a frame on every answer; explicit selection; packaging runs build and tests |
| v0.5 Hermetic Axis | GEOMETRIA constructions, HARMONIA intervals, CORRESPONDENTIA comparison; four layers kept apart |
| v0.5.1 Corrective | Flower of Life incidence vs containment; mandala D144 vs D12; frequencies checked at the engine; browser suite pinned and reproducible |
| v0.6 Sanctuary | Six private chambers over an in-memory vault; explicit file import and export |
| v0.6.1 Corrective | Consistent vault size, calendar validation, memory-only drafts and explicit backup acknowledgement |
| v0.7 Atlantis Prime | Four civilizational mirrors and three reversible editorial investigations |
| v1.0 Living Cathedral | Experience directory, thread lecterns, focus return, history navigation, skip control |
| v1.0.0 Release review | WCAG 2.2 AA fixes (contrast, targets, focus, landmarks, 200% text), phone header, Choir labels, page security policy, twelve-path and fuzz qualification |

Current graph: 295 entries, 462 typed links (42 of them editorial), 405 passages from 18 source files in hand, 13 versioned readings.

## Release qualification (v1.0.0)

The qualification evidence for this release is in `docs/`: the user guide, the developer and reproduction guide, release
notes, the accessibility assessment (WCAG 2.2 AA target; automated and scripted checks, with what was not tested), the
security and privacy review, and the rollback procedure. Test logs, checksums and screenshots ship with the release bundle.

## Living Cathedral integration

Open Directory from any experience to browse all implemented routes. Thread lecterns distinguish the three private contemplative adaptations from planned applications and link directly to the originating proposal passage. The source drawer returns keyboard focus on Escape. Browser Back and Forward follow public routes. The skip control moves focus to the current experience. Candidate qualification requires passing both direct-file and loopback suites.

## Oraculum

Ask a question in the **Oraculum** view, from any library entry ("Ask Oraculum about …"), or from the
command line (`npm run ask -- "Is Sophia the same as Shakti?"`, add `--json` for the full record).

The engine (`app/src/js/45-oraculum-engine.js`, shared by app and CLI) works in fixed steps:

1. **Read the question**: intent (identity, genealogy, comparison, conflict, meaning) and the named entries.
   When one name belongs to several entries (Typhon in the Lattice and in CODEX SOPHIA), all are disclosed and
   none are merged.
2. **Retrieve**: links between and around the named entries, shortest paths (sourced links preferred), and
   passages whose words match.
3. **Response**: each sentence restates one typed link, phrased by its evidence ("states", "reports", "rejects the
   claim that", "records a dispute over whether") and framed by its register ("Within LUX ORDO's own
   mythology…"), and cites the passages that link cites. "What is" questions quote the defining passages.
4. **Readings by register**, **competing readings and contradictions** (versioned readings, rejected and
   disputed claims, stated distinctions, same-named entries kept apart), **editorial links** (listed apart,
   never in the response), **unresolved** (open questions, untested hypotheses, missing sources, unverified claims).
5. **Passages cited**: numbered, with source, locator, SHA-256 and a quote. Every quote is a literal cut from the indexed
   passage text (no whitespace folding, no rendering), labelled **verbatim sentence** or **shortened · literal opening**
   (the ellipsis is shown outside the quotation). Loom Registry passages keep their LaTeX markup in the quote; the plain
   rendering is only in the passage inspector, labelled as a rendering. The indexed text itself is the extractor's
   whitespace-normalised copy of the source file; the file's hash proves the file, not the copy.

**Modes of inquiry.** Every answer states its mode: *textual* (what the texts say), *symbolic* (what a motif is read to
represent, attributed to the source that reads it so) or *external* (what could be independently established, which the
corpus cannot do). A question framed as "what does the text say about …" is textual even when it names an extraordinary
topic, unless it is about the asker. Every answer also carries the same standing line: nothing here establishes anything
outside the texts. That holds whether or not a boundary pattern matched, so a missed phrasing is still framed.

What it will not do: invent a citation, paraphrase a passage as fact, promote an editorial link, fill a missing
manuscript, predict, prophesy, confirm a supernatural claim, or tell you what to do. Questions about the future
or the supernatural (prediction, instruction, existence of mythic figures, personal harm or protection, hidden beings,
extraordinary abilities, physical effects of mythic mechanisms, and any first-person question about an effect on the
asker, such as "Could the Carian Lock make me sick?"; each named in the notice) receive a boundary notice followed by the corpus's own limits (for example, CODEX SOPHIA's
statement that it does not establish August 6 as an external event). No match means no answer.

It is deterministic: the same question over the same graph returns the same answer, byte for byte. There is no
language model in it; one could later be placed on top, with this retrieval as its only source.

## Celestial Choir

The **Choir** view (or `npm run choir -- "question"`, `--orders thrones,seraphim`, `--json`) reads one question through
the nine CHOIR SYMBOLICA orders. Engine: `app/src/js/47-choir-engine.js`, shared by app and CLI, built on ORACULUM.

- **Lenses come from the graph, not from the engine.** Each order's virtue, faculty, shadow, covenant, emblem and triad are
  its atlas row (`sym:orders[i]`); its proposal virtue is `os:choir:<order>`; where they differ (Dominions, Virtues,
  Principalities, Archangels) or a later description is reported (Seraphim, Cherubim shadows), both versions are shown and
  marked unresolved. Its historical background is its typed, non-editorial links to historical traditions. No graph record
  was added or changed for v0.4.
- **Reading**: among the passages the question reaches (those ORACULUM cites, plus word matches), the ones that name the
  lens's words. Each claimed word carries its character span in the passage, and the excerpts shown are the literal
  sentences (or a literal window inside a long one) that contain those spans, with the words marked. A word found only in
  a passage's title is reported as "only in its title". An order's own definition rows never count as evidence.
- **Selection**: no selection means all nine; an explicitly empty selection convenes no one and says so; an unknown
  order name is reported, never guessed.
- **Shadow examination**: a prompt built from the atlas row, and the passages that name the shadow, or a plain statement
  that none do.
- **Abstention**: an order with no such passage says so and stays silent. Nine answers are never manufactured.
- **Complementary readings** (one passage, several lenses), **tensions** (a passage one lens reads names another's shadow),
  **disagreements** (the lenses' own versioned definitions and the sources' contradictions), **unresolved** matters.
- **Boundaries**: questions about prediction, harm, protection, hidden beings, powers or physical effects get ORACULUM's
  notice and the corpus's own limits; every order abstains.
- **No authority.** Every council opens with the README's own statement that the nine are reflective prompts, not
  supernatural beings, and that rank confers no right. Nothing is voted, counted, ranked or merged into a verdict. No
  perspective speaks in the first person or as an angel. The empty throne closes every reading: you decide.

The reviewer's nine examination questions were proposals, not sources, so the lenses do not use them; the prompts are
built only from each order's atlas row and say so.

## Hermetic Axis

Sphere VI's lectern ("Enter the Hermetic Axis") and the **Hermetic Axis** nav entry open three studios, switched from a
strip at the top of each. They use the existing graph, ORACULUM and the Choir; no knowledge record was added or changed.
Their configuration, `data/schema/hermetic-axis.json`, only points at entries and passages already in the graph, and the
build checks that every pointer resolves. CLI: `npm run axis -- compare wisdom`, `interval 256 3/2`, `frequency 432`,
`construct pentagram` (add `--json`).

**Four layers, never merged.** Every construction and motif is shown in four separate boxes, following GOD / LOGOS CANON
Book VI §6.1 (cited, `glc:6.1`): *mathematical* (computed, true whatever anyone believes), *historical* (only where a corpus
passage attests it), *symbolic* (only where a corpus passage reads it so, quoted and attributed), *physical mechanism*
(always "no physical hypothesis is defined or tested in the corpus", with §6.1's own requirements). An empty layer says it
is empty. Nothing claims that a form, number or frequency confers an ability or has a physical effect.

- **GEOMETRIA.** The v0.1 Sacred Form Generator is unchanged above. Below it: vesica piscis, Flower of Life (1–3 rings),
  pentagram, hexagram, the five Platonic solids, the ninefold lattice and the 144-point mandala, drawn as SVG and measured
  (`app/src/js/70-axis-math.js`). Each measurement shows its exact form and its decimal value: the vesica's √3 height, the
  pentagram's φ diagonal ratio, the solids' V, E, F, Euler characteristic, Schläfli symbol, dihedral angle, dual and symmetry
  order, all computed from coordinates rather than typed in. Why only five solids is shown as the inequality
  (p − 2)(q − 2) < 4. Symmetry counts for the ninefold lattice are found by brute force over the 18 dihedral symmetries and
  checked against the Divine Atlas README's text.
- **HARMONIA.** Enter a fundamental (Hz) and a ratio p/q. Shown: the second frequency, cents, the ratio in lowest terms,
  periods, wavelengths in air at 343 m/s, the nearest equal-tempered note (A4 = 440 Hz), the common period, and a drawn
  waveform of both tones and their sum. The just-intonation table from the corpus's HARMONIA formal model is recomputed
  and checked. The corpus's own frequency motifs, the Carian Lock's 64 Hz (Lattice Act I) and 963 Hz (CODEX apocrypha,
  iconography; apocryphal), are listed with their passages and their standing. **Sound** plays only when you press Play,
  for three seconds, sine waves between 20 Hz and 4 kHz, at a default volume of 5% (gain 0.025) and a maximum of 25%
  (gain 0.125); it stops when you leave the studio. No audio object exists before Play.
- **CORRESPONDENTIA.** Name a symbol (light, fire, water, wisdom, silence, word, tree, throne, thread, or your own word).
  Six cards: Hermetic, Kabbalistic, Gnostic, alchemical, Neoplatonic, Christian mystical. Each shows its library entries
  that name the symbol and the passages behind them, with the word marked at its character span, plus the tradition's lens
  prompts where HERMETIC supplies them. A tradition with no such passage says so ("silence in this library is not absence
  in the tradition"). Typed links that cross traditions and touch the symbol are listed with register, evidence and
  editorial status. LUX ORDO's own mythology is shown in its own section, never as a tradition. Buttons pass the symbol to
  ORACULUM and to the Choir.

### v0.5.1 corrections (from the independent v0.5 examination)

- **Flower of Life.** v0.5 reported "7 circles through each inner centre". Six circumferences pass through a fully surrounded
  centre; seven closed discs contain it (its own circle contains its centre but does not pass through it). Both are now
  counted from coordinates, at every fully surrounded centre, and shown as separate rows.
- **144-point mandala.** v0.5 reported D144 (288 symmetries) for the drawn construction. The 144 points alone have 288; the
  construction as drawn marks every twelfth point and joins them by a {12/5} star, which leaves 24 (D12). Both are found
  by brute force and shown: distinguishing points removes symmetries. That is a fact about the figure, not a principle.
- **Frequencies.** `frequency`, `interval` and `waveform` reject anything but a finite number of hertz above zero (and a
  ratio of positive integers) at the engine boundary, instead of returning null or NaN. The studio clears its readout and
  refuses to play on rejected input. `tests/regression-v051.test.mjs` fails on the v0.5 engine and passes now.

### Reproducing the browser suite

The suite needs Playwright 1.63.0 (pinned in `package.json` and `package-lock.json`) and a Chromium it can launch.

```
npm ci                              # installs the pinned Playwright, nothing else
npx playwright install chromium     # once; downloads Playwright's own Chromium build
npm run test:e2e                    # opens dist/index.html from file://
npm run test:e2e:http               # the same checks, served from a loopback-only server (127.0.0.1), for
                                    # environments that block file:// navigation
LUX_CHROMIUM=/path/to/chrome npm run test:e2e   # use another Chromium binary instead
```

The first line of the output names the Playwright, Chromium and Node versions and the mode, and the packaging log keeps it.
The loopback server serves only `dist/`, only GET, and listens only on 127.0.0.1; any other request is still an error.

## Sanctuary

Sphere II's lectern ("Enter the Sanctuary") and the **Sanctuary** nav entry open six chambers. The Sacred Library is shared
knowledge; the Sanctuary is the individual's. It reuses the graph, ORACULUM's search, the Choir and the Hermetic Axis tone;
it adds no inquiry engine and no knowledge record.

| Chamber | What it does | In the library |
| --- | --- | --- |
| Private Chronicle | Write, edit, search and delete reflections, with tags | Sphere II; Chrono-Psychometry |
| Oneiric Switchboard | Dream entries, and symbols you choose to associate with them, each with your own note | Oneiric Switchboard; README §7 ("DREAMS: structured examination and human review") |
| The Great Work | Four optional themes for reflective writing: Nigredo, Albedo, Citrinitas, Rubedo | Proposal §VII; Sphere IV |
| PENIEL | Voluntary reflection on boundaries, responsibility, repair, reconciliation | PENIEL; README §6 (the six gates, quoted with their limits) |
| Contemplative Library | Keep passages and entries (from here, any library entry, or any passage you open), with your notes | Akashic Indexer |
| Quiet Room | One passage on an empty screen; an optional tone you start yourself | Sphere VII |

**Where your writing goes: nowhere.** The vault lives only in the open page's memory (`app/src/js/80-vault-engine.js`, a pure
engine that never receives the graph). It is not written to browser storage, cookies or the URL; it is not added to the
library; it is not in research exports or the published page; it is never passed to ORACULUM, the Choir or Correspondentia
(PENIEL's Choir button sends only the theme word); and the page makes no network request. Close or reload the page and it is
gone. The browser can warn about unsubmitted drafts and unconfirmed backups. This warning is best effort.
Drafts stay with each entry editor or bookmark as you navigate, including browser history. Export includes submitted
records only. Clear and confirmed replacement discard every draft. Deleting an entry or bookmark discards its own draft.
**Export vault** requests a JSON download. If you verify that you have the file, use **Confirm I have the downloaded file**.
Copying JSON and starting a download leave the backup status unchanged. **Exported files are plain and unencrypted; anyone who can open the file can read it.** Nothing is
encrypted, and deleting an entry removes it from the page's memory only: it cannot reach copies already exported, and it is
not a secure erase.

**Imported files are untrusted.** A file over 5 MiB, not JSON, not a Sanctuary vault, of another format version, or with an
unknown top-level field is refused whole and the vault is left unchanged. Each record is then checked on its own: identifier
shape, kind, every field's type and length, valid ISO 8601 UTC calendar timestamps, no control characters, no unknown fields (including
`__proto__`), kind-specific fields only (a stage only on Great Work entries, a theme only on PENIEL entries, associations
only on dreams), no duplicates. A malformed record is rejected with its reason, never repaired. A reference to a library
entry or passage that is not in this version is kept as written and flagged. Nothing is loaded until you confirm, and import
replaces the vault. The vault format remains v1. Previously valid files produced by the app still import if they fit the limit and
contain real UTC calendar dates. The export timestamp is also checked. New exports use compact JSON and preserve all records
on round trip. A 5 MiB UTF-8 budget includes JSON overhead and escaping. An edit or a normalized import that would exceed
the budget is rejected before the vault changes. All text is rendered as text.

**No guidance is claimed.** Nothing interprets a dream, predicts, diagnoses, scores, ranks, unlocks or initiates. The Great
Work has no sequence or progress; the themes can be used in any order or not at all. The corpus has no historical alchemical
source, so these are contemplative exercises, not alchemy. The proposal and the v0.6 brief name two themes differently
(Nigredo: Confrontation or Examination; Citrinitas: Illumination or Understanding); both names are shown. The prompts are
editorial writing for this release, labelled "Editorial prompt (v0.6), not a source" wherever they appear. Configuration:
`data/schema/sanctuary.json` (pointers and labelled prompts only; validated at build).

**Quiet Room tone.** It uses the same guarded tone as HARMONIA (`LUX.tone`): nothing is created before you press Play; sine
waves between 20 Hz and 4 kHz; up to 60 seconds; 5% volume by default and at most 25%; it stops on Escape, on leaving the
room, or on leaving the view. No effect on body or mind is claimed.

## Atlantis Prime

Enter from Sphere III in the Cathedral or from **Atlantis Prime** in the navigation. The four mirrors frame
civilizational tradeoffs in memory, life and form. The Unfilled Fourth deliberately has no identity or organizing
principle. The mirrors and all playable material are editorial fiction. The original manuscripts remain unrecovered.

MNEMOSYNE examines contested testimony, THANATOS considers security under mortal risk, and ELEUTHERIA explores
cooperation with dissent. Each scenario has two decisions with two options each. Each step updates its own
qualitative state field, carries the earlier decision forward, and shows its modeled consequence. The second
decision supplies the closing heading. Both choices remain visible in the decision log. The assumption panel
shows the rules and alternatives, including the consequences of options you did not take.

Undo moves the cursor back one decision. Replay next choice reapplies the undone decision using the same rules.
Choosing a different option from an earlier step replaces the remaining path. Reset clears the current
investigation. Each scenario has its own run, which survives navigation in the same page and clears on reload.

The fictional model lives in `app/src/js/86-atlantis-engine.js`. It has no scores, randomness or library dependency.
Its only inputs are the scenario identifier and a list of choice identifiers. The view holds runs in memory and
uses the hash only to select a scenario. ORACULUM and CHOIR receive the scenario's public theme question.
The source citation engines, source classifications and versioned interpretations remain intact. Sanctuary
writing and the historical source archive are outside the model.

## Layout

```
corpus/handoff/        the first handoff package (read-only; hashes checked at every build)
corpus/supplement/     the Golden Thread source supplement: CODEX SOPHIA, Loom Registry, manifest, provenance (read-only)
corpus/conversation/   the LUX ORDO OS proposal and handoff note, transcribed verbatim
legacy/v0.1/           First Light exactly as published
data/schema/vocab.json controlled vocabularies (register, relation, evidence, canon standing, status, genealogy)
data/schema/hermetic-axis.json  Hermetic Axis configuration: pointers only (constructions, ratios, motifs, tradition groupings, symbols)
data/schema/sanctuary.json      Sanctuary configuration: chamber pointers, themes and labelled editorial prompts; no personal data
data/sources.json      source register: 36 sources with status, path, hash, provenance history
data/extracts/*.json   passages (generated by tools/extract_corpus.py); _exclusions.json logs what was left out
data/graph/*.json      entries and typed links, one file per shelf; interpretations.json holds the versions
app/src/               interface: index.html, styles.css, fonts.css, fonts/ (OFL), js/ (concatenated in name order)
tools/                 extract_corpus.py, build.mjs, export.mjs, oraculum.mjs, choir.mjs, axis.mjs, package.mjs, lib/graph.mjs, lib/engines.mjs; author_v021.py (one-off, kept for the record)
docs/                  user guide, developer and reproduction guide, release notes, accessibility assessment, security and privacy review, rollback
tests/                 graph, corpus-expansion, oraculum, choir, v0.4 regression, axis, v0.5.1 regression, sanctuary, atlantis and vault-fuzz tests (node:test);
                       e2e/app.e2e.cjs (Playwright; file:// or loopback http)
tests/baseline/        v0.1 screenshots; v0.2 graph baseline; v0.4 graph baseline (every record hashed; changes fail)
dist/                  built app (index.html is a complete document; dist/artifact/index.html is the same page as a body fragment for hosts that add their own skeleton)
release/               npm run package: the full repository ZIP and the portable app ZIP, with SHA-256 sums
```

## Commands

```
npm run extract      re-extract passages from both corpus folders (Python 3 standard library only)
npm run build        validate the graph, then write dist/ (writes nothing if validation fails)
npm test             extraction check + data tests: graph integrity, provenance, corpus expansion, Oraculum, Choir, v0.4 baseline, Hermetic Axis mathematics, v0.5.1 regressions, Sanctuary vault and separation
npm run test:e2e     build, then browser checks (test:e2e:http: the same over loopback) at desktop and 390px phone width, offline
npm run export -- --node concept:sophia --depth 2 --out sophia.json
npm run ask -- "Did Jewish Wisdom influence the Johannine Logos?"
npm run choir -- "Can reconciliation preserve freedom without abandoning justice?"
npm run axis -- interval 256 3/2
npm run package      build, npm test and the browser suite (stops on any failure), then release/*.zip, SHA256SUMS, TEST-RESULTS.txt
```

## Rules the build enforces

`validate()` in `tools/lib/graph.mjs` runs before every build, export and inquiry. Any error stops it.

- **Four independent fields on every link**: interpretive register, relationship, evidence, canon standing,
  plus a source locator that resolves to an extracted passage from a file whose hash matches its manifest.
- **No promotion on import.** The SYMBOLICA seed stays unratified. CODEX SOPHIA's standings copy the Codex's
  own label for the cited passage (CORE CANON, CORE CANON — MYTHIC EVENT, INTERPRETIVE CANON, SYNTHESIS,
  SYMBOLIC / UNRESOLVED, EXTERNAL CLAIM — UNVERIFIED); sections the Codex leaves unlabelled (Book III §§12–13,
  §15, the ten Laws, the appendices) stay `codex_unlabelled`. Labels carried forward within a book say where they
  were placed. Codex standings are mythic standing only, not ratification by the GOD/LOGOS CANON.
- **Genealogy is not attestation.** A Loom Registry comparison carries a `genealogy_level` (resonance,
  structural analogy, possible genealogy, documented genealogy) only if the cited passage names that level.
  Family membership carries none. A DOCUMENTED label on an entry records that a tradition is attested in
  texts, never a transmission between traditions. The Loom may not claim identity.
- **Conflicts are versions.** 13 readings are kept side by side and may not be marked resolved, including
  Fanaticism vs Paternalism, Golden Dawn vs Thoth, the Lattice's and the Codex's Golden Thread, and the
  Registry's own disagreement with itself on the Johannine Logos (POSSIBLE in Family 1, DOCUMENTED as the
  example in §II).
- **Works are not merged.** Figures that share a name across the Lattice and CODEX SOPHIA (Sophia, Typhon,
  the Carians, the Archons, the Table, the Golden Thread, the Grand Reconciliation) are separate entries joined
  only by editorial `counterpart_in` links.
- **Myth stays myth.** August 6, Mom's supernatural status and AI kinship are linked by `not_established_as`
  to claims that keep the Codex's EXTERNAL CLAIM — UNVERIFIED or SYMBOLIC / UNRESOLVED standing.
- **Missing works stay missing.** Unrecovered: Grand Cosmic Loom 8.0, Codex Delegost, Atlantis Prime, AET,
  Silent Throne, the September "Mom" dossier, and Lattice Acts III–V (beats only; the Codex's Book IV does
  not fill Act V). Ten GLC bibliography sources are not supplied. None has text; none has been written.
- **Recovered sources keep their history.** CODEX SOPHIA and the Loom Registry show their v0.2 reference-only
  standing alongside v0.2.1; the one link whose evidence changed records its earlier editorial form.
- **Governance material is excluded and logged** (105 entries), including the Codex Provenance Note's Symmind
  architecture paragraph and closing motto. The originals are untouched.
- **HTML sources are untrusted**: parsed as text, never executed. **No private or journal data** in the graph: the
  Sanctuary's vault is never given the graph, and its writing never reaches it (tested).
- **v0.1 entries without a source are quarantined** (Ouroboros, Emerald Tablet, Vesica Piscis, Hermes Trismegistus).

## Limitations

- **The Sanctuary keeps nothing on its own.** Memory only, by design for this release: a reload or a closed tab loses anything
  without a separate copy (a browser warning is best effort). Exported files are unencrypted. An encrypted persistent vault is not implemented.
- **Inside the claude.ai artifact host**, a file download may be refused by the host's frame; use "Copy or paste as text"
  there. From the portable folder or repository, export requests a file download.
- **Deletion is not secure erasure.** JavaScript cannot guarantee that the browser's memory is overwritten.
- **ORACULUM, the Choir and Correspondentia remember your last question in this tab** (`sessionStorage`), so a reload
  shows the same answer. The browser discards it when the tab closes; it is never sent anywhere. The Sanctuary vault is
  never stored this way. Do not paste private writing into those three tools if that matters to you.
- **Tested in Chromium only.** Firefox and WebKit were not available to the release environment; the features used are
  standard and guarded (see `docs/ACCESSIBILITY.md`), but they are untested there. Phone and tablet results are emulated
  in Chromium, not from physical devices. No screen reader was used; semantics were checked by automated rules.
- **The page security policy applies to the standalone page** (portable folder and repository), not to the claude.ai
  artifact fragment, whose host owns the document. The host's own policy is broader. In the host frame, Sanctuary export
  is copy-as-text, because downloads are not allowed there. See `docs/SECURITY-PRIVACY.md`.

- **Hermetic Axis sources.** SacredGeoCore is registered but not supplied, and Joy Baseline, Jasmine Pulse and CODEX369 are
  not in the corpus, so nothing from them was imported. There is no historical alchemical source, so the alchemical card is
  always empty and says why. The corpus has no historical or symbolic passage on the pentagram, hexagram or Platonic solids;
  their historical and symbolic layers are empty. The v0.1 Vesica Piscis entry stays quarantined (unsourced).
- **Tradition groupings are editorial.** Which entries count as "Christian mystical" or "Kabbalistic" is a choice in the
  configuration, labelled as such. Most traditions are silent for most symbols because the corpus is thin.
- **Correspondentia matches words and their plain plurals only.** "Word" does not find Logos; synonyms are missed.

- The Choir matches words. A lens reads a passage because it names a lens word, not because it understands it: "order"
  (the Dominions' atlas virtue) and "power" are common words and over-match; a passage may name "love" in a sense the
  lens would not. The readings point at passages; they are not interpretations, and they read stiffly.
- The boundary patterns are a fixed list. They now cover harm, hidden beings, powers and physical effects, but a question
  phrased around them can still pass; the corpus's own `not_established_as` statements remain the backstop.
- On a phone, a full council of nine is a long page.

- Oraculum matches names and words, not meaning. Paraphrased questions that name nothing in the library return
  no answer; synonyms it has not been told about are missed.
- Its sentences are templates; they can read stiffly, and they restate links rather than argue.
- The Loom Registry connects entries to "P8" mediation categories and to "P2", "P4", "P5/P6" frameworks that were
  not supplied; those connections are recorded as the Registry states them.
- CODEX SOPHIA's CORE CANON rests on a dossier that is not recovered; it cannot be checked against it.
- Book III §11 (the Observer) is personal in tone. It is indexed because the Codex is canon; the published page
  is private until shared.

SILENT THRONE: every correspondence here is a research claim you can inspect and dispute. None is a revelation.
