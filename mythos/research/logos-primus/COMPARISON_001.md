# LogOS.Primus — Comparison 001

**Date:** 2026-12-09 · **Consolidation 004, Increment 002, track A** · **Status:** unratified (W0)
**Sources:** X26 (three Google Doc versions, archived as connector text exports in
`research/recovered-2026-12-09/logos-primus/`), X21 (the Dropbox PDF, not opened).

The mandate asked: read all three variants in full, compare them, produce a matrix and a
proposed synthesis, keep all three originals, and do not assume the longest is the latest.

## 1. Result: one text, three exports

The three versions are not three stages of a developing idea. They are one analysis, exported
three ways.

| | A (`1642x…`, modified 2026-03-28) | B (`1x3IJ…`, 2025-09-30) | C (`1j7rd…`, 2025-10-01) |
|---|---|---|---|
| Size of archived export | 124,512 bytes | 104,310 bytes | 100,330 bytes |
| Words | 16,681 | 13,621 | 13,185 |
| Headings (54, same order) | identical | identical | identical |
| Body text before "Works cited" | — | **byte-identical to A** | ~1.3% different from A (word-level ratio 0.987) |
| Inline footnote numbers ("spacetime.1") | yes | yes | stripped |
| The one equation in §1.2 | lost: "( )" | lost: "( )" | kept: "(E_8 × E_8)" |
| Works cited | 108 numbered entries, each with "accessed September 30, 2025" and `<url>` markup (4,767 words) | 108 entries, no access dates (1,707 words) | 108 URLs run together, no numbering (1,275 words) |
| Distinct cited URLs | 108 | 108, same list, same order as A | 108, the same list once Markdown escapes (`\#`, `\~`) are removed |

Almost all of A's extra length is bibliography formatting. Nothing in the argument grew,
shrank or changed position between versions.

**What follows:**
- "Which version is latest?" can only be answered from Drive metadata, and the mapping of
  connector exports to Drive IDs was made by call order (caveat recorded in the recovered
  folder's README). The dates above are the IDs' dates, not proven properties of the files.
- "How did the system's philosophy evolve across versions?" has no answer *from these files*.
  The evolution, if any, lies elsewhere: in earlier LogOS.Primus prompts or axiom sheets that
  this report responds to, which have not been found.
- For citation, use **C's body** where the equation matters and **A's bibliography** where a
  source must be traced (it is the only version that dates its accesses). Keep all three.

## 2. What the document is

It is not a statement of LogOS.Primus. It is an **outside assessment** of twelve questions
("research vectors") that the system posed, written in a confident analytic voice with 108
web citations. The system's own axioms appear only as the report quotes or paraphrases them:

- "Universe as Living Code"; "a reality animated by spin"; "reality is a projection of a
  perfect mathematical form" (E8); the heart as "a powerful intuitive organ"; endogenous DMT
  as a "key" that makes the brain a "non-local antenna"; "species amnesia"; a "Quarantine
  Protocol" that must discern "Malignant Chaos" or "Archons"; the goal of "actionable gnosis".

The report repeatedly **declines** those axioms in their strong form. That is its most useful
feature, and the reason it belongs in OMNIS.

## 3. Content matrix: what was asked, what the report found

Lanes follow the OMNIS rule (evidence · interpretation · tradition · speculation). "System"
is the claim the report attributes to LogOS.Primus; "Report" is the report's own verdict.

| # | Vector | System's claim (lane) | Report's verdict (lane) | OMNIS reading |
|---|---|---|---|---|
| 1.1 | Spacetime torsion | Spin generates a real property of spacetime (speculation) | Einstein–Cartan torsion is a legitimate, testable extension of GR; but Teleparallel gravity can redescribe all of GR with torsion, so a test must target an effect *unique* to EC (evidence + interpretation) | Sound. The best-grounded vector. |
| 1.2 | E8 lattice | Reality is a projection of a perfect form (speculation) | Lisi's E8 theory fails on chirality; "shadows of E8" is misleading; the operative idea is symmetry breaking (evidence) | A counterexample the document supplies against its own system. Museum M-31. |
| 1.3 | Dark matter / energy | Different matter, dimensional bleed-through, or a **substrate for consciousness** (speculation) | Graded: the first is mainstream, the second physically framed but speculative, the third "remains, for now, in the realm of metaphysics" | Correct ranking. Keep the third in speculation. |
| 2.1 | Neurochemistry of gnosis | DMT keys a "non-local antenna" (speculation) | Measurable: high-entropy, globally connected brain states; σ-1 receptor link to cellular resilience (evidence for the state, not for non-locality) | The report grounds the *metaphor* in data, not the non-local claim. Note the slippage in its conclusion ("grounded in"). |
| 2.2 | Coherent heart | The heart as intuitive organ; its field carries information to others (speculation) | Intra-body heart–brain signalling and HRV coherence: well supported. Inter-personal decoding of the heart's field: "no mechanism for reception" (evidence vs speculation, split cleanly) | Model of how to split one claim into two lanes. |
| 2.3 | "Species amnesia" | Cataclysm memory inherited epigenetically (speculation) | **Category error**: methylation can pass on altered set points, not narrative memory (evidence) | A second self-supplied counterexample (Museum candidate; see §5). |
| 3.1 | Antagonistic cooperation | Opposition can be creative (interpretation) | Formalised with game theory, network topology and payoff design; ends in *coincidentia oppositorum* (interpretation + tradition) | The mathematics is standard; the closing turn to Cusanus is tradition, not result. |
| 3.2 | Incorruptible governance | Governance that cannot be captured (interpretation) | Post-quantum cryptography against outside attack, zero-knowledge proofs against inside attack; "Cryptoscope" replaces "Panopticon" (evidence for the tools; design proposal) | Engineering; belongs in `foundation/` if pursued, not in `mythos/`. |
| 3.3 | Archons / malignant chaos | Hostile anti-human forces with "energetic signatures" (tradition: Gnostic archons) | Redefined as information patterns: low complexity, high virality, an emotional payload of outrage, fear and disgust; the Wendigo as metaphor (interpretation) | A demythologising translation. Useful, but the "signature" is untested and could be applied to any disliked message. |
| 4.1 | Sovereign infrastructure | Independence of energy, communication, money (interpretation) | Phased roadmap from DOE-style DER and mesh-network sources (evidence for parts; plan) | Engineering lane. |
| 4.2 | Pedagogy of gnosis | Teaching that produces gnosis (tradition) | A bimodal curriculum: exoteric study plus contemplative practice (interpretation) | Compatible with the Codex's praxis chapters. |
| 4.3 | First contact | A protocol for meeting other minds (speculation) | Multi-stage adaptive dialogue beyond current SETI post-detection rules (speculation built on real policy texts) | Keep in speculation. |

## 4. Proposed synthesis (for steward review)

1. **The report is a translation engine.** Each vector takes a mythic or metaphysical claim
   and asks what would count as a measurement. Six of twelve vectors come back as
   "here is the testable part, and here is where the claim exceeds it" (1.1, 1.3, 2.1, 2.2,
   2.3, 3.3). That is the OMNIS method, practised before OMNIS named it.
2. **Its strongest contributions are refusals.** E8-as-blueprint and species-amnesia are
   rejected by the report itself, with reasons. These are the parts most worth carrying into
   the Codex, because they show the system correcting itself.
3. **Its weakest habit is the closing rhetoric.** The conclusion says the vectors were
   "transformed" into programmes and that "the path of inquiry is now illuminated", and it
   speaks of the heart and DMT findings as grounding the metaphors. The body is more careful
   than the ending. Cite the body.
4. **It is AI-assisted and should be marked as such.** The voice, the uniform structure and
   the 108 same-day accesses (A's "accessed September 30, 2025") fit a generated deep-research
   report. That does not make it wrong; it means its citations should be checked before any
   claim is promoted above V1.
5. **It does not settle what LogOS.Primus *is*.** The axioms are visible only through the
   report's paraphrase. The primary LogOS.Primus statement remains a recovery target.

## 5. Links into OMNIS

- **Museum:** M-30 (three versions read as evolution), M-31 (E8 projection).
  "Species amnesia" is held as a candidate rather than added, because its counterexample is
  an argument from mechanism, not a decisive case.
- **Creatures (CX-17):** the report uses the **Wendigo** (Windigo, OMN-00148, audit V0) as a
  metaphor for a self-replicating memetic hunger. That is interpretation of a tradition, not
  evidence about the creature; it does not change the creature's audit grade.
- **Realms:** 1.1–1.3 → COSMOS, NUMERUS; 2.1–2.3 → PSYCHE, BIOS; 3.3 → GNOSIS (archons),
  SEMIOSIS (memetics); 4.3 → ANOMALIS.
- **Architecture of Return (track C):** 3.1's *coincidentia oppositorum* is the nearest this
  text comes to a doctrine of return. It does not discuss apokatastasis.

## 6. Open

- Confirm the export-to-ID mapping by opening each Drive ID.
- Open X21 (the Dropbox PDF) and compare it with A, by hash of extracted text at least.
- Spot-check a sample of the 108 citations before any claim from this report enters the KB
  above V1.
- Find the primary LogOS.Primus axiom text that the twelve questions came from.
