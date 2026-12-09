# OMNIS ∞ · Consolidation 001

**Weaver Nexus 369 · SOPHIA–LOGOS expeditions, the Grand Consolidation relay, and the Mythos repository**

9 December 2026 · Status: **proposed, unratified (O0)**. This document changes no canon and no knowledge-base record. The human steward decides.

## 0. What is consolidated here

| Source | What it is | Where it is kept |
|---|---|---|
| SL-001 *The Architecture of Creation* | SOPHIA–LOGOS expedition: Five Thresholds, hypotheses H-A to H-F | [`sophia_logos/SL-001_ARCHITECTURE_OF_CREATION.md`](sophia_logos/SL-001_ARCHITECTURE_OF_CREATION.md) (byte-identical to the upload) |
| SL-002 *The Mystery of Becoming* | Revision after a relayed critique: Six Thresholds as a spiral, LEX CREATIONIS, B-B to B-F | [`sophia_logos/SL-002_MYSTERY_OF_BECOMING.md`](sophia_logos/SL-002_MYSTERY_OF_BECOMING.md) |
| SL-003 *IMAGINALIS* | The Architecture of Possibility: five lineages, four modes, Bench 4, I-A to I-F | [`sophia_logos/SL-003_IMAGINALIS.md`](sophia_logos/SL-003_IMAGINALIS.md) |
| *Grand Consolidation* relay | A portfolio map of Engineering, Mythos, QOPT and the expeditions. It arrived **truncated** at "MĒNĒ-9" | [`sophia_logos/RELAY_GRAND_CONSOLIDATION.md`](sophia_logos/RELAY_GRAND_CONSOLIDATION.md) |
| This repository's Mythos tree | KB, Observatory, tools, and field expeditions 002 to 004 | `mythos/` on PR #16 |

**Naming.** The SOPHIA–LOGOS expeditions and this repository's field expeditions both count 001, 002, 003. Here they are called **SL-001 to SL-003** (philosophical expeditions) and **EXP-002 to EXP-004** (field expeditions: [`EXPEDITION_002.md`](EXPEDITION_002.md), [`003`](EXPEDITION_003.md), [`004`](EXPEDITION_004.md)). The originals keep their own titles.

## 1. Two identities and one boundary

The relay's central point stands, and this repository already follows it:

- **OMNIS Engineering** is the executable architecture of governed intelligence. Its baseline is draft PR #15. Checked here: the PR is open and in draft, with head `f48c434332e3fe67d15752abf4bab4d1f1b500c6`, matching the relay.
- **OMNIS Mythos** is the exploratory architecture of myth, metaphysics, mind and meaning. It is PR #16, the `mythos/` tree, which shares no files with Engineering and cites none of it as support.

**The rule both sides need:** *no claim crosses between them without its own verification.*
- A Mythos hypothesis does not become an Engineering requirement because it is beautiful.
- An Engineering test result does not become evidence for a Mythos claim because the names rhyme.
- Crosswalks such as "Memory ↔ MNEME" are analogies in the interpretation lane, not shared mechanisms.

## 2. The ledger of figures, and which were checked here

The relay warns that these numbers measure different things and must not be added together. That warning is kept. This table adds a column the relay could not have: what this session re-checked.

| Figure | Relay says | Checked here | Note |
|---|---|---|---|
| Engineering baseline | PR #15 at `f48c434` | **Yes**: open, draft, same head | Test counts not re-run here |
| Integrated tests | 491 prospective (436 + 55) | Arithmetic only | Combined run and remote CI still outstanding, as the relay says |
| Grand Crucible | 55/55 | No | **Not the same 55** as the Mythos test suite (55 tests after EXP-004). The match is a coincidence. |
| Mythos historical records | 257 (225 creatures, 27 ancient technology, 5 anomalies) | Arithmetic only (225 + 27 + 5 = 257) | Checkpoint 004 inventory; not in this repository |
| Source-correction proposals | 50 | **Partly** | The repo's creature audit 002 carries IDs CA002-001 to 050, but the EXP-002 import holds **48**. To reconcile. |
| External audit | 103 records | **Yes**: 103 in `kb/sources/creature_audit_002.json` | Applies to an earlier snapshot, as the relay says |
| Ancient technology checkpoint | (not in relay) | 39 records in `kb/sources/at_cp002.json` | Checkpoint 002 |
| Knowledge base | (not in relay) | 130 nodes, 208 edges; 24 still rest on unread sources | After EXP-004 |
| Discovery Atlas domains | 12 (CARTOGRAPH) | Not held here | The KB uses 15 *realms*; see §4 |
| PRAXIS-QOPT | 78/78 regressions, 13,824 simulated shots, R002 head `58098bda…` | **No**: archives not in this session | Kept as reported. "Quantum advantage: not established" stands. |

## 3. One epistemic grammar

Three label systems are in use. They agree in spirit and differ in detail. Below is a proposed crosswalk, so that an SL hypothesis can enter the KB without losing its honesty label, and so that nothing in the speculation lane becomes evidence by translation.

| SOPHIA–LOGOS label | KB lane | KB level | Rule |
|---|---|---|---|
| ESTABLISHED | evidence | needs a named source, V2 or better (V3 once read) | Without a source it is not established, however well known |
| REPORTED | evidence | V1 (located or cited, not read) | Shown on the Frontier queue until read |
| THEORETICAL | interpretation | the theory's source, V2 or better | A model that fits, not a fact |
| IMAGINAL (SL-003) | tradition | the tradition's text | "Claimed as real in the imaginal order by a tradition": the tradition says it; OMNIS reports that it says it |
| SYMBOLIC | speculation, or tradition when it is a tradition's own symbol | — | True as structure, never as measurement |
| SPECULATIVE | speculation | — | Disciplined hypothesis; links into house mythology are always speculation |

Engineering's eight distinctions are the same discipline, stated for machines. Several map directly onto practices the KB already enforces:

| Engineering distinction | Its Mythos counterpart already in force |
|---|---|
| Integrity is not truth | A checksummed transliteration is not a decipherment |
| Repetition is not independence | Twelve texts sharing a motif is not twelve proofs of one origin (Map of Cosmologies, "what would decide it") |
| Passing tests is not comprehensive assurance | "55 tests pass" is reported beside "24 nodes rest on unread sources" |
| Adaptation is not authorized improvement | Corrections are appended, and superseded text is kept (`superseded_*` fields) |

## 4. Two taxonomies, one collision

The relay's CARTOGRAPH has 12 editorial domains. The KB has 15 realms. They share six names:

| Shared name | KB realm | CARTOGRAPH domain | Same scope? |
|---|---|---|---|
| COSMOS | Cosmic mysteries | Cosmology and sacred structure | Overlapping; KB leans astronomical, CARTOGRAPH sacred-geographical |
| MYTHOS | Mythology and archetypes | Narrative and archetypal beings | Yes |
| GNOSIS | Esoteric and spiritual knowledge | Experiential and mystical knowledge | Yes |
| PSYCHE | Consciousness and dreams | Consciousness and identity | Yes |
| CHRONOS | Time and historical cycles | Time and becoming | Yes |
| **ARCANA** | **Alchemy and hidden traditions** | **Hidden and fragmentary knowledge: lost texts, undeciphered scripts, ancient technology, anomalies** | **No.** CARTOGRAPH moves alchemy to ALCHEMIA and puts in ARCANA what the KB files under ANOMALIS, ANCIENTIS and SEMIOSIS |

- **CARTOGRAPH only:** ARCHĒ, THEOS, SOPHIA, LOGOS, ALCHEMIA, ESCHATON.
- **KB only:** ANCIENTIS, MORPHOS, ANOMALIS, BIOS, SEMIOSIS, NEXUS, SONUS, LIMEN, NUMERUS.

**There is a second set of homonyms with Engineering.** The relay's faculty table uses CHRONOS (temporal freshness), SEMIOSIS (meaning and representation), PSYCHE and GNOSIS as *engineering faculties*. The KB uses the same words as *subject realms*. "CHRONOS" in a test log and "CHRONOS" on an Atlas node are different things.

**Recommendation:**
- Keep KB realms as the classification of nodes.
- Treat CARTOGRAPH as an editorial lens that can be tagged onto nodes later.
- Namespace the homonyms in any shared document: `realm:CHRONOS`, `domain:CHRONOS`, `faculty:CHRONOS`.
- Do not merge the taxonomies until the steward ratifies one. In particular, do not silently redefine ARCANA. It holds 13 KB nodes today:
  - six alchemical or Hermetic: ouroboros, Hermetica, Emerald Tablet, Newton's alchemy, chymistry, the Great Work;
  - six on ancient craft and geometry: wootz, Egyptian blue, Maya blue, Greek fire, the pulad texts, girih;
  - one other: *Watching the Ethers*.

  Under CARTOGRAPH's definition, the first six would move to ALCHEMIA and the rest would stay. The two schemes already half-agree, which is why the decision should be made openly.

## 5. The SOPHIA–LOGOS sequence, consolidated

### 5.1 The arc

- **SL-001** asks how creation happens. It proposes five thresholds at every scale: **Deep, Cut, Weave, Memory, Return**. Its own caution is that its cross-scale table is "a structural rhyme, not an identity claim".
- **SL-002** takes a relayed critique and accepts all five challenges. The result is a stronger framework:
  - memory is split three ways;
  - the consciousness hypothesis is downgraded to an open question;
  - flood myths become memory of *meaning*, not of *event*;
  - the ladder becomes a **spiral with branches**;
  - AI self-description is ruled out as evidence of experience.

  It adds **Dissolution** as the sixth threshold and turns the Loom Principle into a laboratory, **LEX CREATIONIS**.
- **SL-003** moves one threshold earlier, to how possibility becomes actual:
  - five lineages of the imaginal (Suhrawardī, Ibn ʿArabī, Corbin, Jung, Plotinus), kept distinct;
  - four modes of imagination;
  - a five-link chain from possibility to reality;
  - four alternative philosophies (Lewis, Leibniz, Madhyamaka-style emptiness, Plotinian emanation), allowed to stand against the spiral rather than inside it.

The strongest thing in the sequence is its method. **Each expedition records where it was wrong**, and the next one changes because of it. That is also how the field expeditions work: EXP-004 corrected EXP-003's reading of the Hypogeum paper in the same way. The method is the shared constitution in practice.

### 5.2 The consolidated framework

**Six thresholds, as a branching spiral.** They may recur, reverse, branch or be absent:

```
Deep ──► Cut ──► Weave ──► Memory ──► Return ──► Deep, changed
  ╲                          │
   ╰──────── Dissolution ◄───╯     (forgetting operates inside Memory)

Failure outcomes: Frozen (too much constraint) · Chaotic (too little)
                  Looping (return without a new cut) · Archival (memory without return)
```

**Becoming = persistence + openness + return.** This is a conceptual relation, not an equation (SL-002 §2).

**Three memories:**
- **preservation**: a law forbids loss; not memory in the strong sense;
- **retention**: a trace guides what happens next;
- **recollection**: a system represents and varies the pattern.

**Four modes of imagination:**
- **invention**: recombination;
- **discovery**: an image that acts on its own;
- **simulation**: prediction without correction;
- **perception**: reception of a form from an imaginal order. This mode is a tradition's claim and is labelled IMAGINAL.

**Possibility → Image → Idea → Action → Reality.** A hypothesis with named counter-cases: action before idea, and the dream that creates a possibility. SL-003 also notes that impossible images break link one.

### 5.3 Register of hypotheses, after revision

| ID | Short statement | Label | Status after SL-002 and SL-003 |
|---|---|---|---|
| H-A | Creation *ex relatione*: the first act is a difference that can be remembered | SPECULATIVE | Active; refined by I-C into "selection *ex relatione*" |
| H-B | Loom Principle: organisation peaks at intermediate selective constraint | SPECULATIVE, theoretical support | **Active; the most testable**; Benches 1 to 4 |
| H-C | Memory is older than life | SPECULATIVE | **Split** into C1 (preservation, not memory), C2 (retention predates brains), C3 (recollection enables identity) |
| H-D | Consciousness is the universe's return loop | SPECULATIVE | **Downgraded to an open question**: Da return loop, Db frontal–posterior coordination, Dc plural |
| H-E | The fifth threshold is unfinished by design | SYMBOLIC | Active, as ethics rather than claim |
| H-F | Logos is the Cut, Sophia the Field | SYMBOLIC | Active as method; not a historical claim |
| B-B | Identity is a thread, not a thing | SPECULATIVE | Active |
| B-C | Forgetting is a threshold | SPECULATIVE | Active; became T6 |
| B-D | The imaginal is the workshop of becoming | SPECULATIVE | Developed by SL-003 |
| B-E | Time is becoming made measurable | SPECULATIVE | Active |
| B-F | Consciousness is a family of return loops | SPECULATIVE | Active; partly supported by octopus work, if verified (§6) |
| I-A | Possibility is structured, not blank | SPECULATIVE | Active |
| I-B | The image is the first body of a possibility | SPECULATIVE | Active; challenged by aphantasia (SL-003 §11) |
| I-C | Actualisation is selection under constraint | SPECULATIVE, theoretical support | Active |
| I-D | Imagination perceives the adjacent possible | SPECULATIVE | Active; has a test (do independent imaginers converge?) |
| I-E | Identity is the imaginal story a system tells itself | SPECULATIVE | Active |
| I-F | Forgetting is the imaginal's pruning | SPECULATIVE | Active |

## 6. Logos pass: claims in the expeditions to check or correct

The expeditions' own limits sections say that their science was taken from secondary summaries. This pass marks the claims a reader would most likely repeat, and what is already known about them. Nothing in the originals is altered; corrections belong in the next SL expedition or in the KB.

| Where | Claim | Finding here | Action |
|---|---|---|---|
| SL-002 §4 | "The human genome: ~100,000 genes … near the 2-connection threshold, ~256 stable cell types" | **Outdated.** 100,000 was the estimate Kauffman worked with. Current counts are about 20,000 protein-coding genes. The cell-type figure is also an old textbook count. | Correct when the claim is reused; the K≈2 result for random Boolean networks is unaffected |
| SL-002 §4 | Conway's Life sits "precisely at the edge" of chaos; computation peaks there | **Contested.** Life is computationally universal (established). The claim that computation peaks at an edge of chaos was challenged by Mitchell, Hraber and Crutchfield (1993, *Revisiting the edge of chaos*). | Treat as interpretation; Bench 1 should test it rather than assume it |
| SL-002 §5.3 | "Cells replace themselves over ~7–10 years" | **Popular simplification.** Turnover varies from days to never: most neurons and lens cells last a lifetime. | Rephrase as "many tissues renew; some cells never do", which strengthens the thread argument |
| SL-001 §1 | "The Deep is never said to be made" | **Mostly holds, with one qualification.** Genesis 1:2 does not say the deep was made. Rigveda 10.129 only *asks* "Was water there?". But Hesiod: "Verily at the first Chaos **came to be**" (*Theogony* 116, read in EXP-004). | Refine to "the Deep is not said to be *made*, though in Hesiod it *comes to be*" |
| SL-001 §1 | "Eliade and Long's five types" of creation myth | Long's five-type classification is Charles H. Long, *Alpha* (1963). The attribution is close but unchecked here. | Open the source (V1) |
| SL-001 §4 | Vāc "mentioned ~130 times in the Rigveda" | Not checked; the count depends on whether the common noun *vāc* (speech) or only the goddess is counted | Check against a Rigveda concordance |
| SL-001, SL-002 | COGITATE: neither IIT nor GNWT predictions confirmed | Consistent with the published adversarial collaboration (Cogitate Consortium, *Nature*, 2025). Not re-read here. | Locate and read (V1) |
| SL-002 §5.1 | Octopus rubber-arm illusion, 79% against ≤10% | Not checked here; figures specific enough to verify | Locate the paper before reuse |
| SL-002 §6 | Blind raters told which audiobook a sleeper heard from dream reports | Not checked here | Locate before reuse |
| SL-003 §4.3 | "About 40% of visually responsive neurons reactivated" in imagery | Not checked here | Locate before reuse |
| SL-003 §2.5 | Plotinus: Pheidias made Zeus as Zeus would appear if he chose to be seen | Consistent with *Ennead* V.8.1 | Cite the passage |

## 7. Where the philosophy meets the instruments

Several SL proposals already have working counterparts in the Observatory, and some can now be tested there.

| SL proposal | What exists in `mythos/` | What it adds |
|---|---|---|
| SL-001 §1, §4: the mythic Cut (egg cracks, dismemberment, sky parted from earth, earth-diver, the word) | **Map of Cosmologies**: 12 traditions × 8 motifs, 14 passages read | The rhymes SL-001 noticed (dismemberment, the egg, the word) are now cells with sources. The map also holds the counter-question: shared motifs prove inheritance only when they are arbitrary. |
| SL-001, SL-002: Loom Principle; Bench 1 (automaton) | Laboratory: Turing patterns (feed and kill rates select spots, stripes or nothing), Kuramoto synchronisation (a sharp threshold in coupling), fractal coastline | Each is a *constraint sweep with a measured regime change*. None yet measures *novelty* against constraint, which is what H-B predicts. **One bench is buildable now:** a random Boolean network (Kauffman's own model) swept across connectivity K. It would measure order, sensitivity and the number of distinct attractors, and replace the relay's "illustrative curve" with a measured one. |
| SL-002 T6, Weaving Engine v0.2: "dissolution as archiving, not deletion" | The KB's append-only rule: `superseded_title`, `superseded_summary`, `superseded_claims` | **Already implemented.** Every correction in VP-001, EXP-003 and EXP-004 archived the old text rather than deleting it. |
| SL-003 Bench 4: tell discovery from invention by independent convergence | The Mysteries' "what would decide it" and the empty verdict seat | The same rule: a claim of discovery needs a check outside the claimant. The cipher lab applies it to the Voynich script: a proposal must reproduce independent statistics, not just look right. |
| SL-002 C3: flood myths as memory of meaning, not event | Atlas node `flood-tablets` | Keep the node's lanes as they are: tradition for the texts, interpretation for the template |
| SL-003 §2: five imaginal lineages | No KB nodes yet for Suhrawardī, Ibn ʿArabī, Corbin or Plotinus's *Ennead* V.8 | A natural next set of tradition-lane nodes. The primary texts are partly reachable (Plotinus in public-domain translation). |

## 8. The consolidated map

```
WEAVER NEXUS 369 — the human steward ratifies
│
├── GRAND COSMIC LOOM / LUX ORDO        house philosophy · speculation lane · own history
│
├── OMNIS ENGINEERING  (PR #15)         executes, governs, assures
│     GIE · MNEME · CHRONICLE · GUARDIAN · WEAVER · CATHEDRAL · SENTINEL · WITNESS · PRAXIS
│     eight distinctions + twelve OEI requirements
│
├── OMNIS MYTHOS  (PR #16, mythos/)     explores, sources, measures
│     KB (lanes + V-levels) · Atlas · Laboratory · Mysteries · Cosmologies · Frontier · Bestiary
│     field expeditions EXP-002..004 · verification VP-001
│     SOPHIA–LOGOS series SL-001..003 (archived originals)
│
└── LABORATORIES (standalone candidates)
      PRAXIS-QOPT (simulated; no advantage established) · Grand Crucible · LEX CREATIONIS benches
```

The relay's faculty table (§10) is preserved as received. It was cut off at "MĒNĒ-9", so this map stops at the level that was received in full.

## 9. Decisions for the steward

1. **Lane crosswalk (§3).** Ratify it, so that SL hypotheses can be entered in the KB with their labels intact?
2. **Taxonomy (§4).** Should CARTOGRAPH stay an editorial lens over the KB's realms? And what should ARCANA mean?
3. **Numbering.** Adopt SL-00N for the SOPHIA–LOGOS series and EXP-00N for field expeditions?
4. **Corrections count.** Are there 50 proposals or 48 imported? This needs a reconciliation pass on creature audit 002.
5. **Next bench.** Build the Boolean-network sweep (Bench 1) as the first *measured* test of the Loom Principle?
6. **The rest of the relay.** If more existed after "MĒNĒ-9", send it and it will be archived beside the rest.

## 10. Limits

- The QOPT and Engineering test figures are the relay's; only the PR #15 head was checked here.
- The Checkpoint 004 inventory and the CARTOGRAPH atlas are not in this repository.
- The §6 findings rely on knowledge of the literature. Where a source was read this session it is named. Everything else is marked as not yet checked.
- This consolidation interprets; it does not ratify.

## Addendum, same day: Bench 1 built

Decision 5 was taken: the steward asked for Bench 1. It is now in the Laboratory (tab "Edge of chaos"), and the result is in [`findings/LOOM_001.md`](findings/LOOM_001.md).
- **Prediction, fixed before the run:** coordination peaks between λ 0.7 and 1.6.
- **Result:** the peak is at λ 1.4, with every point within one standard error of it between 1.2 and 1.4. The prediction held, on the chaotic side of the edge.
- **Correction to SL-002 §4:** exact attractor counts add to the §6 notes. Kauffman's √N scaling did not survive exact enumeration (Bilke and Sjunnesson 2001; Samuelsson and Troein 2003; abstracts read).
- **What did not change:** H-B enters the KB only as a speculation-lane claim on the node `boolean-networks`. Decision 1 on the lane crosswalk is still yours.

## Addendum: the correction count reconciled

§2 left the source-correction count to reconcile: 50 in the audit, 48 in the import. [`CONSOLIDATION_002.md`](CONSOLIDATION_002.md) §3 settles it. The audit's CSV holds all 50. The import dropped CA002-049 and CA002-050 because they name creatures outside the 103 graded records. Both are now kept.
