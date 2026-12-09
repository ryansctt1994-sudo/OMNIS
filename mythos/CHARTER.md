# OMNIS Mythos Charter

Status: proposed, unratified (W0, O0). Mythos only. Nothing here touches the
OMNIS Engineering qualification work in `foundation/`, and nothing there is
cited as support for anything here.

## The one rule

**Meaning is not evidence.** The Loom gives meaning; the Forge keeps the
receipts. Every idea may join the exploration, but each one says which lane it
is travelling in, and so does every connection between ideas.

## The four lanes

Every node and every claim in the knowledge base (`kb/omnis_kb.json`), and
every edge between nodes, carries exactly one lane.

| Lane | Colour in the Observatory | What it means | Example |
|---|---|---|---|
| `evidence` | chalk white | Established by material remains, primary texts, measurement or proof | The Antikythera mechanism has a 223-month Saros dial |
| `interpretation` | Maya blue | A reading that scholars argue for from evidence; can be wrong | Watkins' reconstructed formula "he slew the serpent" |
| `tradition` | ochre gold | What a living or historical tradition teaches about itself, recorded as taught | The Norns lay down the lives of men at Urðr's well |
| `speculation` | cinnabar | Imaginative hypothesis, OMNIS house mythology, or our own conjecture | The Loom and Forge as a single cosmological image |

Rules:

1. A connection's lane can never be stronger than the weaker of the reasons
   given for it. Two evidence nodes joined by a resemblance make an
   `interpretation` or `speculation` edge, not an `evidence` edge.
2. A `parallel` edge asserts resemblance only. It never asserts descent,
   influence or identity. Descent needs a `lineage` edge with its own source.
3. Agreement between AI branches counts for nothing (carried over from the
   Creature Atlas audit rules).
4. Corrections are appended, never overwritten. A superseded claim stays in
   place with a pointer to what replaced it.
5. Restricted, sacred or initiatory knowledge is recorded only as published
   with community involvement. We do not seek what is closed.

## Mapping to the archive's existing grades

The lanes are a coarse layer on top of the grades already in use; they do not
replace them.

| OMNIS evidence class (AT and OMN records) | Usual lane |
|---|---|
| Archaeologically documented | evidence |
| Historically attested in primary sources | evidence |
| Materially evidenced | evidence |
| Academically interpreted | interpretation |
| Hypothetical reconstruction | interpretation |
| Traditionally claimed | tradition |
| Disputed | interpretation (with the dispute recorded) |
| Speculative or anomalous | speculation |
| Unsupported by current evidence | evidence lane, verdict `unsupported` |
| Unknown | none: the node carries an open question instead |

Two classes are added for this layer, as proposals:

- **Computationally demonstrated**: a mathematical or computational result
  anyone can rerun from `tools/`. Lane `evidence`.
- **House mythology (unratified)**: OMNIS's own cosmology (Grand Cosmic Loom,
  LUX ORDO, DRP and kin). Lane `speculation`, always, until ratified, and even
  then it is ratified as *art and orientation*, not as a claim about the world.

Verification levels V0 to V5 from Creature Atlas audit 002 still apply to
creature records and are carried in their `checked` field.

## What "checked" means here

- `AT-pass3 2026-12-07` or `CA-audit-002 2026-12-07`: the record was checked
  against a source in that earlier pass; this repository carries the summary.
- `computed`: rerun by a tool in this repository.
- `unchecked`: written in Discovery Sweep 001 from Claude's general knowledge
  of the scholarship. The citation names where to look, but the page was not
  opened in this pass. Treat as reported until a later pass opens it.

## Realms

The twelve founding realms, plus three proposed by Discovery Sweep 001:

MYTHOS · GNOSIS · PSYCHE · COSMOS · ARCANA · ANCIENTIS · MORPHOS · ANOMALIS ·
BIOS · CHRONOS · SEMIOSIS · NEXUS, and proposed SONUS (sound and resonance),
LIMEN (thresholds, initiation, death and return) and NUMERUS (number,
cycles and ancient computation).
