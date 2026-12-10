# L1 — Preregistration 001

**Date:** 2026-12-10 · **Consolidation 004, track D** · **Status:** DRAFT for steward review. Not frozen.
**Resolves nothing yet.** It turns CX-13 from "not decidable" into a test that can be run.
**Analysis code:** `tools/l1_test.py` (written before any figure is coded; tested in `tools/test_mythos.py`).

## 1. The hypothesis, exactly as registered

From the Loom Registry v0.1 (S08, 14 Aug 2026), unchanged:

> **L1:** Feminine symbolism preferentially associated with metaphysical transition functions.
> L1a manifestation · L1b intelligibility · L1c generation · L1d mediation ("feminine preferentially occupies the threshold").

The registry itself says L1 is "not always, not universally, and not proof of one cosmic feminine
entity". This test keeps that scope. A positive result would support a distributional claim about
figures in named traditions and named editions. It would not support genealogy, contact, or a
single feminine principle.

## 2. Why the existing matrix cannot test it

The recount of the function matrix (`kb/sources/divine_matrix.json`) found three problems:

- **No variation** (DM-1): Threshold is moderate or strong for 15 of 15 figures.
- **No denominator** (DM-2): every figure was chosen *because* it is feminine.
- **A counterexample inside** (DM-3): the one masculine row, Logos, scores strong.

Each problem becomes a design rule below: a ceiling guard (§6.2), a balanced frame (§3), and
masculine figures coded under the same rules (§3). Run on the existing matrix, the analysis code
returns **INCONCLUSIVE (non-discriminating coding)**, and a regression test holds it to that.

## 3. Sampling frame

- **Unit:** a figure as attested in a named primary edition. The unit is not "the goddess" in
  general; Sophia in Proverbs 8 and Sophia in the Apocryphon of John are different units.
- **Traditions:** 8. Each must have published editions of primary texts and a standard reference
  work with an index of divine names. Candidates, for the steward to confirm: Vedic, Puranic Hindu,
  Hellenic, Egyptian, Mesopotamian, Norse, Hebrew Bible with Second Temple literature, Sethian Gnostic.
- **Figures:** in each tradition, the **5 feminine and 5 masculine** figures with the most index
  references in the named reference work. Ties are broken alphabetically. Up to 2 ungendered or
  neuter figures (Brahman, the Monad) are added and reported separately.
- **Selection is by attestation, not by function.** No one picks the figures. A selection rule
  that cannot see Threshold cannot load the dice, which the registry's hand-picked list did.
- **Gender** is as coded in the edition's own grammar and iconography. Disputed cases (Ruach,
  Holy Spirit readings) are coded `contested`. They are left out of the primary contrast and
  added back in a sensitivity analysis.

The frame list is produced from the references by the rule, then frozen by hash **before** coding.

## 4. Exemplars: CR1 Pass 2 first

For every figure, three passages, each with edition, translator and locator (CR1 Pass 2):

1. the first passage the edition's index gives for the figure;
2. and 3. two passages drawn at random from all indexed passages, with seed `20261210`.

A figure with fewer than three indexed passages keeps the passages it has. The count is recorded.

## 5. Coding

- **Schema:** CR1 family definitions. These include the observable signals, nearest-neighbour
  distinctions and occupancy anchors 0 (absent), 1 (weak), 2 (moderate) and 3 (strong). Threshold
  is the primary family. CR1's rule applies: *a threshold location alone does not establish a
  mediating function.*
- **Secondary split of Threshold** into the GOD / LOGOS Canon's four mediations: causal,
  epistemic, relational and ontological. These map roughly to L1c, L1b, L1d and L1a.
- **Blinding:** a third party masks names, epithets and gendered pronouns. Where a language or
  translation makes gender impossible to hide, the passage is flagged `unmaskable`. After each
  figure the coders record whether they recognised it. Recognised and unmaskable passages are
  removed in a sensitivity analysis.
- **Coders:** two, coding independently. At least one must be human. Under the federation schema
  (v2.0), "no AI agreement counts as evidence". If an AI coder is used, it is a different model
  from the one that drafted this document, it is not told the hypothesis, and the result's grade
  is capped at V3.
- **Calibration:** both coders first code 10 figures from outside the frame.
  **Krippendorff's alpha (ordinal) of at least 0.667** on Threshold is required before the sample
  is coded. If it fails, the schema is repaired and calibration is repeated. Disagreements in the
  sample are settled by discussion, and both original codes are kept.

## 6. Analysis (fixed now; implemented in `tools/l1_test.py`)

### 6.1 Primary test
The statistic is the mean over traditions of (mean feminine Threshold score − mean masculine
Threshold score), with each tradition weighted equally. It is tested by a **stratified permutation
test**: gender labels are shuffled only *within* each tradition, 10,000 permutations, one-sided
(L1 predicts feminine > masculine), α = 0.05. A 95% bootstrap interval is taken within tradition
and gender.

Why within tradition: a tradition that scores everything high on Threshold (Gnostic emanation
systems, say) must not make its goddesses look like evidence for L1 just because there are many
of them.

### 6.2 Decision rules, applied in this order

| # | Condition | Verdict |
|---|---|---|
| 1 | Coder alpha below 0.667 | **INCONCLUSIVE**: the coding is unreliable; the test is not read |
| 2 | More than 90% of figures at moderate or above | **INCONCLUSIVE**: non-discriminating coding (the DM-1 failure). This is never counted as support |
| 3 | p < 0.05 and interval lower bound > 0 | **SUPPORTED** (narrow claim, §1) |
| 4 | Interval upper bound < 0.5 points | **NOT SUPPORTED**: any feminine preference is smaller than the smallest effect of interest |
| 5 | Otherwise | **UNDETERMINED**: more figures needed; no claim either way |

Rule 4 is how L1 can fail. An interval lying wholly below zero favours masculine figures and is
reported as evidence against L1d.

**Smallest effect of interest:** 0.5 points on the 0–3 scale, the difference between "moderate
for half the figures" and "moderate for all of them".

### 6.3 Secondary analyses (reported, not used for the verdict)
- The same test on binary presence (score of 2 or more vs 1 or less).
- Each of the four mediations, with Holm correction across L1a–L1d.
- Including `contested` figures as feminine, then as masculine.
- Excluding recognised and unmaskable passages.
- Ungendered figures, described only.
- Leave-one-tradition-out: does a SUPPORTED verdict survive dropping any one tradition?

## 7. Sample size

Simulated with `python3 tools/l1_test.py --power`: 400 data sets per cell, ordinal scores from a
logistic model, and feminine scores shifted on the latent scale.

| Traditions × figures per gender | False positives (no effect) | Power at 0.41 points | Power at 0.61 points |
|---|---|---|---|
| 4 × 3 | 0.01 | 0.21 | 0.38 |
| 6 × 4 | 0.07 | 0.37 | 0.65 |
| 8 × 4 | 0.07 | 0.47 | 0.79 |
| **8 × 5** | **0.04** | **0.58** | **0.87** |
| 10 × 5 | 0.04 | 0.66 | 0.93 |

The design uses **8 × 5 = 80 gendered figures** (240 passages). At the smallest effect of interest
that gives about 0.85 power. A one-off 0.10 false-positive rate in an early 200-simulation run was
rechecked at 1,000 simulations (0.047 and 0.039 with two seeds) and is sampling noise. Effects
under 0.4 points are not reliably detectable at this size. If such an effect is present, rule 5
(UNDETERMINED) is the expected outcome, not rule 4.

## 8. What this protects against

| Risk | Guard |
|---|---|
| Choosing figures that already fit | Selection by index attestation (§3) |
| Coding what one hopes to see | Masked passages, a recognition check, coders not told L1 (§5) |
| A scale on which everything is a threshold | Ceiling rule 2 (§6.2), ported from DM-1 |
| One tradition carrying the result | Within-tradition permutation; leave-one-tradition-out (§6.1, §6.3) |
| Agreement passed off as evidence | Alpha gate; human coder; V3 cap for AI coders (§5) |
| Moving the goalposts | Analysis code written first; frame and this text frozen by hash before coding (§9) |
| Reading "not significant" as "false" | Rule 4 needs an interval below the smallest effect of interest; otherwise UNDETERMINED |

## 9. Freezing and deviations

On the steward's approval, this file and `tools/l1_test.py` are frozen by SHA-256 in
`CONSOLIDATION_004.md`. Any later change is appended below with a date and a reason. Nothing above
is edited.

### Deviations
*(none)*
