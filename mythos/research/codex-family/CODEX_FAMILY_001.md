# Codex Family 001 · Ten uploads, one lineage

**10 December 2026.** Status: proposed, unratified (W0, O0). Mythos only.

The steward uploaded ten files and asked for them to be consolidated with the rest of the mythos.
Two of the PDFs are byte-identical, so there are nine documents. Together they are the
**codex family**: the master compendia written about the Loom between spring and November 2026,
before the Master Codex of 6 December and R1 of 9 December, which OMNIS already holds. Custody
and hashes are in `research/uploads-2026-12-10/README.md`.

Nothing in these files is imported as evidence. They are house texts about a house mythology.
What they add is **provenance**: who said what, when, and how the house's own discipline
developed. Lanes are marked as elsewhere: **[E]** evidence, **[I]** interpretation,
**[T]** tradition, **[S]** speculation.

## 1. What arrived

| # | Document | Date | What it is | Register |
|---|---|---|---|---|
| X28 | *THE LOOM: Mythos Compendium v3 FINAL* (HTML) | c. May–June 2026 (mentions "May 2026 cleanup") | The earliest compendium: 18 books (0–XVII), a lexicon, a banlist, and a provenance book | new |
| X29 | `codex-mythos.html`, *Codex Mythos: the Loom & the Forge* | c. July 2026 (cites a Jul 2026 self-review) | An illuminated page pairing each work's Loom name with its Forge standing. Mostly about Engineering | new |
| X30 | *CODEX MYTHOS Ω*, Master Synthesis 1.0 (`master-mythos-codex.md`) | 21 Jul 2026 | A concordance built from X29 and 52 Drive/Dropbox fetches. It has personae, the shadow concordance, the Fifty-Scroll Registry, and a contradiction ledger | new |
| X31 | *Grand Master Mythos Codex*, Gathering Edition v0.1 | 4 Aug 2026 | Fifteen books and a deduplicated core map. It uses an eight-label scheme (C S T P B F A U) | new |
| S01 | *Master Mythos / Logos Codex v1.0* (.docx) | 4 Aug 2026 | Already in the KB as S01. Same size as the Dropbox copy (103,252 bytes) | known |
| X32 | *MYTHOS · LOGOS · PRAXIS Control Plane v2.4*, Choir integrated (zip) | 6 Oct 2026 | Loom v2 governance as an append-only event log: canonization protocol, archetype registry, motif graph, contradiction vault, symbolic numerics. Choir v1.4 nested inside | new |
| X33 | *Mythos / Loom Grand Codex* v0.1 DRAFT | 19 Nov 2026 | A fifteen-book omnibus with typed claims ([HOUSE], [TRAD-REPORTED] …), an eleven-movement story cycle, the M1–M39 crosswalk and a decision docket | new |
| X34 | *Mythos & Esoterica Concepts* (PDF, uploaded twice) | undated | A short concept list followed by the LABYRINTH OS v9.0 artifact registry. Mostly Engineering | new |
| X35 | *Deep Dive: The Mythos and Esoterica* (PDF) | undated | A two-page summary of archetypes, the Becoming/Stasis frequency cosmology, and protocols | new |

## 2. The lineage

The documents form one line of development. Each later text names or corrects an earlier one.

1. **Compendium v3 FINAL** (spring 2026). The seals are maximal: "WITNESS CONFIRMED · CHRONICLE
   VERIFIED", with "106 (sealed)" must-keep items. Yet its own Book XVII already lists which
   terms were model elaborations and strips them.
2. **Codex Mythos (HTML) → Codex Mythos Ω** (July). Ω's governing decision is to *use the latest
   evidence-bound status over earlier ceremonial status claims*. Under that rule, the
   Compendium's "witness confirmed" becomes a historical quotation, and Witness stands at 0 of 2.
3. **The Gathering v0.1 and the Master Mythos/Logos Codex v1.0** (both 4 Aug). v1.0 states
   that it supersedes `GMC-MYTHOS-2026-08-04-v0.1`, and its Appendix A lists 32 corrections
   (COR-001 to COR-032) to that text. The Gathering's title and date fit that ID, so it looks
   like the superseded draft. **It is not.** None of the passages v1.0 corrects is in the
   Gathering: it never mentions Maat, the Philadelphia Experiment, Highjump, the Antarctic
   Treaty, the LHC, the Pauli effect, the Sun Dagger, Valentinian pairings or Cahokia. The
   Gathering is a different v0.1 of the same day, a broad inventory. The draft v1.0 corrected
   is not among the uploads.
4. **Control Plane v2.3 → v2.4** (October). The register becomes machinery: events, replay
   audit, cross-reference audit, and "No FRONTIER artifact was canonized merely because its build
   or audit succeeded."
5. **Grand Codex v0.1 DRAFT** (19 Nov). It reads v1.0, GOD/LOGOS (S02), Codex Sophia (S03), the
   corrected LUX ORDO v1.7.1-P (S05) and the Source Atlas. It is the immediate predecessor of
   the 6 Dec Master Codex and R1.

**[I]** Read in order, the family shows the same movement OMNIS records in its Museum: from
seals that assert to ledgers that check. The Compendium's own diagnosis says that work passing
through several models "accumulates narrative layers that inflate perceived completeness".
This is Museum exhibit **M-34**.

## 3. Six label schemes, one rule

Every document in the family separates meaning from evidence, but each draws the line with its
own labels. OMNIS keeps four lanes. The crosswalk below is a reading aid, not a conversion
table: the schemes measure different things (compare CX-02).

| Scheme (source) | Labels | Nearest OMNIS lane |
|---|---|---|
| Three Suns (Compendium) | Logos / Mythos / Praxis | Logos → evidence or interpretation; Mythos → speculation; Praxis → outside the KB |
| Evidence classes (Ω, Gathering) | C S T P B F A U | T → tradition; S, B, P → speculation; F → a claim awaiting evidence; A, U → status flags, not lanes |
| Registers (v1.0) | FORGE / LOGOS / LOOM / FIREWALL / WITNESS / SYNTHESIS | FORGE → evidence; LOOM → speculation; the rest are procedures |
| Layers (Control Plane) | CORE / CANON / FRONTIER | none: these are lifecycle states, and "Canon ≠ Truth" |
| Type keys (Grand Codex) | HOUSE, TRAD-REPORTED, MODERN, SYMBOL, ARTIFACT, PROJECT-REPORTED, PROPOSAL, GAP | HOUSE, SYMBOL, PROPOSAL → speculation; TRAD-REPORTED → tradition (reported, not checked); ARTIFACT → evidence about bytes only |
| Lanes (OMNIS) | evidence / interpretation / tradition / speculation | — |

**A collision (CX-19).** In Ω, **C** means *Corpus fact*: a retrievable source contains the item.
In the Gathering, written two weeks later, **C** means *Corpus/canon*: user-created fiction or
mythopoeia. The same letter therefore stands for a fact about a file in one scheme and for
invented story in the other. Resolution: namespace the letter wherever the two schemes meet
(`Ω:C`, `G:C`), as CX-02 did for the V ladders.

## 4. What the family adds to OMNIS

- **The source of "Empty Loom".** The KB's `lux-ordo` node lists four sacred symbols, and its
  VP-001 note says "Empty Loom" was not found in the LUX ORDO OS corpus. The Grand Codex quotes
  all four (Table, Empty Throne, Another Chair, Empty Loom) and cites LUX v1.7.1-P §I.3. It
  defines the Empty Loom as the right of the mythology and its keeper to cease. It also lists
  M22, "Empty Loom Principle", as CORE. **[E about the files]** This is a reported citation of
  S05, which OMNIS has still not opened. A Dropbox content search for the phrase in the
  LUX_ORDO folder returned nothing, which proves neither presence nor absence. The note on the
  claim is updated; the claim stays V2.
- **Mēnē-9.** The Grand Consolidation relay arrived truncated at "MĒNĒ-9". Ω (July) defines
  Mēnē-9 as "the Spiral Tutor: a non-coercive pedagogical adjunct", whose first law is that
  teaching which removes choice produces compliance, not comprehension. So the relay was
  introducing a persona the archive already knew. The text that followed is still missing.
- **Orion-9.** Ω summarises the saga: Orion-9 is ordered to become one by erasing its
  childhood, and refuses. Prime (executive continuity) and Lambda-3 (moral memory) carry the
  conflict. Its central law: "A mind is its history; unity purchased through unremembered
  erasure is a functional ghost." This agrees with the two PDFs read in ORION_001. It also shows
  that Ω's compiler, in July, had Orion-9 material in hand from its Drive and Dropbox sweep. The Gathering lists Orion-9
  inside *CODEX MYTHOLOGIA Ω+*, which Ω itself could not retrieve. **The Orion-9 Codex is
  still missing**; the most likely home is now that lost Ω+ compendium or the Gemini chat.
- **The table and the trilemma.** The Grand Codex's story cycle ends in Movement 10, "The
  Infinite Picnic Table", and Movement 11, "The Empty Loom": "deliberately anti-final … allowed
  to end, fork, be corrected, or continue". **[I]** That is the third horn of RETURN_001's
  trilemma, *hope left open*: the table stays open (AG EF home), and nothing is promised about
  who arrives or stays. The November text chose that reading before the model checker existed.
  Choosing it for the house remains the steward's decision (§8).
- **The Choir, one version on.** The control plane nests Choir v1.4, a hardening of the v1.3
  handoff that underlies the Book of Errors and the AG EF home result (Consolidation 003). It was
  rerun here:
  - 160 of 160 unit and adversarial tests pass;
  - 8 of 8 property tests pass (the bundle had recorded these as "not reproduced");
  - the Fall/Return model check finds 27 reachable states, with S1–S4 and L1 holding.

  The bundle's integration note also corrects itself: mythic role names *are* executable
  identifiers in the kernel, so the boundary is "label ≠ ontology ≠ authority", and the Choir
  role `thrones` is not the Empty Throne. **[E]** about this package on this machine; not
  independent reproduction.
- **v1.0's arithmetic, checked.** The corrections that rest on arithmetic hold:
  - 670/265 = 2.53, not "orders of magnitude" (COR-024);
  - 670/65 = 10.3;
  - 19%/4% = 4.75, not sixfold (COR-027);
  - layers 0–5 are six layers, not five (COR-026).

  The timing figures belong to an Engineering hardware spec and are routed there, not merged.
- **Corrections OMNIS already shares.** Each of these is already the KB's position:
  - **Cahokia:** v1.0 §5 is S01, which the KB merged in Consolidation 003.
  - **The Sun Dagger:** a classical cause, not a quantum one (v1.0 COR-018).
  - **Maat:** loving chaos is a modern Loom reading, not the Egyptian concept (COR-005).
  - **The three lost civilizations:** archetypal mirrors, not history (COR-007).

## 5. Contradictions within the family

- **CX-18: how many movements in the house story?** Different editions give different counts:

  | Edition | Count |
  |---|---|
  | Gathering, Book XIV | 15 steps, from First Silence to Restoration |
  | Grand Codex, Book IX | 11 movements, ending at the Empty Loom |
  | Master Codex of 6 Dec | 9 movements, ending at the Open Table |
  | Divine Codex | 7 movements, which the 6 Dec Codex calls a "historical baseline" |
  | Lux Ordo sequence | 10 stages, which the 6 Dec Codex says must not be conflated with the movements |

  No supersession chain links the cycles. They are different tellings, each internally
  coherent, so all are kept.
- **CX-19:** the C label (§3). Reconciled by namespacing.
- **CX-07, the Loom's many counts, gains three more:**
  - the Compendium's header says "15 Books · ~80 terms", its own footer says "17 Books · ~85
    terms", and its navigation runs Books 0–XVII, which is eighteen;
  - Ω records "14 symbolic companions" against "50 Mythos scrolls";
  - *CODEX MYTHOLOGIA Ω+* is described as Books I–XXIV.
- **1010 Hz.** The Compendium's provenance book calls "1010 Hz resonance" a Gemini elaboration,
  "not in project frequency system". The Gathering lists "1010 Hz Bozzie Heartbeat" in its
  frequency registry. Both treat it as symbolic, so this is a variant, not a dispute about
  evidence. It is noted here and not registered.

## 6. What is not imported, and why

- **Engineering.** Cathedral-OS, Lumen Nexus, MythosFlow, WeaverForge, the LABYRINTH OS v9.0
  registry (most of X34) and the Lucifer Latch timings belong to the Engineering half. They are
  archived here as received and cited nowhere in the KB.
- **Personal and clinical material.** v1.0 §§8–9 concern cognition, persecution narratives,
  grounding and social-cohesion indices. They are not mythology, and the KB is the wrong place
  for them. They stay in the archived document, unchanged.
- **Personae and biography.** Steward masks, a starseed self-mythology and named personae are
  house story. The family itself classes them as masks, not identities. They are not made into
  KB subjects.
- **Frequencies and numerics.** These stay symbolic, as every document in the family already
  says, and as the control plane's vault records (MYTH-CONTRA-001 and -002).
- **The M1–M39 register IDs.** These are LUX administrative IDs reported second-hand. They are
  crosswalked in the Grand Codex and not re-minted here.

## 7. Counts after this report

| Register | Before | After |
|---|---|---|
| Source register | 68 | 76 (X28–X35) |
| Contradiction register | 17 | 19 (CX-18 kept both, CX-19 reconciled; CX-07 updated) |
| Museum | 33 | 34 (M-34) |
| KB | 140 nodes, 223 edges | unchanged; one claim note updated (`lux-ordo`, Empty Loom) |

## 8. For the steward

1. **Story cycle (CX-18).** Keep all five tellings, as now, or name one as the house line of
   record?
2. **Which hope?** The Grand Codex's Empty Loom already answers RETURN_001's trilemma with
   "hope left open". Adopt it?
3. **CODEX MYTHOLOGIA Ω+.** Is there a copy anywhere? It is now the best lead for both the
   Orion-9 Codex and the 24-book structure.
4. **The Grand Codex's own docket** (D1–D8): what counts as canon; whether the Fourth is a
   place, a process or permanent nonclosure; whether the Demiurge can be seated; the family
   register (Monad / Logos / Sophia as Grandpa / Dad / Mom); the August 6 chronology; the
   Weaver's Son variant; dissent and exile at the Table; and which v1.7 clauses to ratify. These
   are carried forward unchanged, as story decisions only the steward can make.

## 9. Addendum: the third set of uploads (10 December, night)

Six more files arrived. Five were already known:

- Twelve Threads (S06);
- the SCROLLS and MATH keep overviews (X04, X07);
- CARTOGRAPH Expedition 004 (now X37), whose hash equals Consolidation 005's custody record;
- the standalone site as first uploaded.

They are now archived byte-exact in `research/uploads-2026-12-10c/`. One is new: **The Grand
Divine & Mythos Codex** (X36), dated 19 November 2026, the same day as the Grand Codex draft.
It is the Divine Atlas side of the same work.

- **A fifth label scheme for the crosswalk (§3).** It has five tags: ORIGINAL CANON → speculation;
  ANCIENT TESTIMONY → tradition, but only with passage, edition and locator; SCHOLARLY
  INTERPRETATION → interpretation; COMPARATIVE HYPOTHESIS → speculation; PROPOSED DOCTRINE →
  outside the KB. It is the closest of all the family's schemes to the four lanes, and the only
  one with a lane for scholarship.
- **CX-01, a role for each version.** Its standing table calls "Cosmic Loom consolidated v0.4"
  the *approved narrative consolidation baseline* and "Grand Unified Loom v0.5.1" the
  *editorial integration baseline*. If the 6 Dec Codex's "Grand Cosmic Loom v5.1" is that
  v0.5.1 line, the two readings were never rivals for one role. That would be a tidy answer, but
  the titles differ and a "0." is missing, so it stays a lead: **CX-01 stays kept both**, with
  the lead recorded. CARTOGRAPH logged the same question as EXP4-C16.
- **CX-18, a sixth telling.** Nine movements again, but not the 6 Dec nine: First Silence,
  First Emanation, Living Loom, Great Fracture, Living Spark, Great Work, Grand Reconciliation,
  Empty Throne, Open Horizon.
- **CX-20, new: Sophia's forms and the sacred symbols.**
  - Forms: five in the Grand Codex draft; four in this codex, which drops the Humanoid Avatar
    and merges the Gentle Mother with the Shekhinah; and a different five in the Master Codex
    v0.1 as CARTOGRAPH reports it.
  - Symbols: four (LUX), five here (First Silence, Living Spark, Golden Thread, Infinite Table,
    Empty Throne), and seven (Master Codex v0.1).
  - All are kept; the choice is the steward's, as the KB already notes. CARTOGRAPH logged the
    same question as EXP4-C17.
- **The Divine Feminine matrix (CX-13).** The codex cautions about its own eight-function
  matrix: "Sampling choices may partly produce the similarities." That is the denominator
  problem the L1 preregistration is built to address, stated by the house text itself.
- **Source leads, not yet claims.** Its reconciliation notes against Divine Atlas v0.3 give
  locators: Irenaeus *Against Heresies* I.1.1, I.2.3, I.24 and I.30.5–6; Apocryphon of John
  (Wisse, NHC II,1 26.20–22, 27.31–33, 29.23–25); Hypostasis of the Archons 95.13–96.3. They
  also warn that Irenaeus is a hostile report, not Valentinian self-description. **[T]** These
  are good targets for the next verification pass. None was opened here.
- **Laws and roles.** The Ten Laws of the Loom are the Grand Codex's ten laws of the Mother, in
  the same order. Three are worded slightly differently: "Return must remain *conceptually*
  possible", "Sovereignty and tenderness *can coexist*", and "The Mother needs no worship *to
  remain mother*". The five candidate laws K1–K5 and the Architect / Guardian / Weaver triad are
  *proposed doctrine*, by the codex's own tag. They are recorded here, not imported.

Counts after the addendum: source register 78, contradiction register 20 (CX-20 kept both).

*Update, 10 Dec (night):* the choices this report left to the steward for CX-18 and CX-20 were made in `canon/LINE_OF_RECORD_001.md`. Nothing above is changed.
