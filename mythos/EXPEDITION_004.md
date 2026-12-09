# OMNIS Mythos · Expedition 004 · Reading the Sources, Testing the Ciphers

9 December 2026 · continues [Expedition 003](EXPEDITION_003.md) on the same branch (PR #16)

## The short version

- **Corrected:** Expedition 003 misread the Hypogeum paper. I read Wolfe, Swanson and Till (2020) in full this time. Their "evenly spaced" peaks are evenly spaced **in ratio**, each step close to a whole tone, not evenly spaced in Hz. The "one long dimension" conclusion was wrong, and the node now says what the paper says. The old text is kept on the node.
- **Found:**
  - The whole-tone spacing is real and unlikely from random peaks. Whether it is design or selection depends on one countable thing: how many peaks the full spectrum holds.
  - No cipher or generating procedure tested reproduces the Voynich statistics all at once. Doubled words together with a rich vocabulary are the sticking point.
- **Built:**
  - [`observatory/cosmologies.html`](observatory/cosmologies.html), a map of 12 traditions against 8 creation motifs. 14 of its 30 passages were read at the source.
  - A fractal coastline tab in the Laboratory.
  - [`tools/cipher_lab.py`](tools/cipher_lab.py).
  - A rebuilt temple tab.
- **Sources opened:**
  - Wolfe et al. 2020 (full text);
  - Micheli et al. 2018 (abstract);
  - Genesis 1, Hesiod, Aristophanes' *Birds*, the Prose Edda, Kalevala Rune I, and Rigveda 10.90, 10.121 and 10.129, each in a named edition.
- **Checks:**
  - 55 tests pass.
  - The KB is valid: 130 nodes and 208 edges.
  - Every page displays at desktop and phone widths with no errors and no horizontal overflow.

## 1. The Hypogeum, read properly

The paper lists nine prominent peaks in the middle level: 37.2, 41.0, 46.1, 50.4, 57.1, 64.3, 72.7, 81.8 and 92.5 Hz.

| Measure | Value |
|---|---|
| Steps in Hz | grow from 3.8 to 10.7 (unevenness 33%) |
| Steps as ratios | 1.09 to 1.13, a whole tone is 1.12 (unevenness 11%) |
| Best equal-ratio ladder | misses by 0.66 Hz RMS |
| Best equal-step ladder | misses by 2.86 Hz RMS |

The peaks form an equal-ratio ladder, a scale. Neither a box room nor a long passage gives that:
- a box room is uneven in both senses;
- a long passage gives harmonics that are equal in Hz, so their ratios shrink (2:1, 3:2, 4:3…).

Expedition 003 had collapsed this distinction. The superseded title, summary and claim stay on `chamber-modes`, marked `EXPEDITION-004`.

**Design or selection?** Random peaks in the band almost never line up this evenly. But "prominent" peaks are chosen by the analyst. So the new chance test scatters k random peaks and picks the seven nearest to an even ladder:

| Candidate peaks k | Chance of a set this even |
|---:|---:|
| 15 | 0.2% |
| 20 | 0.9% |
| 30 | 7% |
| 40 | 18% |

What would decide it is counting the local peaks in the published spectrum between 37 and 93 Hz. With about 20 or fewer, the authors' "unlikely to be coincidental" stands. With 40 or more, selection could explain it.

**About 110 Hz:**
- The paper cites earlier measurements at 70 and 82 Hz.
- It reports no peak at 110 Hz.
- The popular 110–114 Hz claim stays V1 and is now marked on the instrument as a popular claim.

## 2. Can a cipher make Voynich-like text?

[`tools/cipher_lab.py`](tools/cipher_lab.py) turns Caesar's Latin into cipher text seven ways, with 20 random keys each. It measures each result exactly as it measured the Voynich manuscript.

| Procedure | Next letter (bits) | Word length | Rigidity | Repeats ‰ | Used once |
|---|---|---|---|---|---|
| Voynich (target) | 2.20 | 5.0 | 0.79 | 8.1 | 0.72 |
| Verbose (1–3 glyphs per letter) | 2.25–2.56 | 10.6–14.9 | 0.81–0.87 | 0–0.07 | 0.61 |
| Verbose, by position | 2.61–2.90 | 10.9–14.3 | 0.83–0.87 | 0–0.03 | 0.60–0.61 |
| Verbose after merging letters | 1.66–2.30 | 9.2–15.2 | 0.82–0.92 | 0.6–1.2 | 0.54–0.56 |
| Latin without vowels | 3.12 | 3.5 | 0.55 | 1.0 | 0.53 |
| Table and grille (meaningless) | 2.52–2.84 | 4.8–6.2 | 0.63–0.72 | 1.1–2.4 | 0.00 |
| Table, with deliberate doubling | 2.52–2.84 | 4.8–6.2 | 0.63–0.72 | 8.7–10.5 | 0.00 |

- **Verbose ciphers** get the predictability and the rigidity, but only by doubling the word length.
- **Shorter verbose ciphers:** of 135 tried on Latin, Italian and English, 1 reached Voynich-like predictability with Voynich-like word length. It missed the rigidity and the doubled words.
- **Table generators** get the word length, but they reuse a tiny vocabulary. Almost no word occurs once, against 72% in the manuscript. They double words only when built to.

So the hardest pair for any tested procedure is **doubled words plus a rich vocabulary**. This rules out none of the three readings: language, cipher and hoax all remain open. It does name what a successful proposal must reproduce.

## 3. Map of Cosmologies

[`observatory/cosmologies.html`](observatory/cosmologies.html) sets 12 traditions against 8 motifs:
- primordial waters;
- cosmic egg;
- a body becomes the world;
- sky parted from earth;
- world tree;
- earth-diver;
- churning;
- creation by word.

Each mark opens its passage. Filled marks (14) were read in the named edition. Hollow marks (16) are cited and queued.

A few readings worth recording:
- **Rigveda 10.129** *asks* "Was water there, unfathomed depth of water?" and does not answer. It is a question, not a claim.
- **Aristophanes' egg** is a parody of an Orphic cosmogony, not the Orphic text itself.
- **The Pangu and Haudenosaunee accounts** come to us through late or outside writers. The Pangu accounts date from the 3rd century CE; Hewitt wrote the Haudenosaunee account down in 1903.

The comparison panel shows overlap between traditions. It warns against reading the bar instead of the motifs, and it sets out four explanations with lanes and sources:
- inheritance (Witzel 2012, contested);
- contact;
- convergence;
- a psychoanalytic reading (Dundes 1962).

What would decide it is an arbitrary motif that maps as a continuous region in a systematic motif index. Shared sky-above-earth motifs prove little.

## 4. Laboratory: fractal coastline

A coast is drawn with an exact, built-in dimension. Each midpoint is pushed out by a fixed fraction of its segment, to a random side. The dimension is then measured live with shrinking rulers:

| Line | Built-in dimension | Measured |
|---|---:|---:|
| Koch curve | 1.262 (log 4 / log 3) | 1.241 |
| Random coast | 1.05 | 1.06 |
| Random coast | 1.25 | 1.28 |
| Random coast | 1.45 | 1.44 |

The Koch curve's exact value serves as the calibration. Sources: Mandelbrot 1967 (V2) and Eglash 1999 (V1, interpretation). The lane note keeps "as above, so below" in speculation.

## 5. Knowledge base

The KB now has **130 nodes and 208 edges**. All changes are marked `EXPEDITION-004` and applied by [`tools/apply_expedition_004.py`](tools/apply_expedition_004.py) from [`kb/sources/expedition_004.py`](kb/sources/expedition_004.py). The script is idempotent and tested.

- `chamber-modes`: retitled and resummarized, with one claim replaced. All old text is kept. Four claims added.
- `hal-saflieni`: Wolfe's citation of 70 and 82 Hz (V3); Till 2017 (V2).
- `oumuamua`: Micheli 2018 abstract (V3). The authors themselves ruled out radiation pressure and found outgassing viable.
- `voynich-statistics`: four cipher-lab claims.
- New nodes:
  - `cosmologies-map` (project);
  - `fractal-coastline` (subject).
- Seven new edges, including an `inspires` edge from the Empty Throne (speculation).

The queue of nodes resting on unread sources is still 24. This expedition read sources inside nodes that were already above V1, and it queued 16 cosmology passages on the map itself.

## 6. What comes next

- Count the peaks in Wolfe et al.'s Figure 2(a). This one number decides the chance test.
- Open the 16 queued cosmology passages. The Popol Vuh, the Pyramid and Coffin Texts, and Hewitt 1903 come first.
- Test a cipher built to double words (for example, a nomenclator with repeated nulls) against the vocabulary constraint.
- Add a systematic motif index to the cosmology map, so the arbitrary-motif test can be run.
