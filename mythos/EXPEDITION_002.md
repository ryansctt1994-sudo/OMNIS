# OMNIS Mythos · Grand Expedition 002 · The Living Cosmos

9 December 2026 · continues [Discovery Sweep 001](DISCOVERY_SWEEP_001.md) on the same branch (PR #16)

## The short version

- **Recovered:**
  - The whole of Ancient Technology Checkpoint 002 (39 records, 103 graded
    claims, the disputes and the Pass 5 frontier) is now in the Atlas.
  - The Creature Atlas audit 002 (103 creatures, 48 corrections) is now a
    browsable Bestiary.
- **Discovered:**
  - [HARMONY-001](findings/HARMONY_001.md): musical scales of 5, 7, 12 and 53
    notes are the best possible closures of the circle of fifths for their size.
    This is the same law [CYCLES-001](findings/CYCLES_001.md) found in ancient
    calendars, so the scales recur because careful counting finds them, not
    because one culture handed them to another.
  - The one attested counter-case, a 17-note gamut, fails the test for a clear
    reason.
- **Built:**
  - Three new Laboratory instruments: an Antikythera crank, a spiral of fifths
    you can hear, and a Chladni plate.
  - Two new Observatory pages: the Frontier, a map of what we do not know yet;
    and the Bestiary.
  - Three rerunnable tools.
- **Honest limits:** 62 of 121 subjects are still written from general
  knowledge and not yet checked against sources. Everything on that queue is
  listed on the Frontier page.

## 1. What was recovered

The originals in Dropbox were read and **not changed**. Each import records
the source file's Dropbox content hash, so a later reader can confirm the
import came from the same bytes.

| Archive | What came in | Where it lives |
|---|---|---|
| AT Checkpoint 002, Pass 4 (`/agentic/OMNIS/AT_Checkpoint_002/`, 4 parts) | 39 records (22 new to the Atlas, 17 updated), 103 claims each with its own verification level, 5 disputes, the unresolved list, the Pass 5 frontier and the bibliography | `kb/sources/at_cp002.json`, merged into `kb/omnis_kb.json` by `tools/import_at.py` |
| Creature Atlas audit 002 (`/agentic/OMNIS/Creature_Audit_002/`) | 103 graded creatures and 48 proposed corrections | `kb/sources/creature_audit_002.json`, by `tools/import_creatures.py`; shown in `observatory/bestiary.html` |

**How corrections were handled.** When the checkpoint revised an older Atlas
claim, the old claim was kept on the node under `superseded_claims` with
`superseded_by: "AT-CP002"`. Nothing was overwritten: all 21 replaced claims
are still there, and the Atlas lists them under "earlier claims, superseded
by AT-CP002". One record changed lane: the checkpoint classes Polynesian
wayfinding as "traditionally claimed; experimentally demonstrated", a living
practice held by navigators, so it now sits in the tradition lane.

**Verification levels at a glance.**
- AT records: V2 3, V3 32, V4 4.
- AT claims: V0 5, V1 8, V2 26, V3 47, V4 13, V5 4.
- Creatures: V0 3, V1 5, V2 19, V3 51, V4 23, V5 2.

The audit holds grades and corrections only. Culture, region and descriptions
stay in the Creature Atlas records, which this register does not reproduce.

## 2. What was discovered

**HARMONY-001**, in full in [findings/HARMONY_001.md](findings/HARMONY_001.md):

| Notes | Best of its size | Miss, cents |
|---:|---|---:|
| 5 | yes | −90.2 |
| 7 | yes | +113.7 |
| 12 | yes | +23.5 |
| 17 | **no** | −66.8 |
| 53 | yes | +3.6 |

**The frontier engine** (`tools/frontier.py`) reads the graph and finds
where it is thin:

- **Realm pairs with no thread between them.** There were 20; adding the
  SONUS bridges brought it to 14. Still open:
  - BIOS with GNOSIS, ARCANA, SEMIOSIS and SONUS;
  - PSYCHE with COSMOS, SONUS and NUMERUS;
  - LIMEN with COSMOS, ANOMALIS, CHRONOS, SONUS and NUMERUS;
  - ARCANA with COSMOS;
  - SEMIOSIS with SONUS.
- **Leads.** These are subjects that already share neighbours but have no
  thread. The strongest:
  - The Antikythera mechanism and the convergent-calendar finding. Checked
    and now joined: the gearing is literally the convergent arithmetic.
  - The Wari khipus and the "weavers of fate" myths: cord records beside
    spun-thread destinies. Promising, unchecked.
  - Newtonian chymistry and the Emerald Tablet. Known history (Newton
    translated the Tablet), so it needs a lineage thread with a source.
  - The Chinese 19-year *zhang* and the Greek 8-year *octaeteris*. They are
    parallels, not lineage: CYCLES-001 says why.

**Bridges added this expedition.** Each is in a stated lane:

| Thread | Lane |
|---|---|
| convergent scales ↔ convergent calendars | evidence (same computation) |
| convergent scales ↔ harmony of the spheres | interpretation |
| Antikythera ↔ convergent calendars | evidence |
| Pythagoras's hammers ↔ convergent scales | interpretation |
| Pythagoras's hammers ↔ harmony of the spheres | tradition |
| Jing Fang's "watching the ethers" ↔ convergent scales | interpretation |
| watching the ethers ↔ Chinese *zhang* | tradition |

There are also 5 creative "inspires" threads from the checkpoint records to
house works (Great Work, Grand Cosmic Loom, DRP, Loom and Forge). These are
**speculation by rule**.

## 3. What was built

Open `observatory/index.html`. Everything works offline from `kb.js`.

| Instrument | What it does | Lanes shown |
|---|---|---|
| **Antikythera crank** (Laboratory) | Turn days 0 to 6,940 (one Metonic cycle). It shows: the front zodiac with Sun and Moon, the Moon's speed-up (anomaly) and its phase; the back Metonic (235 cells) and Saros (223) spirals with possible eclipses computed from mean elements; and the games, exeligmos and Callippic dials | Surviving structure is evidence; the planetary display is marked hypothetical; eclipse marks are computed |
| **Spiral of fifths** (Laboratory) | Stack 1–60 fifths and watch the spiral nearly close; "Hear the gap" plays the comma | Computed; historical rows marked unchecked |
| **Chladni plate** (Laboratory) | 9,000 grains settle on the nodal lines of an idealised square plate; choose the modes and how they mix | Evidence (sand marks nodes), model (textbook approximation), speculation (sacred geometry claims) kept separate |
| **Frontier** (`frontier.html`) | Realm-pair matrix (select a cell to see its threads), leads, open questions by realm, the verification queue, and AT disputes and Pass 5 | All computed from the graph |
| **Bestiary** (`bestiary.html`) | All 103 audited creatures, filterable by level and grade, with corrections and Atlas links | The grade is about sources, not existence; cryptids are marked "reports only" |
| **Atlas claim grades** (`index.html`) | Each claim now shows its ID, verification level, verdict and note; superseded claims are listed under "Earlier claims" | As recorded |

Tools: `tools/tuning.py`, `tools/frontier.py`, `tools/import_at.py`, and
`tools/import_creatures.py`. There are 32 tests, all passing, which fix
HARMONY-001, the frontier's determinism, and the import counts and
idempotence.

## 4. Answers to the directive's open questions

**Can the house works inspire complementary experiences without losing their
identity?** Yes. The Atlas already has a pattern for this:

- Each work is a `house` node, always in the speculation lane, joined to real
  subjects only by "inspires" threads. Those threads are speculation by rule,
  and the validator refuses anything else.
- A house work can therefore draw on HARMONY-001 without HARMONY-001 ever
  citing it.

Proposed pairings (none built yet, so each keeps its own voice):

- **CADENCE / CHOIR** with the Spiral of fifths: a performance mode that lets
  the comma be heard as a compositional choice.
- **HERMETIC** with the Emerald Tablet, Newton and chymistry lead, kept as a
  separate reading room.
- **Codex Sophia / Syzygy** with the paired-concepts edges (contests,
  parallel), as a way to walk a dispute from both sides.
- **Lux Ordo / Atlantis Prime** stay fully in the speculation lane. They are
  worlds, and the Atlas links to them but never from them as evidence.

**Divine Atlas and Infinite Bestiary.** The Bestiary page is the first step.
The next is to join each creature to its culture and region from the Creature
Atlas records, which the audit files do not carry. That pass needs those records
opened, not general knowledge.

## 5. Limits of this expedition

- **62 subjects unchecked** (the PR said 60 of 96; two of this expedition's
  three new nodes, the hammers and the ethers, are also unchecked; the third,
  `convergent-scales`, is computed). The verification queue on the Frontier
  page lists them.
- The three new nodes were written from general knowledge. HARMONY-001's
  arithmetic is verified by tests; its historical attributions are not.
- The Antikythera eclipse marks come from modern mean elements. They show the
  logic of the Saros dial, not the inscriptions on the fragments.
- The Chladni model is the textbook idealised plate, not a free-plate
  solution. The page says so.
- Nothing in `foundation/` (OMNIS Engineering) was touched or cited.

## 6. Proposed next passes

1. **Verification pass.** Open sources for the 62 unchecked subjects, starting
   with the realms that carry the most open questions (see the Frontier).
2. **Creature geography.** Join culture and region from the Creature Atlas
   records and draw the Bestiary on a map.
3. **Close the empty realm pairs.** The 14 open pairs are the best map of
   what to read next. PSYCHE–SONUS (music and trance) and LIMEN–CHRONOS
   (thresholds and calendars: liminal days such as the Maya Wayeb, the five
   nameless days) look richest.
4. **AT Pass 5.** Follow the checkpoint's own frontier list. Ulfberht
   provenance and the Antikythera epoch dispute are both shown on the Frontier.
