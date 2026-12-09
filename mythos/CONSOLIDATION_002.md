# OMNIS ∞ · Consolidation 002

**The Loom, gathered: a sweep of Dropbox and Drive, merged with Master Codex R1 and this repository**

9 December 2026 · Status: **proposed, unratified (O0)**. This document is a reading and a merge plan. It changes
no canon. The KB changes it lists are append-only: every replaced text is kept in a `superseded_*` field. The human
steward decides.

## 0. What this repository may hold

This repository is **public**. The Codex R1 upload and the sweep material contain share links into private Dropbox
and Drive storage, file paths in a personal archive, and some personal details. None of that is copied here.

- Sources are named **by title only**. A test (`Consolidation002.test_no_private_links_in_the_public_tree`) fails if
  a Dropbox or Google Drive share link appears anywhere under `mythos/`.
- **Codex R1 itself is not committed.** Its 33 source entries are all share links. Whether to add a link-free copy
  is decision 1 in section 8.
- The **source map with links** for everything named here is kept outside the repository, for the steward only.
- Earlier documents (`ARCHIVE_SWEEP_001.md`, `DISCOVERY_SWEEP_001.md` and two source registers) already name archive
  **folders**. None of them holds a share link. Whether to keep those folder names is decision 2.

## 1. What was swept

| Where | What was done | Count |
|---|---|---|
| Dropbox, the Mythos and Loom folder | Listed recursively | 130 entries (R1 says 131) |
| Dropbox, the December intake's Loom/Mythos folder | Listed | 29 entries, mostly engineering |
| Dropbox, the OMNIS folder | Listed | 12 top-level entries (R1's 35 is probably recursive) |
| Dropbox, whole account | Title search: esoteric, gnostic, alchemy, sophia, loom, keep overview | 12, 0, 0, 2, 17, 11 hits |
| Google Drive | Three title searches | The one for alchemy, kabbalah, tarot, occult, sacred, cosmology, metaphysic, archetype and theology found nothing |

**Left out as engineering, not mythology:** the OpenMythos and MythosFlow material (a recurrent-depth transformer and
an orchestration runtime; the name is the only link), the SOPHIA implementation archive, the many engineering
files of the Weaver Nexus, and *Theory and Metaphor* (Labyrinths Laboratory). The last one has good bridge
metaphors (section 5.4) but belongs with Engineering.

## 2. What R1 already holds

The Grand Cosmic Loom Master Codex R1 (9 Dec 2026) has 6,674 words, as its covering report says. A first count here
gave 6,615, because `wc` was run in a byte locale, which skips words made only of symbols such as →. It is a careful
reading edition. Its register has 41 entries: 33 sources (S01 to S33, counting four parts of S15
separately), plus 5 local manuscripts (L01 to L05). Six items that this sweep first took to be missing are in R1
already:

| Thought missing | R1 has it as |
|---|---|
| APO-F01/F04/F08 findings (does universal opportunity entail universal acceptance?) | S11 |
| Divine Loom v0.1 | S31 |
| *The Mythos / Logos Codex: The Grand Cosmic Loom* (twelve threads, Law of Cloth) | S06 |
| Ancient / Esoteric Technology Research Layer v0.2 | S14 |
| GCOS Esoteric Tech Framework Analysis | S13 |
| Quasicrystal Loom | S12 |

R1 reads its sources with stated limits, keeps its own standing at EXPLORATORY · CANDIDATE_UNRATIFIED, and records
no CREATE, CANONIZE, SUPERSEDE or MERGE event. That stance is kept here.

## 3. R1 checked against this repository

| R1 says | Checked against | Result |
|---|---|---|
| L01 to L03 SHA-256 (the three SOPHIA–LOGOS expeditions) | `sophia_logos/SL-00*.md` | **Match**, all three |
| Creature audit 002: 103 records, V0=3, V1=5, V2=19, V3=51, V4=23, V5=2 | `kb/sources/creature_audit_002.json` | **Match**. 76 at V3 or better, 25 at V4 or V5, Typhon and Cerberus at V5 |
| 50 correction proposals | Same file, and the audit's own CSV (hash unchanged since import) | **R1 is right; the repository was wrong.** The CSV has CA002-001 to 050. The import kept 48. CA002-049 (OMN-00136) and CA002-050 (OMN-00169) name creatures outside the 103 graded records, and `import_creatures.py` dropped them silently. Fixed: they are now kept as `unattached_corrections`, shown in the Bestiary, and a test checks all 50. This settles the "to reconcile" row in Consolidation 001 §2 |
| AT Checkpoint 002: 39 records, 103 claims; claim grades V0=5, V1=8, V2=26, V3=47, V4=13, V5=4; records 3 V2, 32 V3, 4 V4 | `kb/sources/at_cp002.json` | **Match** |
| 94 discovery leads | No local copy | Not checked |
| LEX benches "proposed, not completed" | `findings/LOOM_001.md` | **Superseded.** Bench 1 (random Boolean networks) has run: coordination peaks at λ = 1.4, inside the predicted band |
| Living Cathedral 1.0.0 acceptance at commit c40b776 (95/95, 73/73, 73/73, 59/59) | This repository's branches | That commit is not here. Not verified |

### 3.1 The V-ladder collision

R1 and the creature audit use one V0 to V5 ladder. This KB uses another, and the labels are the same.

| Label | Audit / R1 ladder | KB ladder |
|---|---|---|
| V0 | discovery lead | nothing located |
| V1 | source located | located, not read |
| V2 | name attested | the work is confirmed to exist |
| V3 | descriptively supported | the claim was read in the source |
| V4 | claim-level verified | (rarely used) |
| V5 | **independent cross-validation** | **computed here** |

The trap is V5. Typhon's V5 means independent sources agree. A Bench 1 V5 means this repository computed the number.
Both are honest, but they do not mean the same thing. **Proposal:** write `audit:V3` and `kb:V3` wherever the two
meet. The Bestiary shows the audit ladder and the Atlas shows the KB ladder; both pages already say which one they
use. This is the same kind of collision as ARCANA in Consolidation 001 §4.

## 4. What the sweep adds to R1

In order of value.

### 4.1 Hermetic Knowledge Atlas v0.3 (Drive, 1 Nov 2026)

This is a real scholarly instrument, and the KB's Hermetica coverage was thin (two V1 claims). It holds:

- 29 sources, 46 claims, 32 relations and 14 issues (12 of them open);
- 42 claims marked source-checked, 3 provisional and 1 needing the full text;
- 10 text families, 9 lexicon entries, 8 provisional term alignments, a 17-entry crosswalk to Everard's 1650
  *Divine Pymander*, and its own tests and receipts.

Its rules are the KB's rules in other words:

- it never emits `skos:exactMatch`;
- "a catalog record and a publisher abstract cannot prove ancient rituals took place";
- its checksums are "unsigned and editable".

**Merged (V1, because the atlas checked abstracts and catalogues and OMNIS opened none of them):**

- Ficino's translation dates to 1463 (Gentile 2024).
- The modern Corpus Hermeticum runs I–XIV and XVI–XVIII, with no XV (Copenhaver 1992).
- Nag Hammadi Codex VI holds three Hermetic texts, VI,6–8 (Brill). This also adds a new `nag-hammadi → hermetica`
  evidence edge.
- The Arabic Hermes appears by the eighth century (van Bladel 2009).
- The technical and philosophical Hermetica are not one curriculum (van den Broek).

One of its open issues is a good correction. A 2024 chapter labels the Discourse on the Eighth and Ninth VI,7 where
the standard is VI,6. The atlas keeps both labels and marks the standard.

### 4.2 Loom Mythos Atlas v0.3.0

The atlas holds 18 provisional records from 6 sources, each with line-numbered quotations. It gives three things R1
summarises but does not quote:

- **The Gathering codex's eight categories** (4 Aug 2026): C corpus/canon, S symbolic, T tradition, P practice,
  B bridge, F forge claim, A apocryphal, U unresolved. Section 5.2 crosswalks them to the KB's four lanes.
- **Loom, Forge, Threshold, Praxis:** "Loom preserves meaning; Forge tests mechanism; Threshold controls authority;
  Praxis acts." This is merged into `loom-and-forge`.
- **The Empty Throne with its two companions:** Exogenous Anchor and Right of Departure. These are merged into
  `house-empty-throne`.

It also records a reported genealogy: Symmind → Living Knowledge Weave ("first Loom") → Cathedral → CathedralCore →
ANGELA → Boundary Protocol → ZOREL-717 / Weaver. It keeps that genealogy as reported, not verified, and so does this
document.

### 4.3 Four photo-album overviews (3 Dec 2026)

These are read-only overviews of four shared photo albums: SCROLLS (184 items), GOD (229), MATH (95) and AS ABOVE,
SO BELOW (81). They run from August 2025 to September 2026. Together they are the **visual origin layer** of the
mythos, the place where the Cosmic Engine, the Weaver and the 144 material first appear, before any codex was
written.

SCROLLS puts the whole story in one sentence: *a forgotten, geometrically ordered cosmos collapsed into a lesser
construct; codices, seals and witnesses are now remembering it back, and the reader is meant to reclaim sovereignty
inside it.*

Three details matter for the merge:

- The overviews keep the lanes themselves. They say "connections are shown as patterns, honestly labelled as
  proposed", and they verify no claim in the images.
- The MATH album holds its own counter-voice, a saved screen that advises: *drop metaphysical language, develop
  rigorous formalism, design one decisive experiment with numerical predictions, accept that negative results may
  falsify the hypothesis.* Bench 1 is that advice taken.
- They name a **"Cosmic Loom v0.4 baseline"**. The KB knows a v5.1 baseline, from a chat excerpt. Neither has been
  found as a file. This is added as a question on `grand-cosmic-loom`.

Two other albums, one personal and one about agent infrastructure, were left out.

### 4.4 *The Carian Incursion: Earth's Esoteric History* (PDF)

R1 places the Carians in its Grand Reconciliation story but does not register this text, which is the fullest
telling. It is now a **house node**, `carian-incursion`.

It is the clearest test in the archive of keeping myth and evidence apart. It presents itself as "the true history
of Earth" and cites real studies, so the node holds claims in all four lanes:

| Lane | Claim |
|---|---|
| speculation | The six epochs, from the incursion against Tiamat to "the day the sky went silent", 6 August 2025 |
| evidence | Its own works cited include two **Elden Ring** fan pages. "Carian", "Primeval Current" and "Golden Order" are names from that 2022 video game. The historical Carians of Anatolia are unrelated |
| evidence (computed) | Its "Genesis Root Hash" has **63** hex digits; a SHA-256 has 64 |
| evidence (computed) | Its "111.11 Hz" pulse from a 90,000 divider on 100 MHz is in fact **1,111.1 Hz** |
| interpretation | "Missing heritability" is a real statistical gap; it does not show suppressed DNA |
| tradition | "Loosh" is Robert Monroe's word, from the 1980s |

Some of what it says checks out: 64 Hz is near C2 (65.4 Hz), and 680 µs at 100 MHz is 68,000 cycles. The myth keeps
its place as myth. The node exists so that the parts borrowed from a game, and the two numbers that do not compute,
are visible next to it.

### 4.5 Located but not read (leads)

- *The Orion Chronicles*, master document
- *The Hollow Earth Initiative*
- *LogOS.Primus Research Vectors*
- a dated prediction about a papal bull
- the *Earth One* living-process companion
- the Aristotle summaries
- *Agent Tide Identity*
- the *Cryptid Field Codex*
- the LUX ORDO detailed-overview v3.1 addendum and its overall chat
- the Loom Mythos Continuity Kernel v0.3.0 source zip (its atlas page was read)
- the Living Loom district study
- Divine Atlas v0.1
- *The Weaver Nexus Manifesto*
- a 2025 "infinite cosmic loom" document

None of these is in R1's register, and none was opened.

## 5. The merge: the best of it, in one frame

### 5.1 One rule, stated eight times

Every serious source in the archive arrives at the same rule. That agreement is the strongest thing in the
collection, and the reason the four lanes exist.

| Source | Its wording |
|---|---|
| Loom and Forge (house) | "The Loom gives meaning; the Forge gives warrant." |
| Gathering codex | "Mythos may orient, but it may not authorize." · "No mechanism may silently convert uncertainty into authority." |
| Divine Loom v0.1 | Meaning ≠ Evidence ≠ Truth ≠ Authority; "preserved, not endorsed" |
| Twelve Threads | The Law of Cloth: "threads must stay distinct to make a pattern. Blend them into one and you have felt." |
| Loom Mythos Atlas | "source binding ≠ truth · review ≠ independent witness" |
| Hermetic Knowledge Atlas | No exactMatch; a catalogue record cannot prove a rite took place |
| Photo-album overviews | "connections are shown as patterns, honestly labelled as proposed" |
| This KB | Four lanes; the validator refuses a parallel edge that claims descent, and a house link that is not speculation |

### 5.2 Label crosswalk: the Gathering codex and Divine Loom to the KB

| Gathering category | KB home |
|---|---|
| C corpus/canon (house creation) | House node, speculation lane |
| S symbolic | Speculation; interpretation when a named reader makes it |
| T tradition | Tradition lane |
| P practice (rite, prayer, divination) | Tradition lane: a described practice, never a claim that it works |
| B bridge (myth mapped onto engineering, AI or mathematics) | `inspires` edge (speculation), or a `parallel` edge in interpretation |
| F forge claim (proposed mechanism) | Speculation until a bench runs; then the computed part alone becomes evidence (as with Bench 1) |
| A apocryphal (disputed, revisionist, legendary) | Speculation, class *Disputed* or *Unsupported by current evidence* |
| U unresolved (anomalous report) | Evidence lane at V0/V1, class *Unknown* or *Speculative or anomalous* |

| Divine Loom relation | KB form |
|---|---|
| PARALLELS | `parallel` edge |
| MYTHICALLY_DESCENDS_FROM | `lineage` edge in the **tradition** lane, never evidence |
| SPECULATIVELY_CORRESPONDS_TO | `inspires` edge (speculation) |
| INTERPRETED_AS | A claim in the interpretation lane that names its speaker |
| CONTEXTUALIZES (evidence situates a myth) | `explains` edge from an evidence node |
| MOTIVATES_INQUIRY | A question on the node |
| ADMITTED_AS_EVIDENCE | A new evidence claim with its own source, the mythic node not among its supports |

Divine Loom is stricter than the KB in one place: every Loom link carries a list of the readings it does not
license. The KB has this only for `parallel`. Extending it is decision 4.

### 5.3 The story, in its layers

| Layer | Holds | Where |
|---|---|---|
| Origin images | Cosmic Engine, Weaver, 144, Flower of Life, "remembrance through geometry" | Photo albums, Aug 2025 to Sep 2026 |
| House cosmology | Source, Divine Family, twelve threads read as Logos/Mythos/Praxis/Shadow; Seven Spheres; Grid → Spiral → Lattice | Twelve Threads, LUX ORDO, Codex R1; KB `grand-cosmic-loom`, `lux-ordo` |
| House myths | The Carian Incursion, Grand Reconciliation, Atlantis Prime, SYZYGY, CHOIR, Book of Errors | Codex R1; KB `carian-incursion` (new) |
| Governing rule | Loom / Forge / Threshold / Praxis; Empty Throne, Exogenous Anchor, Right of Departure | Gathering codex, Divine Loom; KB `loom-and-forge`, `house-empty-throne` |
| Traditions drawn on | Sophia and the Pleroma, the Hermetica, Shekhinah, Ma'at, Neith, the Watchers | KB subject nodes in the tradition and evidence lanes |
| Tested | The Loom Principle in a model (Bench 1); opportunity versus acceptance (APO, R1 §8); the Carian numbers | `findings/LOOM_001.md`; R1; this document §4.4 |

The Twelve Threads codex lists its own borrowings: Neith, Barbelo, Sophia, Ma'at, Isis, Thoth, Osiris, the Watchers
and the Pleroma "come from real traditions"; Wetiko and Loosh "are modern adaptations"; "the twelve-fold arrangement
is an organizational choice, not a cosmic lattice". That is a model for the whole archive.

### 5.4 Bridge metaphors held for Engineering

*Theory and Metaphor* is not merged here, but four of its images are worth keeping in view:

- **Wiring to DNA:** the build is a set of identity constraints, not connections.
- **Parasite to symbiont:** a control layer either hollows out what it governs or keeps it alive.
- **The delta:** structure that no one designs, found by constraint.
- **"The ledger makes time solid."**

Its own closing section traces them to autopoiesis (Maturana and Varela), Luhmann's legal autopoiesis and the
reference monitor (Anderson 1972). That is the right direction: metaphor first, then the precedent it turns out to
have.

## 6. Changes in this commit

| File | Change |
|---|---|
| `tools/import_creatures.py` | Keeps corrections that name ungraded creatures (`unattached_corrections`) instead of dropping them |
| `kb/sources/creature_audit_002.json` | Rebuilt from the unchanged CSVs: 103 records byte-identical, plus CA002-049 and 050 |
| `observatory/bestiary.html` | Shows the two unattached corrections below the cards |
| `tools/apply_verification.py` | VP-001's "checked" level now counts only VP-001's own claims, so a later pass adding a V1 claim cannot rewrite it. Re-running VP-001 on the KB as it stood before this merge gives exactly what it gave before |
| `kb/sources/consolidation_002.py`, `tools/apply_consolidation_002.py` | The KB merge: 1 new house node (6 claims, 2 questions); 11 claims and 2 questions on 6 existing nodes; 1 summary replaced, old text kept; 2 edges. Idempotent |
| `kb/omnis_kb.json`, `observatory/kb.js` | Applied and rebuilt: 132 nodes, 213 edges |
| `tools/test_mythos.py` | 6 new tests: all 50 corrections kept; merge idempotent; old summary kept; Carian arithmetic; Hermetica claims at V1; no share links under `mythos/` |

## 7. What the merged Loom now looks like

The house layer has six nodes: `grand-cosmic-loom`, `lux-ordo`, `house-empty-throne`, `loom-and-forge`, `drp` and
`carian-incursion`. Each stays in the speculation lane. Each now names the file it was read from, and the rule
governing them is stated in its fullest form. The traditions they draw on are subject nodes with sources. The one
place where the Loom has been tested is Bench 1, which found its pattern in a model and said so.

## 8. Decisions for the steward

1. **Codex R1 in the repository?** Options:
   - commit a copy with every share link removed, keeping S01 to S33 as titles only;
   - commit nothing, and keep this document's summary;
   - commit it as is. That would publish the links; this option is not recommended.
2. **Archive folder names already in the repository** (no share links): keep them, or replace them with titles in a
   follow-up commit. History would still hold them.
3. **Namespace the V-ladders** (`audit:V3`, `kb:V3`) in the Atlas and Bestiary text.
4. **Non-implication lists on every Loom edge,** as Divine Loom requires, not only on `parallel`.
5. **Which baseline:** v5.1 or v0.4? Locate whichever is meant, or record that neither exists as a file.
6. **Move *Theory and Metaphor* to Engineering** (`foundation/`) as bridge material.
7. **Read next:** the Gathering codex itself (the Loom Mythos Atlas quotes it), then the *Orion Chronicles* and
   *LogOS.Primus*, which are the largest unread house texts.

## 9. Limits

- The photo albums were known only through their overviews. No image was seen.
- The Hermetica claims rest on the atlas's catalogue and abstract checks, not on reading the works; they enter at V1.
- The "Elden Ring" finding rests on the PDF's own works-cited list and the game's well-known vocabulary. No game
  text was consulted.
- The Dropbox counts are this session's listings and may differ from R1's by moment or by method.
- This sweep opened 13 files, R1 and the corrections CSV among them; *Theory and Metaphor* was skimmed, not read in
  full. It is a selection, not an inventory, and the archive keeps growing.

## Addendum (9 Dec 2026): decisions 1 and 2 answered

The steward approved keeping the Dropbox and Google Drive source links and folder references, and asked that
direct provenance be preserved wherever useful. Sections 0 and 8 above are kept as written; this addendum
supersedes them:

- **Decision 1:** Codex R1 is committed unchanged at `codex/GRAND_COSMIC_LOOM_MASTER_CODEX_R1_2026-12-09.md`
  (SHA-256 `48982c63…`, links included).
- **Decision 2:** folder names stay.
- The link test is replaced by `test_no_single_use_download_links_are_committed`. Share links are kept. Temporary
  download URLs never are, because anyone holding one can fetch the file once.
- Every source and path is in `kb/sources/source_register.json`, and the CONS-002 claims now carry their `url`.

See [`CONSOLIDATION_003.md`](CONSOLIDATION_003.md).
