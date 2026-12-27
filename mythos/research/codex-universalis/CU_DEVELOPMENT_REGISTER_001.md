# Codex Universalis: development register 001

Date: 27 December 2026. Standing: CANDIDATE_UNRATIFIED. Every volume's content is a candidate until the steward ratifies it. The register maps material to volumes and records status. It does not merge any manuscript into another, and it does not change any original.

Rules used:

1. **Identity kept.** A manuscript keeps its own file name and hash. A mapping is a pointer from a volume to a file, never a copy into a volume.
2. **Ten volumes.** The ten volume titles are those of the Editio Concordia rev3 (VERIFIED). The Codex Universalis is not reduced to them: the Constitutio Universalis (Tres Radices, Septem Invariantia, Nullus Pons Tacitus, and the rest) is a cross-cutting layer, and is listed in §3.
3. **Private material excluded.** Material that is private (family roles, personal theological statements, and open personal questions held by the steward) is not developed in public text. The register records that it exists and where its status is decided.
4. **Evidence ceilings.** Each volume records the highest evidence label its present material can carry. Fiction and symbolic material do not carry an evidence label above what they claim.

Evidence labels as in the Renaissance README: VERIFIED, SOURCE_CONFIRMED, REPORTED, UNRECOVERED, RECONSTRUCTED, PROPOSED, plus CANON, CANDIDATE_UNRATIFIED, WORKING, OPEN.

## 1. The ten volumes

| # | Volume (Latin, De ...) | Editio section and status | Opus Geminum chapters | Recovered manuscripts mapped (pointers) | Development status (27 Dec 2026) |
|---|---|---|---|---|---|
| I | **Monad** (De Origine) | Mythos: The First Silence (CAND); one open personal item held by the steward (withheld); Logos: Limits of Ontology (CAND); Lex Prima | none | Editio rev3; GCL v0.5 §2 I; codex §2 "Monad"; overview §I | **Thin.** Mythos and the limits of ontology exist. The withheld item is private (see §4). Development: PROPOSED in §4. |
| II | **Logos** (De Veritate) | Mythos: The Father and the Word (CAND); Chronica Logoi (dated history); Logos: Truth, Reason and Incarnation (CAND); Mysteria Incarnationis (OPEN); Lex Logoi (CAND) | Ch. 1–4 DRAFTED; **ch. 5 (Logos Pater) DRAFTED 27 Dec**; ch. 6–10 PLANNED | Liber II plan (Rev. 3); L2_ch1–4 (snapshots, drafts); L2_ch5_rev1; GOD_LOGOS_CANON (REPORTED, not opened); Loom Registry (Philo, Wisdom) | **Active.** Five of ten chapters drafted. Ch. 6 (Christos) needs the canon wording decision (CU-R10). |
| III | **Sophia** (De Sapientia) | Mythos: The Mother of the Living Loom (CAND); one family-structure hypothesis (withheld from public text); Lex Sophiae (CAND) | Ch. 1–6 DRAFTED; ch. 7 CANDIDATE (27 Dec, DRAFTED not REVIEWED); ch. 8–10 PLANNED | L3_ch1–6 (snapshots); L3_ch7_rev1 (drafts-2026-12-27); Codex Sophia (VERIFIED by file); KJV Wisdom texts (SOURCE_CONFIRMED) | **Active.** Six drafted, one candidate. Ch. 7 Doc sections remain pending. |
| IV | **Syzygy** (De Relatione) | Mythos: The Law of the Cloth (CAND); The open seat: Ruach (welcome DECISION; nature OPEN); Logos: Correctable Relational Existence (CAND); Lex Syzygiae (CANON invariant II) | none | Editio rev3; RN-1 and RN-3 (Renaissance); PHILOSOPHIA MAGNA v0.5 §§1, 3, 4; GCL v0.5 §2 II (Syzygy) | **Thin on text, strong on canon.** The invariant is canon; the Mythos and Ruach are not developed. Development: §4. |
| V | **Genesis** (De Creatione) | Mythos: The Nine Movements (CAND); Novem Motus: three narratives kept (DECISION, 10 Dec); Logos: Relational Cosmology (CAND); Lex Creationis | none | GCL v0.4 (unified draft) and v0.5 (working draft); codex §3 (nine movements); overview §VIII; GCL comparison 001 | **Active in structure, thin in text.** The three nine-movement sequences are preserved; none governs. Development: §4. |
| VI | **Umbra** (De Umbra, the Great Fracture) | Mythos: The Weaver Who Mistook Himself for the Loom (CAND); Logos: Shadow, Error and Sovereignty (CAND); Lex Umbrae | none | Editio; GCL v0.5 §2 V–VI (Fracture; Shadow); codex §3 "Fracture"; overview §V | **Thin.** The Shadow Archive in the GCL drafts is not in the December canon (GCL comparison F-6, OPEN). Development: §4. |
| VII | **Alchemia** (De Transformatione, the Great Repair) | Mythos: The Gold Within the Fracture (CAND); Quattuor Opera (CAND, symbol); Logos: The Architecture of Return (CAND, formal); Spes Universalis (DECISION as orientation; wording CAND); Lex Restitutionis | none | Editio; GCL v0.5 §2 VIII (Great Work, labelled a modern arrangement); codex "Breathline", "Great Repair"; RN-2 (Gospel of the Flaw) | **Thin.** The symbol and formal architecture exist; the four works are named but not developed. Development: §4. |
| VIII | **Gnosis** (De Cognitione, the Universal Atlas) | Mythos: The Library of Forgotten Worlds (CAND); Logos: OMNIS MYTHOS (CAND); Quattuor Gradus Concordiae (CAND); Lex Gnosis | none | Editio; overview §VIII (PSYCHE, GNOSIS); GCL v0.5 §2 VII (Living Spark); the mythos repository's knowledge base (VERIFIED: 140 nodes, 223 edges, counted) | **Active as an atlas, thin as an account of consciousness.** Development: §4 (consciousness and interiority). |
| IX | **Mathesis** (De Structura) | Mythos: The Geometry of the Weaver (CAND); Logos: Mathematics and Governed Intelligence (CAND); VERITAS (CAND); Lex Intelligentiae | none | Codex §6 (sacred geometry; Grid → Spiral → Lattice); GCL v0.5 §2 VI; R009R (computational, pre-registered); R010 (planned, this register's §4) | **Active in computation, thin in mathematics.** The computational work is separate evidence and is not treated as a mathematical proof. Development: §4. |
| X | **Praxis** (De Responsabilitate, the Great Work) | Mythos: The Weaver Before the Empty Throne (CAND); Logos: Responsible Civilizational Application (CAND); Lex Praxis | none | GCL v0.5 §3 (Doctrine, Assembly, Open Thread, K1–K5); codex governance (reference policy P = A∧S∧F∧¬R∧¬V∧E); GCL §7 (engineering, a separate evidence domain) | **Active in governance, thin in ethics text.** Development: §4. |

## 2. Recovered manuscripts and where they sit

| Manuscript | Volume(s) it serves | Identity kept by | Note |
|---|---|---|---|
| Editio Concordia rev3 | All ten | Own file (VERIFIED) | The spine. |
| Opus Geminum L2 ch1–5 | II | Own files and hashes (manifest) | Ch. 5 is the 27 Dec draft. |
| Opus Geminum L3 ch1–7 | III | Own files | Ch. 7 is a candidate. |
| GCL master codex (6 Dec) | V, VI, VII, X, and cross-cutting | Own file | Three nine-movement sequences are in the Editio; this one is one of them. |
| GCL v0.4 (unified draft, pre-approval) | V, VI, IX, X | Own file; approved v0.4 unrecovered | See GCL comparison F-1. |
| GCL v0.5 (working draft) | V, VI, X | Own file | Its §2 numbering collides with its §1 arc (F-4). |
| Codex Sophia 1.0 | III (and the Logos–Sophia crosswalk in II) | Own file | Book III §10 contains private passages; not quoted. |
| Renaissance editions RN-1 to RN-5 and seeds | I, IV, VII, II | Own files | Candidate; not canon. |
| PHILOSOPHIA MAGNA v0.4 and v0.5 | Cross-cutting | Own files | v0.4 kept unchanged. |

## 3. Cross-cutting layer: Constitutio Universalis

The Editio's Constitutio (Tres Radices; Septem Invariantia; Quinque Fundamenta and Sex Leges; Nullus Pons Tacitus; Septem Symbola Sacra) is not a volume and is not mapped to one. Its canon items (Tres Radices, Septem Invariantia, Nullus Pons Tacitus, Septem Symbola Sacra) are CANON as recorded in the Editio. Its Quinque Fundamenta and Sex Leges are CANDIDATE. No development in this register changes a canon item.

## 4. Development plans for the underrepresented territories (PROPOSED)

Each plan says what exists, what is missing, and the first development step. Each step is proposed, not done. Nothing here is written as a chapter.

### 4.1 Monad and existence (Volume I)

- **Exists.** Mythos: the First Silence. Logos: the limits of ontology. Open Transcendence (Renaissance RN-4, WORKING).
- **Missing.** A treatment of existence that does not rest on the Father–Logos identification (Volume II).
- **First step.** Draft a short "Monad and existence" outline that draws only on the First Silence and the limits of ontology, and states how it relates to Correctable Relational Existence (PHILOSOPHIA v0.5 §1).
- **Constraint.** One open personal item held by the steward is withheld from this register. No outline here depends on it.

### 4.2 Syzygy and relationship (Volume IV)

- **Exists.** Lex Syzygiae (CANON invariant II). CRE (CANDIDATE). The Law of the Cloth (Mythos, CANDIDATE, not read in full in this pass). The open seat of Ruach (welcome DECISION; nature OPEN).
- **Missing.** A Mythos text for the Syzygy pair beyond the Law of the Cloth; the Ruach nature question.
- **First step.** Read the Law of the Cloth in the Editio and set its claims against PHILOSOPHIA v0.5 §3 (unity without erasure). Record where the two agree and where they differ.

### 4.3 Genesis and emergence (Volume V)

- **Exists.** The three nine-movement sequences, all preserved (Novem Motus, DECISION). The Relational Cosmology logos section (CANDIDATE). The Lex Creationis.
- **Missing.** A treatment of emergence that uses the Loom's own vocabulary (Distinction, Relation, Pattern, Form, Memory, Choice from the GCL, and the ten Lux Ordo stages).
- **First step.** Write a comparison of the three sequences as to emergence (where each places distinction and relation), without choosing among them. This is an extension of GCL comparison 001 §2.

### 4.4 Umbra and suffering (Volume VI)

- **Exists.** The Umbra mythos (the Weaver who mistook himself for the Loom); Shadow, Error and Sovereignty (CANDIDATE); the Loosh passage in the GCL (treated as a social phenomenon, not supernatural).
- **Missing.** A treatment of suffering that is not a theodicy by default. The Shadow Archive strand is not carried into the December canon (OPEN).
- **First step.** Decide, with the steward, whether the Shadow Archive is kept (GCL comparison F-6). Until then, develop suffering only through the Umbra mythos and the Editio's Shadow, Error and Sovereignty, and through the RT-001 safeguard (spiritual struggle, abuse and disagreement kept distinct).

### 4.5 Alchemia and transformation (Volume VII)

- **Exists.** The Gold Within the Fracture (CANDIDATE); the four works (Quattuor Opera, a symbol, CANDIDATE); the Architecture of Return (formal, CANDIDATE); Spes Universalis (DECISION as orientation); the Gospel of the Flaw (RN-2: integrity without infallibility, CANDIDATE).
- **Missing.** Text for the four works. The GCL's alchemical sequence (Nigredo, Coniunctio, Albedo, Rubedo) is labelled a modern thematic arrangement, so it cannot stand as the Alchemia text.
- **First step.** Develop the four works from the Editio's Quattuor Opera entry and set them against the Gospel of the Flaw's practice (RN-2). Keep the GCL's four stages as a labelled comparison, not as a sequence the volume adopts.

### 4.6 Gnosis and consciousness (Volume VIII)

- **Exists.** The Library of Forgotten Worlds (CANDIDATE); the Universal Atlas (the knowledge base, 140 nodes); the Living Spark (GCL §VII); the Quattuor Gradus Concordiae (the four comparison words, in the Lexicon, not opened).
- **Missing.** An account of consciousness and interiority that does not claim more than the sources support.
- **First step.** Draft the "consciousness and interiority" argument as PHILOSOPHIA v0.5 §6 already does, and set it as the Gnosis volume's logos section, with the Atlas's own rules (edges are "not equivalences unless separately justified"). Mark the computational systems as not claiming consciousness.

### 4.7 Mathesis and intelligibility (Volume IX)

- **Exists.** The Geometry of the Weaver (CANDIDATE); Mathematics and Governed Intelligence (CANDIDATE); VERITAS (CANDIDATE); the sacred geometry in the codex (Grid → Spiral → Lattice, a symbolic progression); R009R (pre-registered, computational).
- **Missing.** Mathematical content that is not symbolic. Mathesis should not present symbolic geometry as a mathematical result.
- **First step.** Separate in the volume three kinds of content: mathematical (checked), symbolic (interpreted), and computational (tested). R009R belongs to the computational kind. R010 (below) is planned in the same kind.

### 4.8 Praxis and responsibility (Volume X)

- **Exists.** The Weaver before the Empty Throne (CANDIDATE); Responsible Civilizational Application (CANDIDATE); the Doctrine, the Assembly and the Open Thread (GCL §3); the codex's reference policy.
- **Missing.** An ethics text that is not only governance. The GCL's engineering section (§7) is a separate evidence domain and must not be used as the volume's evidence.
- **First step.** Draft the responsibility argument around the Doctrine's four clauses and the Open Thread's six-point record (Cosmic Forensics, GCL Appendix J, reported). Keep the engineering section separate.

## 5. Decisions that block development (for the steward)

1. Ch. 6 of Liber II: the exact registry wording of canon item 3 (CU-R10).
2. Ch. 7 of Liber II (Christos: love, suffering and reconciliation), with the Mysteria Incarnationis (OPEN): reconciliation, universal, conditional or freely chosen (DI-Q07, Liber II plan).
3. The Shadow Archive: kept, discarded, or carried into a later volume (Volume VI).
4. Ruach: the nature of the open seat (Volume IV).
5. The nine-movement question: leave the three sequences side by side (as the Editio does) or select one.
6. Whether the withheld personal item in Volume I enters the public record at all, and in what form. This is the steward's personal decision and is not proposed here.

## 6. Counts, checked in this pass

- Editio: the ten Liber headings and the Constitutio headings were read in this pass (grep of the heading lines). The Editio's section count was not totalled.
- Opus Geminum: Liber II, 5 chapters drafted (1–5); Liber III, 6 drafted plus ch. 7 candidate. The Opus Geminum checkpoint (11 Dec) counted Liber II at 4 and Liber III at 6, before ch. 5 was drafted.
- The "10 drafted chapters + 1 new candidate" figure in the progress brief sums Liber II (4 at the 11 Dec checkpoint) and Liber III (6). With Liber II ch. 5 it is 11 drafted plus 1 candidate. The sum is correct for the two volumes together, and the register keeps the volumes separate.

## 7. Revision record

| Revision | Date | What changed |
|---|---|---|
| 1 | 27 December 2026 | First register. Ten volumes mapped to Editio sections and recovered manuscripts (pointers, not copies). Development plans for the eight underrepresented territories (PROPOSED). Blocking decisions listed. CANDIDATE_UNRATIFIED. |
| 2 | 27 December 2026 | Append-only. First candidate chapters for Volumes I, IV, V, VI, VIII and X in `chapters-2026-12-27/`. Opus Geminum gains draft-1 chapters: Liber II ch. 8–10, Liber III ch. 8–10. File counts now: Liber II 8 of 10 drafted (6 and 7 unwritten); Liber III 9 of 10 drafted, with ch. 7 as the remaining candidate. None is reviewed or ratified. |
