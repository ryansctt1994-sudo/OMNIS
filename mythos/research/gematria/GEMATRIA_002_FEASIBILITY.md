# GEMATRIA_002: corpus qualification and experimental feasibility (Option B)

*Status:* report for review. The revised preregistration in §9 is **not frozen**, and the confirmatory experiment **has not been run**. No Gematria value has been placed beside a semantic label anywhere in this work.

*Scope:* this answers the steward's Option B instruction of 11 December, §6. Nothing here changes canon, the Editio Concordia, Registry Release 2 or any original source.

*Reproduce:* `python3 -I tools/gematria_feasibility.py <UBSHebrewDic JSON> <OSHB wlc dir>`. Its output is `GEMATRIA_002/feasibility_summary.json`, and the SDBH file hashes are in `GEMATRIA_002/sdbh_manifest.json`.

---

## 1. Verdict

**SDBH qualifies as the independent semantic classification.**

- It is obtainable and machine-readable, under a licence we can work with.
- It maps onto OSHB word positions at 95.1% agreement.
- It classifies 86.5% of Hebrew content stems.

**Power is not the constraint.** Once the experiment covers the whole corpus instead of 44 hand-picked lemmas, about 175,000 eligible equal-value pairs enter the discovery half. The test would detect an enrichment of a few percent.

**The real constraints are three:**

1. **Root identification** (§6). SDBH gives an explicit root for only about a fifth of items. This must be corroborated before the dataset is frozen.
2. **Letter-composition confounding.** Equal-value words share endings and formatives, and those carry meaning. The null model in §7 is built around this.
3. **Dependence between pairs.** Each word sits in many pairs. This is handled by permutation.

No alternative resource is needed (§4).

## 2. SDBH: availability, licensing, provenance

| Point | Finding |
|---|---|
| Source | `github.com/ubsicap/ubs-open-license`, commit `b5ec6936…` (full hash in the manifest), `dictionaries/hebrew/JSON/`, version 0.9.4 (English). |
| Access | Raw files reachable; git clone works. The GitHub API returned 403, which was not retried and was not needed. |
| Licence | **CC BY-SA 4.0** (Hebrew `LICENSE.md`). Copyright line: "© United Bible Societies 2000-2023". |
| What the licence means here | Use and analysis are free with attribution. Any file that carries SDBH meanings or domain labels is Adapted Material: if it is shared, it must carry attribution, a note of changes, and the same licence. |
| Handling adopted | The SDBH JSON and every item table carrying its labels stay out of the repo. They are kept in the session scratchpad and are destined for the steward's Drive/Dropbox research folder. The repo holds only hashes, scripts and aggregate counts. OSHB morphology is CC BY 4.0, which is compatible. |
| Format | One JSON list of 7,943 entries, keyed to Strong's numbers. Entry → base forms → meanings → lexical domains, plus verse-and-word references (`BBBCCCVVVSSWWW`). |
| Classification | 415 lexical domains in a five-level hierarchy (3 / 9 / 50 / 312 / 41). Meanings are mostly assigned at level 3 (5,306) and level 4 (10,373). Contextual domains form a separate axis. |
| Machine-generated content | 0 of 16,645 senses are flagged `AIGenerated` or `HumanCheckRecommended`. |
| Provenance and standing | **Stated by the source:** the UBS copyright span, and the README's claim of covering "around 90% of all words found in the Old Testament". **From general knowledge, not verified in this session:** SDBH is edited by Reinier de Blois for UBS, uses a cognitive, frame-based semantic method, and serves as a translator's reference in UBS tools. It has not been peer-reviewed as a dataset in the way a corpus paper would be. Its value here is that it was classified by people with no interest in Gematria, long before this study. |
| Version risk | Version 0.9.4 is pre-1.0. The commit and file hashes fix exactly what we use. |

## 3. Coverage and mapping quality

The alignment rule was derived empirically:

1. SDBH word number ÷ 2 gives the position in an OSHB per-verse unit list.
2. Pronominal-suffix parts are skipped.
3. One unit is inserted after a preposition carrying a hidden article (`Rd`).
4. SDBH codes are normalised: leading `H0` stripped, trailing letter stripped, and the prefix codes 1119 and 3644 mapped to `b` and `k`.

| Measure | Count | Share |
|---|---|---|
| SDBH references with a Hebrew Strong's code | 288,826 | |
| Agree with OSHB lemma at the mapped position | 274,554 | **95.06%** |
| Disagree: off by +1 / absent / −1 / ±2 or more | 8,177 / 3,774 / 1,275 / 1,046 | 4.94% |
| Hebrew content stems in OSHB (Aramaic excluded) | 295,880 | |
| Stems mapped to at least one SDBH meaning | 255,907 | **86.5%** |
| Stems unmapped (no agreeing reference) | 39,973 | 13.5% |
| Aramaic stems excluded (decision §2) | 4,850 | |
| OSHB Hebrew lemmas with an SDBH Strong's code | 7,615 of 7,962 | 95.6% |

**Exclusion rule.** Only a reference that agrees exactly with the OSHB lemma at the mapped position is used. Every disagreeing reference is dropped; none is repaired by nearest-match. The +1 residue is concentrated. Repairing it is possible, but it would be a judgement made while preparing the data, so it is left out, and the cost in coverage is reported instead.

**Unmapped stems** are mostly very frequent function words and names, which SDBH covers sparsely, plus verses where the two editions divide words differently. A pre-freeze task is to report the unmapped share by part of speech. That check is value-blind.

## 4. Alternatives

None is needed. For the record:

- **BDB and Strong's glosses** (public domain) are unclassified. Turning them into categories would mean building the classification ourselves, which defeats independence.
- **ETCBC/BHSA** has excellent morphology but no semantic domains, and its licence is non-commercial. It is usable only as a second check on segmentation.
- **SDBH's own contextual domains** are a second, independent axis. They are proposed as a sensitivity outcome, not a replacement.

## 5. Morphology: stems, exclusions, segmentation quality

The OSHB annotations are not taken on trust. They are relied on only where the independent SDBH reference agrees with them: the 95% agreement above is in effect a cross-check of the OSHB segmentation, and disagreeing positions are dropped.

**The unit (item)** is a pair of OSHB lemma and stem spelling (consonants only, prefixes and pronominal suffixes removed), counted separately in each half of the corpus.

| Rule | Effect |
|---|---|
| Hebrew only; Aramaic tokens (morph `A…`) excluded | 4,850 stems |
| Stem = the lemma-bearing segment; prefix and pronominal-suffix segments removed | by construction |
| Inflectional endings (plural, feminine, verbal affixes) stay in the stem, because OSHB does not segment them | **this is the main composition confound**, handled in §7 |
| SDBH reference must agree exactly with OSHB | 14,272 references dropped |
| Stem must carry one level-3 domain (§8) | 20,008 occurrences excluded |
| Item with a tied majority domain | 567 (discovery) and 489 (replication) excluded |
| Identical spellings never paired | by construction |
| Same-root pairs never paired | by construction (§6) |
| Anagram pairs (same letter multiset) excluded from the primary test | 9,721 and 5,100 pairs. Equal value is then forced by composition, and metathesis roots are often related in meaning. They are included in a sensitivity analysis. |

## 6. Roots: rule, coverage, overrides

**Rule.** The root comes from SDBH:

- If a derived word's `RelatedLemmas` holds an unpointed form, that form is its root (e.g. חָכָם → חכם, אֱמֶת → אמן).
- An entry whose related lemmas are pointed derivatives, or which has none, is its own root. This is normal for verbs.

SDBH's `Etymologies` field is empty throughout.

**Correction made during this work.** A first pass took the first related lemma as the root even for verbs, where that lemma is a derivative (חיה → חַי). This was caught and fixed before any number was used. All figures here come from the corrected rule.

**Coverage.**

| Root source | Discovery | Replication |
|---|---|---|
| Explicit root from `RelatedLemmas` | 3,244 (21%) | 2,418 (22%) |
| Own lemma (verbs, primitives, **and derived nouns with no link**) | 12,164 | 8,433 |

**Weakness.** In the second row, a derived noun with no link counts as its own root. So two words from one root (say a *miqtal* noun and its verb) can wrongly be treated as cross-root. They would rarely have equal values, because they differ by letters, but it is the main open risk.

**Required before freezing (value-blind):**

1. **Corroborate with Strong's.** Compare each SDBH root against the Strong's derivation chain (HebrewStrong.xml) and report the agreement rate. Where they disagree, SDBH is primary and Strong's is the sensitivity analysis.
2. **Add a guard.** Exclude any pair in which one stem contains the other item's root consonants in order. Report how many pairs this removes.

**The two approved overrides** (as documented analytical overrides; originals preserved):

- **H6304 פְּדוּת.** Strong's gives "from 6929"; SDBH independently links it to **פדה** (H6299). *Independent corroboration obtained.*
- **H2425.** SDBH places it inside the **חיה** entry, together with H2421. *Independent corroboration obtained.*

Under the SDBH root rule, both overrides are now simply what the primary source says. The sensitivity analysis with the original Strong's chains remains in the plan as instructed.

## 7. Proposed primary statistical model

**The question (steward, §4).** Do distinct Biblical Hebrew words of different roots share semantic domain more often when they share a standard Gematria value than matched non-equivalent words?

**Eligible pair.** Two items in the same corpus half, with:

- different spellings;
- different SDBH roots;
- not anagrams;
- the same standard (Mispar Hechrechi) value.

There are M such pairs in each half.

**Statistic.**

- T = the number of eligible equal-value pairs whose two items share a level-3 SDBH domain.
- **Effect size:** R = T / E₀[T], the enrichment ratio.

**Null: stratified label permutation.**

- Semantic domain labels are shuffled among items **within strata**. Items in a stratum share:
  - letter count;
  - OSHB part of speech;
  - for nouns and adjectives, number and gender; for verbs, the binyan;
  - frequency band (quartiles of occurrence count);
  - a formative class: מ-, ת-, ה- or א- initial; ־ה, ־ות, ־ים or ־ית final.
- The Gematria values and the pair structure stay fixed.
- Each permutation recomputes T, and E₀[T] is its mean over 10,000 permutations.

**Why this null.**

- It compares equal-value pairs with words that are **matched** on length, morphology, frequency and the letter patterns that carry meaning, as §4 requires.
- Because whole items are permuted, the dependence of a word appearing in many pairs is built into the null automatically.

**Inference.**

- **Discovery** (Torah + Prophets): one-sided permutation p-value, α = 0.05.
- **Replication** (Writings): the same test, run once and unchanged. A positive finding requires both halves to show p < 0.05 and R > 1.
- **Interval:** a 90% interval for R by cluster bootstrap over roots (2,000 resamples).
- **Negative finding:** with a smallest effect of interest of **R = 1.10** (proposed, for the steward to set), an interval lying entirely inside (0.91, 1.10) is reported as **evidence of no meaningful association**, not merely as "not significant".

**Secondary model (sensitivity only).** A pair-level logistic regression of same-domain on equal-value, with:

- covariates: length difference, shared-letter count, shared formatives, POS match and log frequencies;
- crossed random intercepts for both items.

This is fitted on equal-value pairs plus a value-blind random sample of non-equal pairs, drawn 20 to 1.

**Pre-specified sensitivity analyses:**

1. level-4 domains;
2. SDBH contextual domains;
3. anagram pairs included;
4. root-consonant guard applied;
5. Strong's roots instead of SDBH roots, i.e. the two overrides reverted to the original lexicon;
6. polysemy handled by exclusion instead of majority (§8);
7. only items with explicit roots;
8. the extended (Mispar Gadol) value.

None of these can replace the primary result.

**Exploratory, labelled as such.** The twelve Codex domains are reported as subsets: R and interval for pairs touching each domain's lemmas, Holm-adjusted. Traditional correspondences (Ein Sof, the Divine Family values, 369 and so on) are listed separately as tradition and count toward nothing.

## 8. Polysemy and overlapping categories

**Occurrence-level assignment.** SDBH assigns meanings per occurrence, so each token gets the domain of the meaning SDBH gives it at that place.

**How often this bites:**

- 544 mapped occurrences carry more than one SDBH meaning.
- 20,008 carry meanings in more than one level-3 domain, or a meaning with several domains. These are excluded from the primary test.

*The 16,180 figure given in conversation counted distinct meaning-and-domain-set combinations at every level and is superseded by these two numbers.*

**From tokens to items.** An item's domain is the majority level-3 domain of its occurrences. Ties are excluded (567 and 489 items).

**Sensitivity.** Two alternatives are run:

- keep only items whose occurrences are all in one domain;
- treat an item as multi-labelled, counting a pair as same-domain if any of its domains match. This is a looser outcome, reported separately.

**Not done, by design.** No category is merged, split or relabelled. The SDBH hierarchy is used exactly as published at the hashed commit.

## 9. Power analysis

**Method.** This was computed without crossing values with domains:

- M (equal-value eligible pairs) used spellings and roots only.
- q (the base same-domain rate) used domains and roots only, over random eligible pairs of equal letter count.
- The same-domain count among equal-value pairs was **not** computed.

The minimum detectable ratio (MDR) is for one-sided α = 0.05 and 80% power. The design effect is the variance inflation from shared items: unknown before the run, so a range is shown. The permutation test accounts for it automatically.

| Half | Items | M | Anagram pairs set aside | q (length-matched) | Expected same-domain under null | MDR, deff 1 | deff 4 | deff 16 | deff 64 |
|---|---|---|---|---|---|---|---|---|---|
| Discovery (Torah + Prophets) | 15,408 | 174,543 | 9,721 | 0.0761 | ≈ 13,300 | 1.02 | 1.04 | 1.08 | 1.17 |
| Replication (Writings) | 10,851 | 92,316 | 5,100 | 0.0739 | ≈ 6,800 | 1.03 | 1.06 | 1.12 | 1.23 |

**Reading this.** The original 44-lemma design expected about one match per half. This design expects thousands. Even under heavy dependence (deff 16) it would detect an 8–12% enrichment. With dependence that heavy, the equivalence bound of 1.10 might not be reachable in the replication half; the report would then say "inconclusive", not "no effect".

**Caution.** At this sample size a tiny enrichment from some residual confound would come out "significant". That is why the result is reported as R with an interval, why a smallest effect of interest is set in advance, and why the null is matched on composition.

## 10. Revised preregistration (draft, for approval: NOT frozen)

1. **Corpus.** OSHB `wlc/*.xml` at the SHA-256s in `GEMATRIA_002/manifest.json`. Hebrew only.
2. **Semantic resource.** SDBH 0.9.4 at commit `b5ec6936…`, hashes in `sdbh_manifest.json`, CC BY-SA 4.0 attributed.
3. **Items, roots and exclusions.** Exactly as in §§3, 5, 6 and 8, including the two pre-freeze value-blind tasks: the Strong's corroboration rate and the root-consonant guard count.
4. **Primary hypothesis.** H₁: R > 1 for standard-value-equal, cross-root, different-spelling, non-anagram pairs, against the stratified-permutation null of §7, at SDBH level 3.
   H₀: R = 1 after the controls.
5. **Decision.** Positive if both halves give p < 0.05 with R > 1. Negligible if the discovery 90% interval lies inside (0.91, 1.10). Otherwise inconclusive. All three outcomes are reported in full.
6. **Sensitivity and exploratory analyses.** As listed in §7. None may be promoted to primary.
7. **Order of operations.**
   - The steward approves this text.
   - The two pre-freeze tasks are run (value-blind) and their counts added.
   - The text, the code (`tools/gematria_feasibility.py` plus the confirmatory script, written but not run), and all input hashes are frozen together in a single commit.
   - Only then does the run happen: discovery first, replication second, unchanged.
8. **Prohibitions (steward, §5):**
   - no post hoc selection of numerical relationships;
   - no change to categories or strata after the run;
   - traditional correspondences kept separate;
   - no inference of authorship, encoding or metaphysical cause from enrichment.

**Candidate maxim, not adopted:** *Numerus illuminat, non dominatur.*

The six-stage GEOMATRIA roadmap stays a proposal and is outside this study.

## 11. Decisions requested from the steward

- **(a)** Approve SDBH 0.9.4 as the semantic resource, with the CC BY-SA handling in §2.
- **(b)** Approve level 3 as the primary domain level, and the stratified-permutation null of §7.
- **(c)** Set the smallest effect of interest. Proposed: R = 1.10.
- **(d)** Approve the Torah + Prophets / Writings discovery–replication split.
- **(e)** Authorise the two value-blind pre-freeze tasks of §6, after which the protocol is frozen for a final look before the run.
