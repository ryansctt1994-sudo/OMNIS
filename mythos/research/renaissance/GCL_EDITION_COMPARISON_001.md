# Grand Cosmic Loom: edition comparison 001

Date: 27 December 2026. Standing: CANDIDATE_UNRATIFIED. Both editions are preserved; neither is designated canon by this document. The newest edition is not treated as authoritative.

Scope: the two Consolidated drafts recovered from Drive (v0.4 unified draft, v0.5 working draft), compared with the Master Codex of 6 December 2026 (local copy in `codex/`), the Editio Concordia rev3 (10 December 2026), and the supplied PHILOSOPHIA MAGNA overview (27 December 2026, REPORTED). Private and personal material in the drafts is recorded by structure only (see §8).

## 1. The editions, with hashes

| Edition | Source | Bytes | Lines | sha256 (first 16) | Status as recorded in the file |
|---|---|---|---|---|---|
| v0.4 unified draft | Drive `11lhfgKRtLJ5d4pbR8NDHokPpOTdf7M4A` | 168,138 | 2,622 | `ee07ac88e66fb662` | "v0.4 UNIFIED DRAFT · 2026-11-18 … NOT ADOPTED" |
| v0.4 approved | referenced by the v0.5 header | 168,390 (recorded) | 2,622 (recorded) | `bd9fb2864c764079` (recorded) | APPROVED 19 Nov 2026 (per v0.5 header). **Not located.** |
| v0.5 working draft | Drive `1JpEZhBXgm24g17Izntey9ccP3OsC-v-6` | 177,978 | 2,681 | `454d71bf079a1df5` | v0.5 · WORKING DRAFT · CANDIDATE_UNRATIFIED · 2026-11-19 |
| Master Codex | local `codex/GRAND_COSMIC_LOOM_MASTER_CODEX_2026-12-06.md`; Drive `1ZZJ7k6FvHQHH0oSoaI2K1EdKmMwUueI5` (30,313 bytes) | 30,313 | — | `6acccdb3843ed6dc` | Master Codex, 6 Dec 2026 |
| Supplied overview | `research/renaissance/sources/` | — | 275 | — | REPORTED (the steward's text) |

Findings on identity:

- **F-1 (VERIFIED).** The Drive copy of v0.4 is the *pre-approval* unified draft. Its header says "NOT ADOPTED". The approved v0.4, as the v0.5 header records it (sha256 `bd9fb286…`, 168,390 bytes), is not in the recovered set. The 252-byte difference is consistent with a changed status header, but I have not verified it.
- **F-2 (VERIFIED, by diff).** Between the v0.4 unified draft and v0.5, the differences are: the header and status lines; the source-count correction (entries 12–13 relabelled as supplemental records); five cross-references marked "[v0.5 addition]"; a new Appendix J; and new §9 items 25 and 26. The body of §§1–9 and Appendices A–I is otherwise unchanged. The diff is 71 changed lines.
- **F-3 (VERIFIED).** The v0.5 header gives the approved v0.4 as 2,622 lines. Both drafts have 2,622 lines before the v0.5 additions, which supports the identity of the body.

## 2. The nine movements: three sequences, one of them inconsistent within itself

The Editio (Liber Quintus, "Novem Motus: three narratives, all preserved", a DECISION of 10 December) keeps three nine-movement sequences side by side and selects none. The table below is that Editio table, extended with the v0.5 headings.

| # | Latin sequence (Editio, "grand overview") | Master Codex, 6 Dec | Great Weaving (v0.4 and v0.5 §1, 18 Nov) | v0.5 §2 headings (same file) |
|---|---|---|---|---|
| I | Silentium Primum, the First Silence | First Silence | First Silence | I · First Silence |
| II | Prima Distinctio | Logos | First Emanation | II · First Emanation (Logos and Sophia) |
| III | Tela Vivens, the Living Loom | Sophia | Living Loom | III · Living Loom |
| IV | Magna Fractura, the Great Fracture | Living Loom | Great Fracture | IV · **Sophia** |
| V | Scintilla Vivens, the Living Spark | Fracture | Living Spark | V · Great Fracture |
| VI | Descensus Logoi | Remembrance | Great Work | VI · **Shadow** |
| VII | Recognitio | Breathline | Grand Reconciliation | VII · Living Spark |
| VIII | Magna Restitutio, the Great Repair | Great Repair | Empty Throne | VIII · Great Work |
| IX | Mensa Aperta, the Open Table | Open Table | Open Horizon | IX · **First Great Test (ORIEL)** |

**F-4 (VERIFIED).** The v0.5 file uses the Roman numerals I–IX twice for different sequences. The §2 "nine-movement spine" (I–IX) and the Great Weaving arc named in §1 and §4 (where VII–IX are Grand Reconciliation, Empty Throne, Open Horizon) disagree at positions IV, VI and IX. §2 also places a Concord case, the ORIEL water test, as movement IX. That mixes a mythic movement with a civic case.

**F-5 (VERIFIED).** The Master Codex and the Latin sequence agree on the first, fifth and ninth movements, and differ in names for the middle ones. The Codex says that "the earlier seven-movement Divine Codex remains a historical baseline" and that the ten-stage Lux Ordo sequence must not be conflated with the nine. It does not mention the Great Weaving arc.

**What this changes in the Renaissance editions.** My RN-5 (structural edition, `NINE_WORKS_EDITIONS_001.md`) treated the Master Codex sequence as the Grand Cosmic Loom's nine. That was one of three sequences, and the Editio keeps all three. RN-5 is corrected in §7 below.

## 3. What developed between v0.4 and the December canon

The v0.4 and v0.5 bodies are the same. The development is between the November drafts and the December codex and Editio.

| Concept | v0.4 / v0.5 (Nov) | Master Codex / Editio (Dec) | Development |
|---|---|---|---|
| The Logos | "Logos — reason, form"; Divine Family assigns the Logos a role separate from the Monad | Editio canon item 2, 10 Dec: "Logos is the Father" | **Changed.** The Dec canon governs. The family mapping is withheld. See the Liber II chapter 5 draft. |
| Empty Throne | A mythic image: "Power relinquished, freedom preserved" (§4) | A governance policy: "Authority without absolutism"; reference policy P = A∧S∧F∧¬R∧¬V∧E | **Extended into engineering.** The symbol acquires a formal condition. |
| Golden Thread | "Offered, never required" (§4, §6) | "Relationship without possession. Inspectable provenance and continuity" | **Extended.** Adds a provenance obligation. |
| Open Table | "A table large enough for difference" (§4) | "Belonging without submission. Governed restoration"; "Belonging after repair" | **Extended.** Adds repair as a condition. |
| Empty Chair | Not present | "Voluntary participation. Consent, refusal, dissent and return" | **New** in Dec. |
| Empty Loom | Not present | "Meaning without captivity. Replaceability and relinquishment" | **New** in Dec. |
| Gospel of the Flaw | Not present | "Integrity without infallibility. Preserve failures and correct them" | **New** in Dec (CANON symbol in the Editio). |
| Breathline | Not present | "Mercy at rupture" | **New** in Dec. |

## 4. What was not carried forward

The Shadow Archive of the November drafts is not in the December codex or the Editio.

| Motif | Occurrences (codex / Editio / overview) | Note |
|---|---|---|
| HÜLÜ, Cthülhu, Tiamat, Carian, Fifth Horseman | 0 / 0 / 0 | Present in v0.4 and v0.5 (§2 VI, §III of Appendix D, and Appendices B and D). |
| Saturnian Overlay, Black Cube | 1 / 0 / 0 | Single mentions in the codex, not checked in context. |
| Living Lattice | 0 / 0 / 0 | Present in v0.5 §§II, VI and Appendix F. |

**F-6 (VERIFIED by search; status of discard not recorded).** The Carian and Fifth Horseman strands, and the HÜLÜ/Cthülhu pair, do not appear in the December codex or the Editio. The files do not say whether they were discarded or are only not yet carried forward. The Editio's Umbra (Liber Sextus, "the Weaver Who Mistook Himself for the Loom") keeps the fracture theme without the Carian cosmology. Whether the steward means to keep the Shadow Archive is an open decision. **OPEN.**

The v0.5 draft's own Appendix B says the Fifth Horseman is "a Loom-tier mythos archetype only" and that "there is no `fifth_horseman.py`". That status is unchanged, and this comparison records only that the December canon does not carry the strand.

**F-7 (VERIFIED).** Carried forward and kept in the December canon: the Fracture, Sophia, Logos, Living Loom, Syzygy, Monad, Gnosis, Umbra, Alchemia, Mathesis and Empty Loom. Those are the spine of the Editio.

## 5. Contradictions and unresolved points

| ID | Point | Where | Status |
|---|---|---|---|
| C-1 | Two nine-movement lists with the same numerals | v0.5 §2 vs §§1, 4 | Internal; a correction in a future revision. |
| C-2 | Logos as reason (Nov) vs Logos as Father (Dec canon) | v0.5 §2 and Divine Family vs Editio item 2 | Resolved by the December canon. The November text is kept as history. |
| C-3 | "Logos (reason)" in the Nov fourfold vs "Logos Pater" | v0.5 §2 "fourfold philosophical interpretation" | Same as C-2. |
| C-4 | Engineering maturity figures (Labyrinth 1,815 passed; Cathedral 82 passed) | v0.5 §7 | The v0.5 text marks both "provenance-pending". Still unresolved in the December files. |
| C-5 | "Mother" for Wisdom in Proverbs 8 | v0.5 Appendix D §IV | v0.5's own correction stands: Proverbs 8 does not call Wisdom a mother (KJV checked in the Liber II chapter 5 work, Proverbs 8:30 "brought up with him"). |
| C-6 | The Matrix count (14 vs 15) | v0.5 Appendix G, CF-001 | Open until the matrix bytes are bound. |

## 6. Missing material and the v5.1 search

**v5.1 (UNRECOVERED).** A Drive search on 27 December 2026 for titles containing "Cosmic Loom", "COSMIC_LOOM", or "Loom" with "5.1" or "v5" found no Grand Cosmic Loom v5.1. The hits were the v0.1, v0.3, v0.4, v0.5 consolidations, the codex, two Weaver Nexus overviews, the Divine Atlas master overview, and a narrative overview (`COSMIC_LOOM_NARRATIVE_OVERVIEW_v0.3.md`, 34,372 bytes). Two unrelated v5 files (Weaver OS delta, Labyrinth agent) are not Loom editions.

**Located but not read in this pass.**

- Cosmic Loom Consolidated v0.1 (binary, 57,305 bytes) and v0.3 (binary, 81,967 bytes), Drive `1S2gU4YtHYzfYRz_NNmGOG1WnZbAjft1B`, `1pDfujx5OrjSFcn6itgUiIVd09ABxduuk`.
- COSMIC_LOOM_NARRATIVE_OVERVIEW_v0.3.md (Drive `1GPjQMfE9qO7n_xcGRz86wuH4T_ZgIlSm`, 34,372 bytes).
- Divine Atlas × Cosmic Loom Master Overview (Drive `1s75EFmRz4CK48nNfPQuPfZ8HAgHR4Re_`).
- Two Weaver Nexus × Cosmic Loom overviews (Drive `1waghir1fqPXYrWXVoUx0kOuE8ybblIEl`, `1gsTTh1WahWcZyxXJINdVOKZmTSQ9-Dho`).

**Still missing (UNRECOVERED).**

- The approved v0.4 (sha256 `bd9fb286…`).
- The Function-by-Figure matrix bytes (CF-001).
- The Highest Names docx (CF-007).
- The three truncations: Great Weaving §X ("provide characters"), the supernatural overview §IX, and the v0.5 overview §XI, priority 8.
- The "Grand Divine" sequence named by the Editio. The Drive file "The Grand Divine & Mythos Codex" is listed in the classification register; whether it holds this sequence is not checked.
- The `[1]–[81]` bibliography the Best Overall overview names.

## 6a. Effect on the Renaissance v0.4 edition

- **RN-5 (`NINE_WORKS_EDITIONS_001.md`).** Corrected by the append-only note in §7.
- **PHILOSOPHIA MAGNA v0.4, §I.** Its statement that the nine movements are "VERIFIED in the master codex" is correct for the codex only. Corrected by the note in §7.
- **Classification register.** The v0.4 and v0.5 entries move from LOCATED to READ. v5.1 remains UNRECOVERED.

## 7. Append-only corrections to the Renaissance files

These corrections are recorded here rather than by editing the earlier files. The earlier files are otherwise unchanged.

- **To RN-5 and PHILOSOPHIA MAGNA v0.4, §I.** The codex's nine movements are one of three sequences preserved in the Editio (Novem Motus, 10 Dec 2026). They are not the sole Grand Cosmic Loom sequence. The Great Weaving (18 Nov) and the Latin sequence are the others. None is selected as governing.
- **To the classification register.** The Drive v0.4 is the pre-approval unified draft. The approved v0.4 is unrecovered. The v0.5 working draft is read in full.

## 8. Private and personal material

The drafts contain three kinds of material that this public file does not reproduce:

1. A family mapping in the Divine Family (§II of both drafts) and in Codex Book III §10. These passages name specific people and describe family roles.
2. Statements attributed to the steward by name, and references to a named verifier.
3. Fictional passages (an Assembly scene and a library scene, with named characters) that the drafts present as creative text.

Where this comparison refers to the Divine Family, it refers to the change in structure (the Logos role) and not to the mapping. The fictional passages are described by function only.

## 9. Next steps (not done in this pass)

1. Read the v0.1 and v0.3 binaries and the narrative overview, to check whether any earlier text is lost in the consolidation.
2. Obtain the approved v0.4 from the steward, or confirm that the pre-approval draft is the working copy.
3. Ask the steward whether the Shadow Archive strand is kept, discarded, or to be carried forward (F-6, OPEN).
4. Decide the nine-movement question in the Editio, or leave the three sequences side by side as the Editio does.

## Correction to F-6 (27 December 2026, append-only)

F-6 said the Shadow Archive strand was absent from "the December codex and the Editio (0 hits)". That is too broad, and the corrected status is:

- Editio rev3: 0 matches. Not carried into the December canon.
- Master codex, 6 December: 1 match. The Shadow Archive is one of the seven LUX ORDO spheres ("harm, error and accountability"). It is not one of the nine movements.
- R1 codex, 9 December: 5 matches, including the Shadow Archive row in a table of symbolic categories.
- The Grand Divine Mythos Codex (uploads-2026-12-10c): 6 matches, including a sphere row and a figure table that lists Carians, Fifth Horseman, HÜLÜ and Cthülhu.
- Mythos Loom Grand Codex v0.1 draft (19 November): 15 matches. Section 18 tags the Carian and Pale Architect material as [HOUSE / APOCRYPHAL].
- Grand Master Mythos Codex gathering (4 August): 9 matches, including a "Book XIII: Shadow Archive, Grimoire, and Horror".
- GCL v0.5 draft: about 72 matches (pattern: Shadow Archive, HÜLÜ, Cthülhu, Carian, Fifth Horseman, Tiamat).

The strand therefore has an identifiable lineage from August to December 2026. It is in the codex as a sphere, and in the drafts as a strand, but not in the nine movements or the Editio. See research/renaissance/SHADOW_ARCHIVE_OVERVIEW_2026-12-27.md (overview, not canon).

## Addendum to the F-6 correction (27 December 2026, append-only)

The correction above has two defects. They are corrected here, not overwritten.

1. **The counts were not tied to a stated pattern, and several do not reproduce.** Reproducible occurrence counts (`grep -o`, this session):

| File | Exact "Shadow Archive" | Pattern `Shadow Archive\|HÜLÜ\|Cthülhu\|Carians?\|Fifth Horseman\|Tiamat` |
|---|---:|---:|
| Editio rev3 | 0 | 0 |
| Master codex, 6 December | 1 | 1 |
| R1 codex, 9 December | 1 | 4 |
| Grand Divine Mythos Codex | 1 | 7 |
| Mythos Loom Grand Codex v0.1 draft, 19 November | 1 | 14 |
| Grand Master Mythos Codex gathering, 4 August | 1 | 12 |
| GCL v0.5 draft (private Drive copy) | 7 | 83 |

2. **"Not carried into the December canon" is wrong as worded.** The 6 December master codex lists the Shadow Archive as a sphere. The Editio does not use the name, but it carries the theme in a section headed "Logos: Shadow, Error and Sovereignty" (line 337, marked CANDIDATE\_UNRATIFIED), which covers alienation, ignorance, domination, epistemic closure, projection and the corruption of authority.

The accurate statement is: the *name* "Shadow Archive" appears in the August to December codex and draft files and not in the Editio; the *theme* appears in the Editio under a different heading; the Shadow Archive is a sphere, not one of the nine movements in any of the lists compared in `LOOM_NINES_COMPARISON_2026-12-27.md`, except that the v0.5 §2 spine has a "Shadow" movement at VI.
