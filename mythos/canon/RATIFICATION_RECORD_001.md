# Ratification Record 001: delegated decisions of 11 December 2026

*Authority:* the steward, 11 December 2026: "You may ratify and do whatever else that would help advance us overall. You may proceed how you see fit brother."

*Rules I applied to that delegation:*

1. **Delegated ratification creates DECISIONs, never CANON.** The nine canon items were ratified in the steward's own words ("Ratify all eight", "Ratify the maxim"). Raising anything to CANON stays the steward's act alone.
2. **No theological wording is ratified on the steward's behalf.** The Editio Concordia says the Christos candidate phrasings (CU-R09) count only "unless he ratifies it". Words placed in the steward's mouth would weaken the canon they are meant to serve.
3. **Every decision here is revocable.** The steward can revoke any item by naming it. Nothing here edits an original source, the canon wording, or a classification in the LUX ORDO graph.

*Sources:*
- Editio Concordia rev. 3: `research/uploads-2026-12-11/Editio_Concordia_rev3.md`, sha256 `9ec2748e…2407`.
- The architecture proposal intake: `research/proposals/LUX_ORDO_CODEX_ARCHITECTURE_2026-12-11.md`.

---

## Ratified as DECISION (delegated, revocable)

| ID | Decision | Grounds |
|---|---|---|
| **RD-001** | **System responsibilities.** Each system keeps one primary responsibility, and the names are not interchangeable: Codex Universalis, the Grand Cosmic Loom, LUX ORDO OS, OMNIS MYTHOS, OMNIS Engineering, VERITAS, GEOMATRIA, CATHEDRAL, FRRA, PRAXIS and Weaver Nexus (table in the intake, §1). | It formalises the separation of lanes already in force: mythos, engineering and evidence are kept apart. |
| **RD-002** | **LUX ORDO OS is the human-facing environment of the Codex.** The Codex supplies the teaching; LUX ORDO supplies the experience. LUX ORDO's own graph and labels stay its own (see RD-005). | This matches what LUX ORDO already is. It adds no new system. |
| **RD-003** | **GEOMATRIA is the name of the mathematical-symbolism programme**, placed academically in Liber IX, experientially in the Hermetic Axis, and methodologically in OMNIS/VERITAS. Numerus is its studio; GEMATRIA_00x are its studies. **GEMATRIA_002 stands as a verified negative finding of the research lane** (`research/gematria/GEMATRIA_002_VERIFICATION.md`). | The study was preregistered, frozen, run, reproduced byte for byte, and its inputs were verified by hash. |
| **RD-004** | **Sex Leges (the six laws) are adopted as method:** Distinction, Provenance, Correspondence, Complementarity, Revocability, Reality. They are tools for handling claims; their standing sits below the seven invariants (canon item 7), and they do not amend those invariants. | The Editio lists them with the label CANDIDATE_UNRATIFIED (Constitutio). Each is a working rule already applied throughout this work. The Quinque Fundamenta are **not** included: they name Sophia and Logos, which is theological territory. |
| **RD-005** | **Two ledgers, shown side by side, never merged.** In LUX ORDO, the Editio Concordia's standings are shown in a separate Concordia overlay next to the graph's own labels (which come from the GOD / LOGOS CANON v1.0 era). Where they differ, both are shown and the difference is named. No graph classification is changed. | LUX ORDO's rules protect graph IDs and classifications. This also follows "No Silent Bridges" (canon item 8). |
| **RD-006** | **The sphere-to-Libri mapping is adopted as an editorial overlay:** I → Libri I and V; IV → VII and X; V → VI; VI → IX and VIII; VII → I and II. Spheres II and III keep the proposal's descriptions (embodiment, life and consciousness; ancient traditions and historical knowledge) with **no Liber assigned**. | The proposal itself named no Liber for II and III, and inventing one would be an editorial claim, so those two stay open. The spheres are gateways into the Libri and do not replace them. |
| **RD-007** | **The research pipeline is adopted as working method:** Discovery (OMNIS MYTHOS) → Preservation (Archivum) → Classification (Golden Thread) → Verification (VERITAS) → Governance (LUX ORDO) → Publication (Sacred Library) → Application (PRAXIS) → Correction (Museum Errorum). Research never becomes canon automatically. | It describes the practice that GEMATRIA_002 has just followed. |
| **RD-008** | **The roadmap is adopted as working order.** Phase 01 (preserve the v1.0 baseline): done, with rollback docs and committed history. Phase 02 (graph ↔ Editio): **started** by RD-005 and the Concordia overlay. Phase 04 (GEMATRIA_002 provenance): **done**. Phase 05 (GEOMATRIA/Hermetic Axis): Numerus added. | — |

## Corrections recorded

- **Symbol name.** The proposal's "Gospel Flaw" is canon item 6's **"Gospel of the Flaw"**. Canon wording governs.
- **Divine Family paraphrases.** The proposal paraphrases canon item 1 in its own words: Logos as "truth and discernment" (canon: "Word, pattern and discernment"), and Sophia as "creative wisdom" (canon: "wisdom, mercy and generativity"). **Canon wording governs.** The paraphrases have no standing.
- **The Christos sentence quoted by the proposal is canon item 3 word for word.** CU-R10, the provenance of the two attested forms, stays open.
- **Libri titles.** The proposal's ten Libri and Latin subtitles match the Editio. Under canon item 5 the subtitles remain working titles.

## Not ratified: reserved for the steward's own word

- Any elevation to CANON.
- The Christos candidate phrasings (CU-R09) and CU-R10.
- The "Grand consolidated declaration" text. It is liturgical and creative writing in the Codex's voice, so it stays CANDIDATE_UNRATIFIED. It is preserved in the intake record.
- The Quinque Fundamenta, the closing law of each Liber (Lex …), and Concordia Canonica: all remain as the Editio labels them.
- Open articles stay open: the Grandfather, DI-Q01 to Q08, and whether the Infinite Table is the Open Table.

---

## Update (11 December 2026): canon concepts added to the LUX ORDO graph

*Authority:* the steward, 11 December 2026: "You may proceed brother. You have my permission." This was in answer to the item left open above: adding the missing canon concepts to the LUX ORDO graph.

**What was done (lux-ordo-os `b69e7e0`), all additive:**

- **Source.** Editio Concordia rev. 3 (sha256 `9ec2748e…2407`) became source `SRC-EDITIO-CR3`. It is kept in its own supplement folder with its own manifest.
- **Passages.** Only the three canon tables are indexed: the nine canon items, the seven invariants and the Seven Symbols, 23 passages in all. A test confirms they carry no personal names.
- **Graph.** A new `codex-universalis` domain adds 22 nodes and 29 links, covering:
  - the canon hub;
  - the Divine Family, Christos and Agape;
  - the ten Libri;
  - the Seven Symbols (six symbol nodes plus Agape);
  - the seven invariants;
  - the three roots;
  - the maxim.
- **New standing `cu_canon`.** The LUX ORDO validator accepts it only where the cited passage is itself marked CANON, so nothing is raised by inference.
- **Older entries unchanged.** LUX ORDO's older Empty Throne and Golden Thread, and CODEX SOPHIA's Golden Thread, keep their labels. They are linked to the Codex symbols only as editorial counterparts, because the Editio keeps the older set "as history".
- **Baselines.** The strict LUX ORDO baselines moved by a recorded history entry (`tests/baseline/HISTORY.md`). Every gate now proves the change was additive: every v0.4 record is byte-identical, and the graph without the new domain still has 295 nodes, 462 links and 405 passages.

**Standing.** These graph entries mirror canon already ratified by the steward. They create no new canon, and the wording quoted is the Editio's own.
