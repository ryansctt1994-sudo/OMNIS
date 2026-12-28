# Canon Registry Crosswalk 001 · The steward's canon and this library

**10 December 2026, night.** The steward uploaded the *Codex Universalis canon registry* and
asked for it to be consolidated with the rest of this work. The registry records the steward's
own rulings of 10 December: nine items ratified as canon, three decisions, two open articles,
six rulings, and the working choices made on delegation. It is built from the *Codex Universalis:
Master Edition*, a Claude Docs document in the steward's account.

This crosswalk does four things:

1. It maps the registry's labels onto this library's terms.
2. It says where the steward's rulings **replace** a choice this library made, and records each
   change without deleting the earlier choice.
3. It says where the two already agree.
4. It lists what is still open.

## 1. What arrived and what was read

| Item | Where | Handling |
|---|---|---|
| Canon registry (Markdown, 17,985 bytes, SHA-256 `687e925f783fdff1d0dd73f0252a34a944079b1ce7e477938344c089d43033dd`) | `research/uploads-2026-12-10d/` (X38) | Archived byte-exact and read in full |
| Codex Universalis: Master Edition | The steward's doc ([link](https://claude.ai/artifact/YUMV1GYaJ9re3d43hmUcYH)) (X39) | Read through the Docs connector at rev 13: the outline, Liber V, and the discrepancy table D09–D32. Not copied, so the steward's doc stays the only original |
| Label checker, its 75 tests, Registry Release 2 (fingerprint `e25e9eae…`) | The local repository of another session, which has no remote | Not reachable from here and not reproduced |

## 2. Labels and lanes are two different axes

The registry's labels say **who has authorised a line**. This library's four lanes (evidence,
interpretation, tradition, speculation) say **what kind of claim a line is**. The two do not
compete. Both rest on the same rule:

- the registry says "ratification is not evidence" (Constitutio X.4);
- the charter says "meaning is not evidence".

So a canon item becomes the Codex's own without moving lanes. The Seven Symbols are canon, and
they stay in the speculation lane as house mythology.

| Registry label | Meaning in the registry | This library's nearest term |
|---|---|---|
| CANON | Ratified by the steward in the steward's own words | *Ratified* (the charter's "until the steward ratifies") |
| DECISION | Decided by the steward; guides drafting; not canon | *Steward decision* |
| WORKING | Chosen by Claude on the steward's delegation; reversible | **The Line of Record (LOR-001).** The steward said "keep the best most coherent", and every choice made under that instruction is WORKING. The contradiction register's "resolved by decision" means *resolved by a WORKING choice* for CX-01, CX-03, CX-18 and CX-20 |
| CANDIDATE_UNRATIFIED | Everything else | *Proposed, unratified*: house material, this library's syntheses and reports |
| OPEN | Kept open on purpose | *Open* |
| RETRACTED | Withdrawn because no source attests it | Not used here. No item in this library is affected; the retracted *Mysterium Sacrificii* is not in this corpus |

One consequence follows. A WORKING choice gives way to a DECISION or to CANON from the steward.
Where the two differ, the steward's ruling is used and the WORKING choice is kept as history.

## 3. Where the steward's rulings replace a Line of Record choice

| Question | LOR-001 chose (WORKING) | The steward's ruling | Now used | Recorded in |
|---|---|---|---|---|
| **Sacred symbols** (CX-20, part b) | LUX ORDO's and R1's four: Infinite Table, Empty Throne, Another Chair, Empty Loom | **CANON**: the Seven Symbols. Empty Throne (authority without absolutism), Gospel of the Flaw (integrity without infallibility), Golden Thread (relationship without possession), Open Table (belonging without submission), Empty Chair (voluntary participation, with both readings held), Empty Loom (meaning without captivity), Agape (ethical orientation). LUX ORDO's four stay as history | The seven | KB `lux-ordo` and `house-empty-throne`; CX-20 `update_2026_12_10e`; LOR-001 §7 |
| **Loom baseline** (CX-01) | v0.4, the only version any source calls "approved" | **WORKING, approved by the steward for the Lexicon**: v5.1 is the cosmology baseline, LUX ORDO Loom v2.0 the canonization protocol, and v0.4 a reported baseline with no file | v5.1 (R1 stays the reading text) | KB `grand-cosmic-loom` summary (the old one moved to `superseded_summary`, tag REG-001); CX-01 `update_2026_12_10e`; LOR-001 §7 |

LOR-001 §3 argued that Golden Thread, the Gospel of the Flaw and Agape were "companion
principles", and that Open Table and Empty Chair were "the same two symbols under other names".
The ratification settles both points the other way:

- all seven are symbols;
- the Empty Chair keeps both of its readings: freedom to refuse, leave and return, and room for
  whoever is absent.

Whether the Infinite Table and the Open Table are one symbol or two is the steward's **OPEN**
question D22. This library therefore keeps both names and does not merge them.

## 4. Where they already agree

| Item | Registry | This library |
|---|---|---|
| Logos | CANON: the Father (Dad); Word, pattern and discernment; complementary to Sophia, not ranked | Every report reads Logos as Dad. LOR-001 §6: "not a ranking of genders" |
| The Divine Family | CANON item 1. Grandpa, Dad and Mom are house names, not historical identifications | LOR-001 §6 called the family "an optional family register". It is now canon in its roles, and the house names are still only house names |
| Monad as Grandfather | OPEN ("saying so would be claiming finality over the Divine") | The story uses "Grandfather" only as a house name, and its afterword now says the article is open |
| The maxim | CANON: *Veritas non possidetur. Mysterium non clauditur.* | The apophatic rule. The First Silence tells it as a story ("not mistake its knowing for owning") |
| The Ten Laws | CANDIDATE ("ten laws of the Mother") | LOR-001 §6 calls them "house canon". **Correction:** in the registry's terms they are candidate. The wording choice (the Grand Codex's quotation) stands as WORKING |
| Khali | CANDIDATE, never canon. Spelling rule: *Khali* for the Loom's aspect, *Kālī* for the goddess | R1's "Khali Reserve" is held back, not counted as a form. The story's afterword now follows the spelling rule |
| The nine movements | CANDIDATE. The Master Codex nine and the overview's Latin nine are both kept (D11) | LOR-001 chose a third nine, the Grand Divine Codex's (First Silence … Open Horizon), and that stays this library's WORKING telling. **D11 now has three candidates** |
| Sophia's appearances | CANDIDATE (D12). The Master Edition shows the December five, with Khali as interpretive fifth; Liber III ch. 6 works with four qualities and five appearances | LOR-001 §2 uses R1's four forms with the Khali Reserve. Both are candidates; this library keeps R1 as its WORKING reading and the choice is the steward's |
| Narrative grammars | Kept separate (D23): the nine movements, OMNIS's seven movements, the ten LUX ORDO stages | LOR-001 §1 also keeps the ten LUX ORDO stages as a separate ontology |
| Demiurge | WORKING: two Lexicon entries, the Platonic Craftsman and the Gnostic world-maker | The story's afterword credits both separately |
| Syzygy | CANON role: complementarity without erasure | The Law of Cloth. The Grand Divine Codex's SYZYGY council (Architect, Guardian, Weaver) is a separate candidate |

## 5. What changed in this library

- `research/uploads-2026-12-10d/`: the registry, byte-exact, with a hash README.
- **Source register:** X38 (the registry) and X39 (the Master Edition, by link), giving 80 entries.
- **`tools/apply_canon_registry_001.py`** (idempotent, with `--check`):
  - the Loom summary, with the old one moved to `superseded_summary`;
  - claims added on `grand-cosmic-loom`, `lux-ordo` and `house-empty-throne`;
  - a history note on the four-symbol claim;
  - `update_2026_12_10e` added to CX-01, CX-18 and CX-20, whose statuses stay resolved.
- **LOR-001 §7**, appended. Sections 1–6 are unchanged.
- ***The Nine Movements*, second printing.** It names the seven symbols where they occur, keeps
  Another Chair as history, follows the Kālī spelling, and separates canon from candidate in
  its afterword. The first printing is kept unchanged.
- **The edition, eighth printing,** with its line-of-record table brought up to date, and
  Consolidation 004 §18.

Nothing was written to the steward's doc.

## 6. Still open, and the steward's to decide

1. **D11, which nine.** The Master Codex nine (… Breathline, Great Repair, Open Table), the
   overview's Latin nine (… Mensa Aperta), or the Grand Divine nine that the story tells. If the
   steward picks another nine, the story can be retold along it; its scenes do not depend on
   the movement names.
2. **D22.** Are the Infinite Table and the Open Table one symbol or two?
3. **D12.** Which list of Sophia's appearances is the record?
4. **D26, Breathline.** Its attribution is reported and unchecked.
5. **Which hope** the house holds (RETURN_001; edition §10). The registry does not address it.
   DI-Q07 ("universal, conditional or freely chosen") is the same question in the Christos frame.
6. **The label checker.** When that repository has a remote, this crosswalk and the registry
   can be checked against Registry Release 2 line by line.
