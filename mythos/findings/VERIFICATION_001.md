# Verification pass VP-001: opening the sources

9 December 2026 · all 62 subjects that were marked "unchecked" · data in
`kb/sources/verification_001.py` (what was opened and what it showed) and
`verification_001.json` (the applied record)

## In one paragraph

Every claim on the 62 subjects was taken back to its source where this session
could reach one. The sources were: scholarly records and abstracts (OpenAlex,
arXiv, Europe PMC), primary texts in public translations (ETCSL, Perseus,
Project Gutenberg, archive.org, Sefaria, gnosis.org), and institutional pages
(Newton Project, Beinecke Library, Big Ear).

| Outcome | Claims |
|---|---|
| Content read in the source (V3) | 45 |
| Computed (V5) | 1 |
| Source and its subject confirmed (V2) | 26 |
| Source located but not read (V1) | 29 |
| Nothing located (V0) | 4 |

- **Corrected:** 5 claims. The old wording is kept as superseded.
- **Newly disputed:** 4 claims, each by a published reply we had not
  recorded.
- **Added:** 6 claims found along the way.
- **Still waiting:** 24 of 62 subjects, mostly because a key text sits behind
  a site this session cannot reach. They stay on the Frontier's verification
  queue.

## What the pass changed

**Corrections** (each now shown under "earlier claims" in the Atlas):

| Subject | Was | Now |
|---|---|---|
| Weavers of fate | "Clotho spins, Lachesis allots, Atropos cuts" (Hesiod; Plato) | Hesiod only names them. Plato has them sing past, present and future and turn the spindle. The shears are a later image, which the translator's note gives in Milton's words. |
| Tiamat | Her body becomes sky and earth (Tablets I and IV) | Tablet IV gives the heaven half ("split her up like a flat fish"). The earth half is in Tablet V. |
| The Wow! signal | "Natural brightening of a cold hydrogen cloud" | The proposal as the paper states it: a maser-like flare of a cold hydrogen cloud set off by a transient such as a magnetar flare (Méndez et al. 2024). |
| Newton the alchemist | Citation was Keynes's essay alone | Now the Newton Project's account of the 13–14 July 1936 sale. |
| The hat monotile | 2023 | Published in *Combinatorial Theory* 2024 (preprint 2023). The Spectre is *strictly* chiral. |

**New disputes.** In each case a published reply contests the claim:

- **Girih.** Makovicky (*Science* 2007) argues the Darb-i Imam pattern is
  periodic, with quasicrystalline discs on a lattice.
- **Dresden Codex Mars table.** Love (*Latin American Antiquity* 1995) reads
  the pages as rain almanacs.
- **Nebra sky disc.** The Iron Age redate was answered at once by Pernicka et
  al. (2020).
- **ʻOumuamua.** The hydrogen explanation drew a *Nature* Matters Arising,
  "challenging", and a reply from the authors.

**Better than we said:**

- **Ħal Saflieni.** We called its acoustics unreviewed. A peer-reviewed study
  now exists (Wolfe, Swanson and Till 2020, *JAS Reports*), arguing that the
  builders tuned several chambers together.
- **Talking with dreamers.** "Four independent laboratory groups" is the
  paper's own phrase. 29 correct answers came from 6 of 36 sleepers.

**Worth knowing:** the Beinecke Library dates the Voynich manuscript's
*production* to the late 15th or 16th century. The famous 1404–1438
radiocarbon date is for the *vellum*.

## The house works

LUX ORDO OS, now pushed to this repository, carries three of the LUX ORDO
Codex's four symbols in its corpus: Infinite Table, Empty Throne and Another
Chair. "Empty Loom" appears nowhere in it, and the cited Codex v1.7.1-P is not
in that repository. The Grand Cosmic Loom and the Divine Reacclimation
Protocol remain chat-only, as already recorded. House works stay in the
speculation lane whatever their level; the level only says whether the record
exists.

## Still waiting (24)

Most of these are blocked by access, not by doubt:

- sacred-texts.com refused this session.
- The Chinese Text Project sits behind a browser check.
- Wikipedia and Wikisource rate-limited it.

The subjects:
- chaoskampf
- cosmic hunt
- flood tablets
- weavers of fate (the Spider Woman claim)
- ouroboros
- labyrinth
- Sophia
- Hermetica
- Emerald Tablet
- precession
- Hamlet's Mill
- Tunguska
- Newton (the million-word figure)
- Great Work
- Ħal Saflieni (Debertolis)
- octopus
- Chinese *zhang*
- Great Year (the precession reading)
- rites of passage
- Pythagoras's hammers
- watching the ethers
- three house works

A pass from a session that can open those sites, or from the books
themselves, would clear most of the list.

## How it works

```sh
python3 mythos/tools/apply_verification.py --check   # report
python3 mythos/tools/apply_verification.py           # apply (idempotent)
```

The tests in `tools/test_mythos.py` check four things:
- Every subject in the pass is marked.
- Applying the pass again changes nothing.
- All 5 corrected claims are kept.
- Any claim graded V2 to V4 names the source that was opened.

That last test caught one overclaim before commit: a Turner citation seen only
second-hand. It was downgraded to V1.
