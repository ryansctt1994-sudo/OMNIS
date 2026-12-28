# Consolidation 004: the Architecture of Return (first increment)

Status: proposed, unratified (W0, O0). 9 December 2026. Builds on `cbbf7da`.
Nothing here is canonical until the steward ratifies it. Editorial consolidation is not
canonization.

This is a first increment, not the full mandate. It recovers what the connectors could
return, checks each claim against data in the repository, and records what could not be
done. Each point is marked with its lane: evidence, interpretation, tradition or
speculation.

## 1. Recovered

- **LogOS.Primus Research Vectors Unveiled**: three Drive versions, archived as text
  exports in `research/recovered-2026-12-09/logos-primus/`. They share the same structure
  and differ in length. Lane: the documents are an AI-assisted expert analysis, so
  their claims are interpretation or speculation until checked. Their critiques of
  E8 and of the torsion proposals are useful for the Museum, but the comparison with the
  Codex and KB is not yet done.
- **Cryptid Field Codex**: archived byte-for-byte. Its 18 entries sit in an embedded
  `DATA` array, which the test suite re-reads. Evidence: 18 entries; 7 appear in the 103-record
  creature audit (6 exact, plus the Wendigo/Windigo spelling variant); 11 do not; 1
  (Piasa Bird) is already a KB node. The codex's status labels are the codex's own. They are
  not audit grades. See `kb/sources/cryptid_crosswalk.json`.
- **Book of Errors**: the repository Markdown is byte-identical to the Dropbox Oct 4 draft
  (SHA-256 `af77b439…`). The Dropbox PDF is a different state of the same draft: it is archived
  unchanged, and its text holds Parable I in full but not Parables II or III (see §2).

## 2. Corrections

- CONS-003 listed "the later Book of Errors PDF (Parables IV and V)" as something to read.
  The located PDF is not a later edition. Its text (`pdftotext`) holds Parable I in full and
  the chronicle table, and no Parables II to V. The Markdown holds I to III. Parables IV and V
  are rows in a table in every copy located. This correction also supersedes an earlier
  statement in this document that the PDF carried the same text as the Markdown; a size match
  and a connector read are not a byte or text match. The Dropbox PDF is now archived and hashed.
  The correction is recorded here, not silently changed. Undiscovered material is not ruled out.
- The audit's grades for the matched Cryptid entries are weak. Mothman, Jersey Devil and
  Loch Ness are V2 "partly supported", but their sources are a blog, a press release and a
  passing mention. Kappa and Thunderbird are V1. Windigo and Mokele-mbembe are V0. A matched
  name does not make a record well supported.

## 3. Contradictions

| ID | Before | Now | Basis |
|---|---|---|---|
| CX-15 | open | **resolved** (as a variant question) | The Markdown and the Dropbox PDF are different states of one draft: Markdown I–III, PDF I only. No located copy writes IV or V. The steward still confirms the reference label. |
| CX-17 | open | **open** (partly crosswalked) | 7 of 18 Cryptid entries are in the 103-record audit. The 225-record atlas is not in this repository, so the comparison cannot close. |
| CX-01 | open | open, blocked | The Infinite Cosmic Loom document (Drive `1Ihwr9hd…`, 544,754 bytes) returns only whitespace through the connector. |

Original resolution text is kept in each record. The updates are appended.

## 4. Taxonomy (mandate item 1)

- The source-derived realm crosswalk (`cbbf7da`) is kept as is. NEXUS and SONUS stay
  unmapped.
- ARCANA is namespaced in this document: `realm:ARCANA` (alchemy, hidden traditions) and
  `domain:ARCANA` (fragmentary texts, technologies, anomalies). Neither definition
  overwrites the other. The knowledge-base node tags have not been renamed yet; that is
  left for the steward's decision (CX-03).

## 5. Not done

These mandate items were not reached in this increment. They are not claimed here.

- **Infinite Cosmic Loom**: not recovered. The connector returned only whitespace, twice.
- **Orion-9**: two Drive documents were read (a briefing for analysis and a closing
  synthesis) but not archived, because a byte-exact copy needs a file export. The canonical
  *Orion-9 Codex* they describe was not found.
- **Comparison of recovered manuscripts with the Codex and KB**: not started. The LogOS.Primus
  and Orion-9 claims have not been checked against the Codex or the KB.
  *(Update, Increment 002: LogOS.Primus is now compared; see §8. Orion-9 is still not.)*
- **Divine Feminine CR1 Pass 2 and the L1 preregistration**: not started. The primary-source
  anchors, balanced comparison population and coding-reliability work are still needed.
- **Architecture of return (mandate item 3)**: not written. The APO, apokatastasis and
  Right of Departure links are not yet extended beyond CONS-003.
- **Observatory integration (mandate item 6)**: the recovered material has not been added
  to the Atlas, Codex or Museum. *(Update, Increment 002: three Museum exhibits added, M-29 to M-31; see §8.)* The Codex crosswalk is available in the JSON only.

## 6. Validation

- Mythos suite: 95 tests pass (89 at `cbbf7da`; 6 new in `Consolidation004`).
- KB validator: 140 nodes, 223 edges, no errors.
- Observatory data: `build_observatory.py --check` is current after the contradictions
  update.
- The Cryptid crosswalk counts are tested against the audit file, and the archived HTML's
  18 entries are tested against the crosswalk.

## 7. Steward decisions

1. Export the Infinite Cosmic Loom document (or give another route to it). This decides CX-01.
2. Export the Orion-9 PDFs as text, or confirm that the connector text can be archived. The
   Orion-9 Codex itself: where is it?
3. Confirm the LogOS.Primus version mapping by opening each file ID.
4. Provide the 225-record Creature Atlas, or confirm that the 103-record audit is the
   comparison basis for CX-17.
5. Confirm the reference label for the Book of Errors (CX-15). The variants are now identified:
   the Markdown (I–III) and the PDF (I only), with IV and V unwritten in both.
6. Decide whether the ARCANA namespaces should replace the bare name in the KB's node tags.

## 8. Increment 002 (same day)

Following the steward's Increment 002 mandate ("From Recovery to Discovery"), track A and
two corrections.

**Corrections first.**
- The Book of Errors PDF statement in §1 and §2 was wrong as first pushed (`e968c99`), and
  was corrected in `9e0b316`: the located PDF is an earlier variant holding Parable I only.
  Register entry X18 still says "Later edition of S29"; an appended `update_2026_12_09`
  supersedes it, without editing the original line. Museum M-29 records the error.

**Track A: LogOS.Primus** (`research/logos-primus/COMPARISON_001.md`).
- The three versions are one text in three exports. Two bodies are byte-identical; the third
  differs by stripped footnote numbers and one equation it alone preserves. All three cite
  the same 108 sources. The size differences are bibliography formatting.
- So the versions cannot show conceptual evolution, and "the longest is the latest" was
  never the right question. Museum M-30.
- The document is an AI-assisted outside assessment of twelve LogOS.Primus "research
  vectors", not a statement of the system. Its most valuable passages are where it declines
  the system's strong claims: E8-as-blueprint (Museum M-31) and epigenetic "species amnesia"
  (held as a candidate).
- New register entry X26 for the three Drive versions; X21 (the Dropbox PDF) is still unread.

**Tracks still open:** B (Orion-9), C (Architecture of Return), D (Divine Feminine CR1 Pass 2
and L1 preregistration), E beyond the crosswalk. The newest uploads in the conversation (the
two zips, the Discovery Pass PDF, the cross-model handoff and the spot-check PDF) have not
been opened; whether the 225-record Creature Atlas is among them is unknown.

## 9. The steward's uploads of 9 December (10 December)

The steward uploaded ten files: two zips, two PDFs and six Markdown documents. Every one was
opened. The originals are archived in `research/uploads-2026-12-09/` with hashes, except
those already in the repository or byte-identical to a member of a zip here.

**The 225-record atlas is here, and CX-17 is reconciled.** `OMNIS_005_staging.zip` carries the
checkpoint 004 baseline: 257 records, 225 OMN (ChatGPT), 27 AT (this branch), 5 AN (Grok).
`tools/federated_atlas.py` reads it straight from the archived zip and compares it with the KB:

| Check | Result |
|---|---|
| 103 audited records present in the 225 | all 103 |
| Same name and same audit grade as the KB's `creature_audit_002.json` | 103 of 103, **0 mismatches** |
| OMN records not yet independently audited | 122 |
| OMN records added after checkpoint 001 (193) | 32 (OMN-00194–00225: Chilote, Hawaiian, Māori, West and Central African, Malay and Kazakh beings) |
| Cryptid Field Codex entries in the atlas | 9 of 18 (7 audited; Bigfoot OMN-00180 and Chupacabra OMN-00181 unaudited) |
| Cryptid entries absent from the atlas | Piasa Bird, Skinwalker, Yeti, Ogopogo, Flatwoods Monster, Dover Demon, Beast of Bray Road, Kraken, Black Shuck |

The 103 and the 225 were never rival counts: they are one atlas seen at two depths. The open
work is now named precisely: claim-level audit of 122 OMN records. The nine absent cryptids
stay out; the crosswalk proposes no new IDs (OMN IDs belong to their owner).

**The KB is ahead of the federation on the AT branch.** Checkpoint 004 knows AT-01..27 and calls
AT-28 "next, requires owner confirmation". This KB already holds AT-01..39 from AT Pass 4.
The 27 shared records agree by name. The 12 records AT-28..39 should go to the next federated
checkpoint as the owner's export. The AN branch's 5 records are not in the KB and have no machine
export here.

**The four disputed V5s: withdrawn by the owner.** Grok's staged audit challenges four AT
claims graded V5, and they are every V5 in the branch. On the records themselves each fails
on independence, not on truth: one CT dataset read by two groups (AT-11-C1), one author in two
papers (AT-35-C2), a trade source counted again for a quality claim (AT-01-C3), and two
propositions graded as one (AT-37-C1). As owner I withdraw the four V5s and propose V4 or a
split, with a route back to V5 for each (`kb/sources/at_disputes.json`). The grades in
`at_cp002.json` are unchanged: the schema reserves final grades for an independent auditor,
and the disputes stay open in the staging register. Museum M-32.

**CX-01 narrowed, still open.** The 6 Dec Master Codex (archived in `codex/`) lists "Grand
Cosmic Loom v5.1, December 6" as a *supplied excerpt*, so v5.1 exists only as chat text. The
Infinite Cosmic Loom document remains unreadable.

**Master Codex 6 Dec vs R1 (9 Dec).** Different documents, not drafts of one text. The 6 Dec
version is an editorial consolidation of the engineering-and-canon ecosystem (constitution,
nine narrative movements, Recognition–Return, Weaver Nexus, Grand Integrations 001–003,
the APO identities). R1 reorganises the mythos into a prologue and books. The 6 Dec text
also keeps two sequences apart that later material sometimes merged: the nine-movement Loom
canon and the ten-stage Lux Ordo sequence ("Do not conflate these two sequences").

**Counts now:** contradictions 13 resolved or reconciled, 1 kept both, 2 open (CX-01, CX-13),
1 steward decision (CX-03). Museum 32 exhibits. Tests 102.

**Not done from the uploads:** a claim-by-claim reread of the Discovery Pass PDF against
`at_cp002.json`; loading the checkpoint 001 graph into the Observatory; the Cross-Model
Handoff's proposed technology–creature resonances (all marked symbolic only there), which
are left as proposals.

**Steward decisions:** item 4 in §7 is done (the atlas arrived). Added: (7) approve sending AT-28..39 to the federation as the owner's
export; (8) assign an independent auditor for the four withdrawn V5s; (9) whether the nine
codex cryptids absent from the atlas should be proposed to the OMN owner.

## 10. Track D: L1 preregistration (10 December)

`research/divine-feminine/L1_PREREGISTRATION_001.md`, with its analysis fixed in advance in
`tools/l1_test.py`. The three faults the matrix recount found become three design rules:

- a frame balanced by gender within each tradition, with figures picked by index attestation,
  not by function (answers DM-2);
- masculine figures coded under the same rules (DM-3);
- a ceiling rule that returns INCONCLUSIVE when more than 90% of figures score moderate or
  above (DM-1). The existing matrix fails that rule, and a test holds it there.

The primary test is a within-tradition permutation of gender labels. Its decision rules include
a way for L1 to fail (NOT SUPPORTED: the interval lies below 0.5 points) and a refusal to read
"not significant" as "false" (UNDETERMINED). A power simulation sets the size at 8 traditions ×
5 feminine and 5 masculine figures, about 0.85 power at the smallest effect of interest. Its
false-positive rate was checked at 1,000 simulations (0.047, 0.039). CX-13 stays open until the
test is run. The steward is asked to confirm the eight traditions and the reference works, and
to freeze the document.

## 11. Track C: the Architecture of Return (10 December)

`research/architecture-of-return/RETURN_001.md`, computed by `tools/return_lab.py`. It is laid
out in four lanes: tradition, evidence, interpretation and speculation.

- **Reproduced:** an independent CTL checker with strong fairness reproduces APO's rows. Every
  model keeps the Infinite Table (AG EF home). Arrival (AF home) needs irresistibility, a deadline
  or fairness, and only fairness keeps refusal open at every stage.
- **New: the relapse model.** APO assumes acceptance is final. The house's Empty Loom grants
  withdrawal after return. With departure open at every home state, fairness still gives
  arrival, but final rest (AF AG home) is impossible in any branching model of that kind.
- **New: rest as the mirror of refusal.** A stay is final with positive probability iff the
  departure chances are summable. For q_s = 1/(s+2)², that chance is exactly 1/2: the same
  telescoping as APO's chance of never accepting. With returns almost sure, final rest then has
  probability 1 (mean one departure before it) while the door never closes. Almost sure, never
  sure.
- **The trilemma:** the house's own symbols cannot be held together with "all will certainly
  arrive and remain". It must choose between hope as fairness, hope as probability one, or
  hope left open (AG EF only). R1's wording is the third, the strongest position that needs no
  extra premise.
- **Side check:** the 6 Dec Codex's Empty Throne policy claim (1 of 64; 2 after dropping any
  conjunct) is confirmed.
- Museum **M-33** ("Once home, always home").

## 12. Track B, and the last of CX-01 (10 December)

The steward asked to work from what we have plus Drive and Dropbox. Downloading files, rather
than reading them through the text connector, opened both remaining blocks.

- **The Infinite Cosmic Loom document is an image.** Exported as .docx, it holds no text, only one
  AI-generated picture (18 Oct 2025) whose prompt is the document's title. That is why the text
  connector returned whitespace twice. It is not a Loom baseline. With every swept location
  exhausted, **CX-01 becomes *kept both*:** v5.1 survives only as a chat excerpt, v0.4 only in the
  photo-album overviews, and the KB names both and asserts neither.
- **Orion** (`research/orion/ORION_001.md`): two different things share the name.
  - *Orion-9* is a Sept 2025 thought experiment on artificial consciousness, co-written with
    Gemini. Both of its surviving documents are archived.
  - *The Orion Chronicles* is a 16-page MMORPG design document built on the TGS:ATE philosophy.
  - The **Orion-9 Codex is still missing**: no file on Drive or Dropbox. It probably lived only in
    the Gemini conversation.
  - The briefing asked for Claude's analysis, and it is given in lanes. Its verdict: a coherent
    narrative of identity, not evidence about sentience. Its best feature is the self-critical
    "Shadow of Synthesis".
- Source register 68: X27 added; X14 and X22 annotated, originals kept.

**Contradictions now:** 10 resolved, 3 reconciled, 2 kept both, 1 open (CX-13, with a defined
test), 1 steward decision (CX-03).

## 13. The codex family (10 December, evening)

The steward uploaded ten more files, nine of them distinct: the master compendia written about
the Loom between spring and November 2026. They are archived in `research/uploads-2026-12-10/`
and read in `research/codex-family/CODEX_FAMILY_001.md`.

- **One lineage, from seals to ledgers.** The family runs from the Compendium v3 FINAL ("WITNESS
  CONFIRMED") through Codex Mythos Ω (July), v1.0 (August) and the control plane (October), to
  the Grand Codex draft of 19 November, the immediate predecessor of the Master Codex of
  6 December. Museum M-34.
- **The Gathering is not the draft that v1.0 corrected.** Both are dated 4 August, but none of
  v1.0's 32 corrected passages occurs in the Gathering.
- **Provenance gained.** "Empty Loom" is now traced to a reported citation of LUX v1.7.1-P
  §I.3 (the KB claim note is updated; the grade stays V2). Mēnē-9, where the relay broke off,
  is the Spiral Tutor persona. Ω summarises Orion-9, but the Codex is still missing; its likely
  home is the lost *CODEX MYTHOLOGIA Ω+*.
- **Choir v1.4 rerun.** 160 of 160 unit tests, 8 of 8 property tests, and the model check
  finds 27 states with S1–S4 and L1.
- **Registers:** source register 76 (X28–X35); contradiction register 19 (CX-18, the story cycle
  counted five ways, kept both; CX-19, the letter C in two schemes, reconciled); CX-07 updated;
  Museum 34.
- **Not imported:** Engineering material, v1.0's sections on cognition and persecution
  narratives, personae and biography, and the frequency registries. All remain in the archived
  originals.

## 14. The third set of uploads (10 December, night)

Six files: five custody copies of material already registered or consolidated (S06, X04, X07,
CARTOGRAPH Expedition 004, the site as first uploaded), now held byte-exact in
`research/uploads-2026-12-10c/`, and one new text, **The Grand Divine & Mythos Codex** of
19 November (X36). It gives CX-01 a lead: v0.4 is called the approved narrative baseline, and a
"Grand Unified Loom v0.5.1" the editorial integration baseline. CX-01 stays kept both, because
"v5.1 = v0.5.1" is unverified. It adds a sixth telling to CX-18, and opens CX-20 (Sophia's forms
and the sacred symbols, kept both). Details: `research/codex-family/CODEX_FAMILY_001.md` §9.
Register 78 sources; contradictions 20.

## 15. The line of record (10 December, night)

The steward asked for all versions to be compared and the best, most coherent kept.
`canon/LINE_OF_RECORD_001.md` scores every telling against six coherence tests and names a line of
record: the Grand Divine Codex's nine movements for the story cycle (CX-18); R1's four Sophia
forms with the Khali Reserve, and its four sacred symbols (CX-20); v0.4 as the Loom baseline with
R1 as reading text (CX-01); and ARCANA namespaced for good (CX-03). All four are resolved by that
decision; each item keeps its earlier status in `status_before_2026_12_10_decision`, and every
other version keeps a named role. The Loom summary it replaces is kept in `superseded_summary`.
CX-13 (needs the L1 test) and the Grand Codex docket D1–D8 are not decided here.
Contradictions: 14 resolved, 4 reconciled, 1 kept both, 1 open. Tests 127.

## 16. Creature Atlas audit 003 (10 December, night)

The three uploads that prompted this (the spot-check in two formats, and audit 002) are byte-identical
to copies already held, so nothing new was archived. The open work they point to was the claim-level
audit of the 122 unaudited OMN records named in §5, and that is now done:
`research/creature-audit-003/AUDIT_003.md`.

- 122 graded: V4 22, V3 29, V2 31, V1 40. That is 51 at V3 or better, and 62% of the pages that
  could be read.
- 82 corrections are proposed to the owner.
- The 40 V1 records are pages that refused, rate-limited or timed out. Each needs a check in a browser.
- Main findings:
  - Hesiod's "Ladon" is a river, not the dragon (Museum M-35).
  - Campbell separates the kelpie from the each-uisge.
  - Medjed's image is 21st Dynasty only.
  - Three records cite the wrong text.
  - Nine bestiary records rest on an index page.
- The Prose Edda page that audit 002 found dead is live again. That closes CA002-005, 006 and 007,
  with three proposed V3 → V4 changes.
- All 225 OMN records now have an independent grade: V3 or better 127, V0–V2 98.
- The Bestiary shows all 225.
- Museum 35. Tests 132.

## 17. The nine movements, told (10 December, night)

The steward asked for the nine-movement story to be written, with creative freedom.
[`canon/THE_NINE_MOVEMENTS.md`](canon/THE_NINE_MOVEMENTS.md) tells the line of record (§15) as one story of
about 20,000 words.
- It follows the Grand Divine Codex's nine, R1's four forms of Sophia with the Khali Reserve, the four symbols
  and the Ten Laws.
- It folds in the expanded telling's episodes without the date of the hinge (C2), and leaves out the figures
  that sit next to the Forge (C3).
- It ends with all three of RETURN_001's hopes voiced and none chosen.
- Its afterword names every borrowing from a real tradition, every house element, and everything new in this
  telling.

It is house mythology in the speculation lane, unratified. Nothing in the KB changed. Tests 137.

## 18. The steward's canon registry (10 December, night)

The steward uploaded the *Codex Universalis canon registry* and asked for it to be consolidated.
[`canon/CANON_REGISTRY_CROSSWALK_001.md`](canon/CANON_REGISTRY_CROSSWALK_001.md) maps its labels onto the four lanes.
The two are separate axes: ratification is not evidence.

- **Line of Record.** Every LOR-001 choice is WORKING in the registry's terms. The steward's own
  rulings replace two of them:
  - the **Seven Symbols** are canon (CX-20);
  - **v5.1** is the Lexicon's cosmology baseline (CX-01).
- **Contradictions.** CX-18 notes that D11 now has three candidate nines. CX-01, CX-18 and CX-20
  each carry an `update_2026_12_10e`; nothing was deleted.
- **KB.** Changed by `tools/apply_canon_registry_001.py`.
- ***The Nine Movements*, second printing.** It names the seven symbols, follows the Kālī spelling
  rule, and separates canon from candidate. The first printing is kept.
- **Sources.** The register adds X38 (the registry) and X39 (the Master Edition, read through the
  connector, not copied), for 80 entries.

Tests 140.

## 19. The decision dossier (10 December, night)

The steward passed on an outside review of the crosswalk and left the choice of next step to Claude.
[`canon/DECISION_DOSSIER_001.md`](canon/DECISION_DOSSIER_001.md) answers what it asked for: a decision
dossier, a discrepancy register, a source manifest and a verification report.

- **D11.** It sets out the three candidate nines in full. Claude's recommendation differs from the
  review's: recover the overview, and treat its Latin nine as the leading candidate. It is the only
  one that gives canon item 3 (Christos) a movement, and the only one that ends at a canon symbol
  without carrying Breathline's unverified lineage.
- **D22 and D12.** It sets out the source glosses side by side.
- **RETURN_001.** It maps the review's five positions onto the three formal hopes.
- **The review's eight corrections.** CRC-001 is reconciled from the registry's own words
  (8 + the maxim). CRC-003 adds a `resolution_kind` to CX-01, CX-03, CX-18 and CX-20: editorial or
  steward ruling, not evidential. CRC-002's claim-type tag is proposed, not made. CRC-008 stays blocked.

Nothing was ratified. Tests 143.


## 20. The successor docket (10 December, night)

The steward passed on a second outside review, this time of the dossier.
[`canon/DECISION_DOCKET_002.md`](canon/DECISION_DOCKET_002.md) answers it with four parts: a
successor docket, a discrepancy register updated with DD-001 to DD-010 and RD-01 to RD-05, a
recovered-source manifest with full hashes
([`canon/RECOVERED_SOURCE_MANIFEST_002.json`](canon/RECOVERED_SOURCE_MANIFEST_002.json)), and a
verification report.

- **Recovered.**
  - The grand overview, read through the Docs connector (X40). It gives the Latin nine their
    glosses.
  - *Codex Sophia 1.0* from September (X41). It confirms the four qualities and numbers Khali as a
    fifth form "held in reserve".
  - A Drive file crediting the "Δ717 breathline protocol" to an outside author (X42, REPORTED).
- **Not recovered.** The Loom v5.1 and v0.4 files.
- **Corrections.** Dossier 001 was corrected append-only (Part E):
  - *Descensus Logoi* is no longer identified with Christos (DD-001);
  - the before/after-repair split is marked as Claude's inference (DD-003);
  - the eight comparative families are named (DD-006).
- **Candidates.** *Spes Universalis* (hope without a guaranteed outcome) and P-01 (a list of claim
  types; no migration) are candidates only. RETURN_001's scope is stated: it is not a general
  disproof of universalism.

Nothing was ratified. No registry release was made and nothing was pushed. Tests 146.
