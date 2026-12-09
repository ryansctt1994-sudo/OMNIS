# OMNIS Mythos · Discovery Sweep 001

The Grand Expedition, Discovery Mandate 001 · 9 December 2026 · Claude
Status: proposed, unratified (W0, O0)

## The short version

- **The archive is recovered and mapped, and it is not in GitHub.** Every
  branch of this repository is OMNIS Engineering qualification work
  (`foundation/`). The Mythos archive lives in claude.ai artifacts, Dropbox
  `/WEAVER_NEXUS/07_MYTHOS_AND_LOOM` and `08_INTAKE/.../05_WEAVER_LOOM_MYTHOS`,
  and Google Drive. This sweep gives Mythos its own tree, `mythos/`, which
  shares no file with `foundation/`.
- **One genuine finding.** All 11 distinct ancient calendar and planetary
  cycles we tested are the most accurate cycle of their length that exists
  (`findings/CYCLES_001.md`). Shared cycle numbers between cultures are
  therefore not, alone, evidence of contact.
- **Three instruments and an observatory are built and tested:** a typed
  knowledge base of 96 subjects and 127 lane-tagged threads, a validator
  that enforces the charter, the Celestial Cycles Engine, the interactive
  Atlas, and a Laboratory of four live experiments. 21 tests pass.
- **Three new realms are proposed:** SONUS, LIMEN and NUMERUS.
- **We corrected ourselves twice on the way**, and say so below. The
  instruments caught both errors.

## 1. What was recovered

Read in full this session: the Dec 7 Drive and Dropbox sweep, the Mythos
systems comparison, Creature Atlas audit 002, and Ancient and Hidden
Technologies passes 1 to 3. The rest is known through those documents.

| Body of work | State | Where it lives | Carried into the knowledge base |
|---|---|---|---|
| Creature Atlas (OMN-00001 onward) | 103 records audited, 76 at V3 or better, 50 corrections proposed | Artifacts; channel folder `omnis/creature-audit-002/` | 8 records, with V-levels, as anchors for MYTHOS and LIMEN |
| Ancient and Hidden Technologies (AT-01 to AT-27) | 25 of 27 spot-checked; Pass 4 proposed | Artifact | 17 records, with their evidence classes |
| LUX ORDO Codex | Codex v1.0 with corpus v15.0 in force; v1.9 handoff is the reading guide | Dropbox 07 and 08_INTAKE | 1 house node |
| Grand Cosmic Loom / Master Codex | v5.1 baseline exists only as a chat excerpt | Channel uploads only | 1 house node, with the gap as an open question |
| DRP v0.2 | Nine invariants, unratified | Channel chat only | 1 house node |
| Metatron (Module 3) | Talmud, 3 Enoch, Zohar | Artifact | 1 node |

House mythology enters the knowledge base only in the speculation lane. The
validator refuses anything else.

## 2. Housekeeping the archive still needs

Carried forward from the Dec 7 systems comparison. None of it is done here:
it changes files in Drive and Dropbox, which is your call.

1. Save Grand Cosmic Loom v5.1, the Dec 6 Master Codex and DRP v0.2 to
   Dropbox `07_MYTHOS_AND_LOOM`. Today they exist only in chat.
2. Rename the two other "Loom" numbering lines so "Loom" plus a number always
   means the cosmology: "Loom Canonization Protocol v2.0" (LUX ORDO) and
   "Loom / Mythos Continuity Kernel" (the v0.x atlas line).
3. Choose one list of Sophia's forms; keep the other two as named variants.
4. Write the missing crosswalk between the three invariant sets and the two
   nine-gate sets.
5. Apply the 50 Creature Atlas corrections (CA002-001 to 050) and the Pass 4
   source replacements for the seven AT records that lean on encyclopedia
   overviews.

## 3. The sweep: where the most interesting opportunities are

Ranked by how much each one connects, how well it can be tested, and how
little it duplicates the archive.

| Rank | Opportunity | Realms | Why it ranks here | Built this pass |
|---:|---|---|---|---|
| 1 | Calendars forced by number | CHRONOS, NUMERUS, NEXUS | Testable, cross-cultural, links the Antikythera mechanism to Babylon, China and the Maya, and comes with a clear verdict | Engine, finding, lab experiment |
| 2 | Geometry in the eye | PSYCHE, MORPHOS, NEXUS | The visual cortex generates spirals, lattices and tunnels by itself. Some "sacred geometry" may be recognition, not invention. A blind-coding test is possible | Lab experiment, hypothesis node |
| 3 | The thread before fate | MYTHOS, ANCIENTIS | The house Loom has real ancestors: Moirai, Norns, Spider Woman, khipu. Cord is Neanderthal-old. Codable against Berezkin's motif catalogue | Hypothesis node, thread cluster |
| 4 | Serpent-slayer phylogeny | MYTHOS | Tiamat, Vritra, Typhon, Jörmungandr and Aži Dahāka already sit in the Creature Atlas; d'Huy-style phylogenetics could test inheritance against recurrence | Cluster with lineage versus parallel edges kept apart |
| 5 | Anomaly hygiene | ANOMALIS | The archive's best results are its debunkings: Delhi pillar, Dendera, Baghdad battery. Same treatment for Dogon Sirius, golden-ratio claims, the wood wide web and 3-6-9 | 8 nodes, all graded |
| 6 | Real empty thrones | SEMIOSIS, GNOSIS | The house's Empty Throne has precedents in the Byzantine hetoimasia and early Buddhist empty seats | Node linked to the house symbol |
| 7 | Medieval quasicrystals | MORPHOS, ARCANA | Girih craftsmen built near-Penrose tilings in 1453; links to the archive's Quasicrystal Loom page | Nodes |
| 8 | Minds without centres | BIOS, PSYCHE | Slime moulds, octopus arms, adversarial consciousness tests | Nodes |
| 9 | Unread scripts | SEMIOSIS | Voynich, Rongorongo, Linear A, beside khipu | Nodes |
| 10 | Archaeoacoustics | SONUS | Chavín is well instrumented; Ħal Saflieni is not. A clean comparison | Nodes, proposed realm |

## 4. Proposed new realms

- **SONUS: sound, resonance and acoustics.** Chavín's galleries, Chladni
  figures, the harmony of the spheres (where Kepler found his third law),
  Ħal Saflieni. Sound kept turning up under ANCIENTIS and MORPHOS without a
  home.
- **LIMEN: thresholds, initiation, death and return.** Inanna's descent,
  rites of passage, makishi, hospital studies of resuscitation, the jellyfish
  that develops backwards. Recognition–Return and DRP belong here.
- **NUMERUS: number, cycles and ancient computation.** Calendar cycles,
  goal-year periods, the Antikythera mechanism, and 3-6-9. CHRONOS is about
  time as lived and told; NUMERUS is about the arithmetic underneath.

## 5. What was built

```
mythos/
  CHARTER.md                 four lanes, mapping to existing grades, rules
  DISCOVERY_SWEEP_001.md     this report
  kb/omnis_kb.json           96 subjects, 127 threads, every one in a lane
  tools/validate_kb.py       the charter as code
  tools/cycles.py            Celestial Cycles Engine
  tools/build_observatory.py writes observatory/kb.js from the two above
  tools/test_mythos.py       21 tests
  findings/CYCLES_001.md     the first finding
  observatory/index.html     the Atlas: a loom-wheel of 15 realms
  observatory/lab.html       four live experiments
```

**The Atlas** places every subject in its realm on a wheel and draws each
connection as a thread in its lane's colour: chalk for evidence, Maya blue
for interpretation, ochre for tradition, cinnabar for speculation. Dashed
threads are parallels (resemblance only). You can filter by lane or realm,
search, open a random mystery, or press Wander and let it walk its own
threads. Each subject shows its claims one by one, each in its lane, with
its source, its open questions and whether it has been checked.

**The Laboratory** runs four experiments in the page:
1. *Calendar cycles*: every possible cycle's accuracy against its length,
   with the convergent frontier and the cycles real calendars used. Enter
   any two periods to test your own.
2. *Form constants*: stripes and lattices of cortical activity, and how they
   look through the retina-to-cortex map.
3. *Golden angle*: a seed head with an adjustable divergence angle and a
   measured evenness score.
4. *Number wheel*: digital-root orbits in any base, showing why doubling
   skips 3, 6 and 9 in base 10 and what changes in other bases.

## 6. Corrections we made to ourselves

The charter says corrections are appended, so here they are.

1. **A false claim about base 13.** The first draft of the knowledge base
   said doubling visits every digital root in base 13. It does not: roots
   work modulo 12, which shares the factor 2 with the multiplier, and the
   orbit is trapped at 1, 2, 4, 8. The test suite caught it. The claim now
   reads correctly for base 12, where doubling reaches every root except 11.
2. **An over-claim about the Saros.** An early note said the anomalistic Saros
   (239) was "not a convergent", which is true but incomplete: it is a
   semiconvergent and still the best fraction of its size. The knowledge
   base says so.
3. **A date slip.** The oldest twisted cord (Abri du Maras) is Middle
   Palaeolithic and Neanderthal, not Upper Palaeolithic.
4. **A lane slip.** A link from Loom and Forge to the replication crisis was
   tagged `interpretation`. The validator refused it: links into house
   mythology are speculation.

## 7. On 369

The house signs itself WEAVER NEXUS 369, so the sweep looked at 3, 6 and 9
under its own rule. The pattern is real: doubling from 1 in base 10 cycles
1, 2, 4, 8, 7, 5 and never touches 3, 6 or 9. The cause is plain arithmetic
(3 divides 9, and powers of 2 are never divisible by 3), and it belongs to
base 10. The often-quoted Tesla line about 3, 6 and 9 has no primary source
we could locate. Our suggestion is to keep 369 on its own merits, because the
arithmetic is beautiful, and to drop the borrowed authority. Speculation
lane; your decision.

## 8. Limits of this pass

- 60 of 96 subjects are marked `unchecked`. They were written from Claude's
  general knowledge of the scholarship, with citations naming where to look,
  but the pages were not opened this session. They are reported, not
  verified, until a later pass opens them.
- English-language sources only. No restricted or initiatory material was
  sought.
- Node positions on the wheel show realm membership, not similarity.

## 9. Proposed next passes

| Pass | Work | Output |
|---|---|---|
| Sweep 002 | Open the sources for the 60 unchecked nodes; grade with V-levels | Updated knowledge base, corrections file |
| CYCLES-002 | Sensitivity analysis; add Sothic, Hebrew, Islamic, yuga and Hamlet's Mill numbers; test the independence prediction | Finding |
| FORM-001 | Blind-code form-constant motifs in a sample of rock art and textile traditions against other geometry | Protocol, then data |
| THREAD-001 | Code the weaving-fate motif against Berezkin's catalogue and who spun in each society | Dataset |
| SERPENT-001 | Lineage-versus-parallel test on the Chaoskampf cluster using the Creature Atlas records | Phylogeny |
| AT Pass 4 | Crucible-steel trade chain and African metallurgy, as the AT document proposes | AT records |
| Import | Load all Creature Atlas and AT records into the knowledge base, not just anchors | Larger graph |
