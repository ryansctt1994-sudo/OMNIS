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
- **Book of Errors**: every located edition is the same draft. The repository copy is
  byte-identical to the Dropbox Oct 4 draft (SHA-256 `af77b439…`). The Dropbox and Drive
  PDFs are the same size and carry the same text.

## 2. Corrections

- CONS-003 listed "the later Book of Errors PDF (Parables IV and V)" as something to read.
  The located PDF has no Parables IV or V written out; they appear only as rows in a
  table. No located copy writes them. The "later edition" in CONS-003 did not exist.
  This is recorded here, not silently changed.
- The audit's grades for the matched Cryptid entries are weak. Mothman, Jersey Devil and
  Loch Ness are V2 "partly supported", but their sources are a blog, a press release and a
  passing mention. Kappa and Thunderbird are V1. Windigo and Mokele-mbembe are V0. A matched
  name does not make a record well supported.

## 3. Contradictions

| ID | Before | Now | Basis |
|---|---|---|---|
| CX-15 | open | **resolved** | The Book of Errors copies are identical through Parable III; IV and V are unwritten in every copy located. The steward still confirms the reference label. |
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
- **Divine Feminine CR1 Pass 2 and the L1 preregistration**: not started. The primary-source
  anchors, balanced comparison population and coding-reliability work are still needed.
- **Architecture of return (mandate item 3)**: not written. The APO, apokatastasis and
  Right of Departure links are not yet extended beyond CONS-003.
- **Observatory integration (mandate item 6)**: the recovered material has not been added
  to the Atlas, Codex or Museum. The Codex crosswalk is available in the JSON only.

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
5. Confirm the reference label for the Book of Errors (CX-15). The text question is settled:
   there is one written draft, through Parable III.
6. Decide whether the ARCANA namespaces should replace the bare name in the KB's node tags.
