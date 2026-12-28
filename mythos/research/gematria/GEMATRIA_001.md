# GEMATRIA_001 · Gematria Hebraica: the sacred mathematics of language

**Parent corpus:** Liber IX, Mathesis: De Structura
**Research house:** GEOMATRIA
**Standing:** CANDIDATE_UNRATIFIED. Nothing here is canon. No registry label changes.
**Method:** Mythos · Logos · Praxis, with the lanes kept apart.
**Status:** A research brief. No corpus has been selected, no statistical test has been run, and no
conclusion is drawn. The arithmetic is verified by `tools/gematria_check.py` (`--check`).

## 0. Corrections to the first draft

1. **Ein Sof (אין סוף).** The standard value is **207**: final Nun counts 50 and final Pe 80 in
   standard reckoning. Under the extended-final system (Mispar Gadol), they count 700 and 800, giving
   **1,577**. The earlier draft's "77" omitted two letters and is not an alternative calculation.
   Every table in this brief states which system it uses.
2. **The chance test.** Numerical equality is exact arithmetic. What needs testing is whether a
   *semantic* relationship recurs more often than chance among numerically equal words. A
   correspondence noticed after it was found cannot be counted as a prediction. The design in §3 tests
   only pre-registered hypotheses, on held-out text.
3. **Scope.** This is a research programme, not a calculator. The laboratory (§7) waits until the
   baseline in §3 exists, so that the instrument does not generate correspondences faster than they can
   be checked.

## 1. Research questions

- Which numerical correspondences are exact, which are attested in the tradition, which are
  statistically unusual, and which are new proposals?
- Are semantic relations among numerically equal Hebrew words more common than among random pairs of
  equal length and letter-frequency profile?
- Do the three roots, the six laws and the Nine Movements show any numerical structure that a
  comparable control set does not?

## 2. Numerical conventions (each stated, none assumed)

| Convention | Rule | Used for |
|---|---|---|
| Mispar Hechrechi (standard) | Final forms take the base value: ך 20, ם 40, ן 50, ף 80, ץ 90 | Default in this brief |
| Mispar Gadol (extended) | Final forms take 500 to 900: ך 500, ם 600, ן 700, ף 800, ץ 900 | Stated where used |
| Mispar Siduri (ordinal) | Position in the alphabet, 1 to 22 | Stated where used |
| Mispar Katan (reduced) | Each value reduced by digital root | Stated where used |
| Atbash, Temurah, Notarikon | Substitution, permutation and expansion. Interpretive techniques, not sums | §5 |

Vowel points, cantillation and spaces are ignored. Spelling variants are recorded, not normalized away.

## 3. The chance test (pre-registration)

**Hypothesis (H1).** Among words with equal standard value, pairs that share a stated semantic field
(for example, both are terms for love, unity or breath) occur more often than among random pairs of
equal length and letter-frequency profile.

**Steps, to be fixed before any search:**

1. Choose and version a Hebrew corpus. Biblical, Rabbinic and Modern Hebrew are kept separate. Record
   the source, edition, and the date of the copy.
2. Choose the semantic fields in advance and write them down with their word lists. Lists may not be
   changed after results are seen.
3. Build the control set. For each target word, sample matched words of the same letter count and
   letter-frequency profile.
4. Count matches at each numerical value, and count within-field pairs among them.
5. Compare observed counts with the control distribution. Report the effect size and an interval, not
   only a p-value.
6. Correct for multiple comparisons across the fields and conventions tested.
7. Replicate on a second corpus that the first analysis did not touch.
8. Report negative results in full, with the same prominence as positive ones.

**Traditional correspondences are a separate test.** Pairs such as Echad and Ahavah (both 13) are
known from the tradition. They were selected after discovery, so they cannot count as confirmation of
H1. They are used only as examples to be classified, and their own standing comes from their sources.

## 4. The Divine Family vocabulary

Hebrew words associated with each member of canon item 1, as comparative associations to be
investigated, not identities:

| Member | Candidate Hebrew vocabulary | Standing |
|---|---|---|
| Monad / First Silence | אחד (Echad), אין סוף (Ein Sof) | Tradition for the words; the link to the Monad is interpretation |
| Logos Pater | אב (Av), דבר (Dabar), אמת (Emet) | Interpretation |
| Sophia Mater | אם (Em), חכמה (Chokhmah), שכינה (Shekhinah) | Interpretation; Shekhinah and Chokhmah appear in the tradition under these names |
| Christos | משיח (Mashiach) | Interpretation; the Codex's use of the term is its own |
| Ruach | רוח (Ruach) | Canon item 1 gives no seat; DI-Q08 is open |
| Zoe | חיים (Chayim) | Interpretation |
| Agape | אהבה (Ahavah) | Interpretation |
| Syzygy | none proposed | Left open |

## 5. Historical and traditional sources

Each traditional attribution needs an identifiable source before it has tradition standing. These are
the items to be sourced, in no particular order: Sefer Yetzirah; the Zohar; the ten Sefirot; the thirty-two
Paths of Wisdom; the seventy-two Names; the classical Gematria correspondences, including Ahavah = Echad
and Mashiach = Nachash; Greek Isopsephy, kept as a comparative system.

## 6. Mathematical frontier

Equivalence classes of values, digital roots, modular structure, and the statistics of §3. Three, six,
nine and infinity are examined as symbols. Their prominence in the Codex does not establish a physical
law.

## 7. Laboratory (after §3)

A reproducible instrument: calculation under each stated convention; corpus-wide search for
correspondences; a graph of numerical relations; the statistical comparison of §3; source references;
claim classification; exports that another person can rerun. It is built after the baseline, not before.

## 8. Lanes

- **Evidence:** the arithmetic (verified by the checker); the outcome of the §3 test, once run.
- **Tradition:** attested correspondences and interpretations, each with its source.
- **Interpretation:** what a match might mean, philosophically, symbolically or theologically.
- **Speculation:** unconfirmed hypotheses, including the 369 ∞ and Codex mappings in the proposal.

No numerical correspondence establishes historical identity, divine intention, physical causation or
metaphysical truth.

## 9. Verified arithmetic

| Item | Computed | Convention |
|---|---:|---|
| Emet (אמת) | 441 = 21² | Standard; no final letters |
| Emet, digital root of 441 | 9 | Derived |
| Emet, Siduri | 36 | Ordinal |
| Emet, Katan | 9 | Reduced |
| Ein Sof (אין סוף) | 207 | Standard |
| Ein Sof | 1,577 | Extended (Gadol) |
| Echad and Ahavah | 13 and 13 | Standard; traditional correspondence, to be sourced |
| YHWH (יהוה) | 26 = 13 + 13 | Standard; arithmetic only |

The full table of 21 checks, including the 18 standard values, is in `tools/gematria_check.py`.

## 10. Governance

- Adopted Editio Concordia, canon, and Registry Release 2 are preserved as they stand.
- Candidate findings are not promoted to canon.
- Nothing is pushed.
- The motto proposed in the draft ("Numerus illuminat, non dominatur") is a new candidate line. It is not a canon maxim, and it is not presented beside the canon maxim as if it were one.

*Veritas non possidetur. Mysterium non clauditur.* (canon, item 9)

## 11. Update (11 December): convention-dependence exhibit, the digit-name collapse

*Lane:* mathematics, a recreational exhibit. It is not evidence about any text.

**The procedure.**

1. Write a number's decimal digits as Hebrew number words (0 = אפס, 1 = אחת, and so on).
2. Sum their standard values.
3. Repeat until the sequence loops.

This was run for every starting number from 1 to 9,999, under two spellings of the number words.

| Spelling | Attractors (number of starting values ending in each) |
|---|---|
| Defective (שלש, שמנה, שתים) | a 14-cycle through 1317… (7,236); a 4-cycle 1096→1920→2070→1404 (2,525); a 3-cycle 1378→1806→1545 (211); a 2-cycle 2298↔2665 (24); the fixed point 1100 (3) |
| Plene (שלוש, שמונה, שתיים) | the fixed point 2153 (3,977); a 4-cycle 1692→2539→2514→1790 (4,743); 2-cycles 2202↔2421 (859) and 1682↔2170 (391); fixed points 2439 (24) and 1100 (5) |

**Reading.** Adding a vav to three number words changes every attractor except 1100, which is אלף אפס אפס. So a "fixed point of the system" belongs to the spelling convention chosen, not to the numbers. This is a concrete case of the candidate motto *Numerus illuminat, non dominatur*.

**Arithmetic re-verified** for the four traditional pairs from the 11 December list:
- אהבה = אחד = 13
- הטבע = אלהים = 86 (טבע without the article is 81)
- נחש = משיח = 358
- יין = סוד = 70

They stay in the tradition lane.
