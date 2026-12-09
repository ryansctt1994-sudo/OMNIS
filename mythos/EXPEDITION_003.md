# OMNIS Mythos · Grand Expedition 003 · The Observatory of Mysteries

9 December 2026 · continues [Expedition 002](EXPEDITION_002.md) and
[VP-001](findings/VERIFICATION_001.md) on the same branch (PR #16)

## The short version

The verification pass left four disputes open and one question barely
published. This expedition does not try to settle them by argument. It turns
each one into an instrument where you can change the variables, see what each
explanation needs in order to be true, and see what would decide it. The
verdict seat in each one stays empty, by design.

- **Built:**
  - [`observatory/mysteries.html`](observatory/mysteries.html), with five investigations.
  - Two new Laboratory tabs: synchronization and Turing patterns.
  - Two rerunnable tools: [`tools/mysteries.py`](tools/mysteries.py) and [`tools/unknown_script.py`](tools/unknown_script.py).
- **Found:** five computed results, each now a node in the Atlas:
  - The Nebra arcs cannot date the disc.
  - ʻOumuamua's water fails on gas, not on energy.
  - The Voynich script's predictability belongs to the script itself.
  - A translation test separates periodic patterns from quasiperiodic ones.
  - An even ladder of resonances needs one long dimension.
- **Corrected:** the girih summary, in the steward's wording. The old text is kept on the node.
- **Honest limits:** these are models, not field measurements.
  - Nothing here classifies the Darb-i Imam or dates the Nebra disc.
  - Nothing here says what the Voynich manuscript means or whether the Hypogeum was tuned.
  - What they do show is what any answer has to meet.

The frame for this expedition was SOPHIA and LOGOS together: wisdom keeps the
question open and reason does the measuring. In practice that meant three things:
- every possibility gets a fair statement and its sources;
- every instrument shows its arithmetic;
- no tab announces a winner.

## 1. The girih correction

The node's summary said that Islamic craftsmen "built near-perfect
quasicrystalline patterns five centuries before Penrose". That is Lu and
Steinhardt's reading stated as fact. VP-001 found Makovicky's published
criticism, which argues the pattern is periodic. The summary now reads, in the
steward's words:

> Medieval Islamic girih ornament demonstrates sophisticated geometric
> construction. The Darb-i Imam pattern has been interpreted as exhibiting
> quasicrystalline order, although published criticism proposes a periodic
> construction. Its precise mathematical classification remains disputed.

One claim had the same problem: an interpretation sitting in the evidence lane.
It is now split into two claims:
- **evidence:** the shrine carries girih ornament built from a small set of tiles at two scales;
- **interpretation, disputed:** Lu and Steinhardt read it as quasicrystalline.

The old title, summary and claim stay on the node under `superseded_title`,
`superseded_summary` and `superseded_claims`, marked `EXPEDITION-003`.
Nothing was deleted.

## 2. The five investigations

Each tab has four parts:
- an instrument;
- **the possibilities**, each with its lane and source;
- **what would decide it**;
- an empty seat for the verdict.

### The geometry mystery (girih): periodic or quasiperiodic?

- **Instrument:** shift a copy of the pattern over itself and count how many vertices land on a vertex.
  - A periodic pattern lands exactly (100%) at one period.
  - A quasiperiodic pattern comes close everywhere and lands exactly nowhere.
  - A Penrose tiling's best shift up to 8 units matched **79.4%**.
  - A lattice of decagonal discs, Makovicky's kind of construction, matched **100%**.
- **Result:** the test separates the two models cleanly.
- **Open:** it has not been run on the shrine. That needs a vertex survey of the actual Darb-i Imam spandrel. That survey, not more argument, is what would decide it.

### The interstellar mystery: what pushed ʻOumuamua?

- **Instrument:** an energy budget and a gas budget for each explanation: water ice, CO, nitrogen ice, trapped hydrogen and a light sail.
- **Results:**
  - For a body lit on its broad face, **only the thinnest axis enters the energy check**. The two long axes cancel.
  - At 500 kg/m³, sunlight could drive water if the body were under about 107 m thick. So energy is not what rules water out.
  - The gas is: a 240 × 40 × 40 m water-driven body would shed about 4.1 × 10²⁵ molecules a second. That is **103 times** the 4 × 10²³ limit (Sekanina 2019).
  - Nitrogen (Jackson and Desch 2021) and trapped hydrogen (Bergner and Seligman 2023) pass both checks, because neither gas would have been seen.
  - A sail needs about 0.54 m² per kg (Bialy and Loeb 2018, speculation lane).
- **New context:** 3I/ATLAS, the third interstellar object (2025), is an ordinary active comet. That raises the question of whether ʻOumuamua was unusual or simply the first of its kind seen.
- **Caveat:** the latent heats and outflow speeds are order-of-magnitude values.

### The ancient sky: can the sky date the Nebra disc?

- **Instrument:** the solstice horizon span at any latitude, year and horizon height, using Laskar's obliquity series. The gold arcs drawn from it are compared with the disc's 82° arcs.
- **Results:**
  - At the find site (51.28° N) the span is 80.70° in 1600 BCE and 80.27° in 600 BCE. The disputed redate moves the arcs by **0.44°**.
  - The site itself misses 82° by **1.3°**, three times the date effect.
  - Horizon height barely matters: 80.66° to 80.88° between 0° and 2°.
  - 82° fits latitude 51.88° N.
- **Conclusion:** the arcs encode latitude, roughly, not date. The Early Bronze Age against Iron Age dispute (Pernicka et al. 2020; Gebhard and Krause 2020) has to be settled by the archaeology.

### The unknown script: Unknown Language Laboratory

- **Instrument:** the Zandbergen-Landini transliteration (sha256 `bf5b6d4a…fafc`, 38,219 words) measured against Latin, Italian and English. Each text is cut to 30,000 words. There is also a paste box that measures any text you give it.

| Text | h2 (bits) | Zipf | Rigidity | Repeats / 1000 | Hapax share |
|---|---:|---:|---:|---:|---:|
| Voynich (EVA letters) | 2.20 | −1.01 | 0.79 | 8.1 | 0.72 |
| Voynich (glyphs merged) | 2.43 | −1.01 | 0.76 | 8.1 | 0.72 |
| Voynich, Currier A | 2.20 | −0.97 | 0.79 | 8.1 | 0.73 |
| Voynich, Currier B | 2.03 | −1.06 | 0.81 | 8.2 | 0.70 |
| Latin (Caesar) | 3.31 | −0.82 | 0.69 | 0.0 | 0.61 |
| Italian (Dante) | 3.11 | −1.04 | 0.56 | 0.5 | 0.63 |
| English (Upanishads) | 3.26 | −1.03 | 0.62 | 0.8 | 0.48 |

- **Results:**
  - The next character is about a bit more predictable than in any of the three languages.
  - Merging the likely multi-stroke glyphs (ch, sh, cth, iin and so on) closes only a fifth of that gap. So the low entropy is a property of the writing, not an artefact of the EVA alphabet.
  - Word frequencies follow Zipf's law like language.
  - But characters keep more rigidly to their place in the word, and words repeat back to back about ten times as often.
  - Hand B is the more predictable of the two hands.
- **Conclusion:** this decides nothing between language, cipher and meaningless text. It sets the numbers any proposal must reproduce.
- **Next test:** does a 15th-century verbose cipher give h2 near 2.2 and the repeat rate? Only derived statistics and a 40-word excerpt are stored here. The transliteration stays at its source.

### The acoustic temple: was the Hypogeum tuned?

- **Instrument:** the resonances of a box room, a long tube or a Helmholtz chamber up to 500 Hz. It marks the 110–114 Hz band and can play the mode nearest 110 Hz.
- **Result:** a box gives crowded, uneven modes, with the spacing varying by about 65%. A tube gives an even ladder.
- **Conclusion:** if the Hypogeum's peaks really are evenly spaced, as Wolfe, Swanson and Till (2020) report, one long dimension or one coupled passage dominates the sound.
- **Open:**
  - Whether that was intended is a separate question, which the model cannot answer.
  - The 110 Hz claim itself is still V1: weakly published and not read this pass.

## 3. The Hidden Geometry of Nature laboratory

There are two new tabs in [`observatory/lab.html`](observatory/lab.html):

- **Falling into step:** 200 Kuramoto oscillators with a Lorentzian spread of natural speeds.
  - Below the coupling threshold K = 2 × spread they stay scattered.
  - Above it the measured togetherness follows the theory √(1 − K꜀/K). At K = 1.6 the run gives 0.6 to 0.7 against a predicted 0.61.
- **Turing patterns:** Gray-Scott reaction-diffusion with five presets:
  - dividing spots;
  - a maze of stripes;
  - coral;
  - leopard spots;
  - waves.

  Click the dish to add a drop.

The lab now covers:
- symmetry: Chladni and form constants;
- growth: golden angle;
- number: fifths and cycles;
- synchronization;
- morphogenesis;
- nonperiodic order: the girih tab, linked from the lab footer.

Fractals are the obvious next tab.

## 4. The knowledge base

The KB now has **128 nodes and 201 edges**, up from 121 and 186. All additions are marked `EXPEDITION-003` and applied by the idempotent [`tools/apply_expedition_003.py`](tools/apply_expedition_003.py) from [`kb/sources/expedition_003.py`](kb/sources/expedition_003.py).

- **New nodes:**
  - the project `observatory-of-mysteries`;
  - four computed hypotheses, all in the interpretation lane with evidence-lane arithmetic: `voynich-statistics`, `nebra-latitude`, `oumuamua-budget`, `chamber-modes` (the fifth result, the girih test, is a claim on `girih`);
  - two subjects: `kuramoto-sync` and `turing-morphogenesis`.
- **ʻOumuamua** gained five claims:
  - Micheli 2018;
  - Jackson and Desch 2021;
  - Sekanina 2019;
  - Bialy and Loeb 2018 (speculation);
  - 3I/ATLAS 2025.

  Each is located in OpenAlex (V2).
- **Edges:** 15 new edges. Each mystery finding explains or contests its subject. Each tab is an instance of the Observatory. Parallels link girih with the hat monotile and chamber modes with Chladni.
- **Fix:** VP-001's tool addressed claims by position. It now skips a claim that a later record has superseded, and it no longer rewrites its own frozen record file.

## 5. LUX ORDO OS, alongside

LUX ORDO OS stays on its own branch (`claude/lux-ordo-os-v1.0.0`) with its own history. Nothing was merged. It was read as a complementary world, and one idea crossed over, in the speculation lane, as an `inspires` edge:

- **The Empty Throne as a design rule.** Each investigation keeps an empty seat for the verdict, drawn from the house symbol, until evidence fills it.

The Oraculum's practice of framing every answer by its register runs parallel to the Atlas's four lanes. That parallel is noted here, not imported.

## 6. The verification queue

24 nodes still rest on sources not yet read (V0 or V1). The Frontier page lists them. This expedition read what it needed as it went:
- it located eight new sources in OpenAlex;
- it re-used VP-001's readings for girih, Nebra and the Hypogeum.

The 110 Hz Hypogeum claim and Micheli's acceleration figure are the next two sources worth opening, because two instruments now lean on them.

## 7. Checks

- `python3 mythos/tools/validate_kb.py`: OK, 128 nodes, 201 edges.
- `python3 -m unittest mythos/tools/test_mythos.py`: 48 tests pass. 11 are new, including tests that:
  - recompute each mystery result;
  - check the girih wording and that the old wording is kept;
  - check that no quasicrystal claim sits in the evidence lane.
- `python3 mythos/tools/build_observatory.py --check`: up to date.
- Rendered in Chromium at desktop and phone widths, with no console errors and no horizontal overflow:
  - all five Mysteries tabs;
  - both new lab tabs;
  - the girih node in the Atlas.

## 8. What comes next

- A vertex survey of the Darb-i Imam spandrel, run through the translation test.
- A verbose-cipher generator for the Unknown Language Laboratory.
- Open the Hypogeum and Micheli sources.
- A fractal tab for the lab, and a mythological cosmologies map (the world tree, the cosmic egg, the churning) on the Atlas.
