# GEMATRIA_002: preregistration (FROZEN, 11 December 2026)

*Status:* **frozen** by the commit that adds this file. The confirmatory run happens only after that commit, and nothing in this file, in `tools/gematria_confirm.py` or in `tools/gematria_feasibility.py` changes afterwards. Any later correction is appended below §9, and the original text stays as it is.

*Authority:* on 11 December the steward wrote "You may do what you think would yield the best or most interesting results. Proceed". I took this as delegating decisions (a)–(e) of `GEMATRIA_002_FEASIBILITY.md` §11. Each was settled at its proposed default:

- **(a)** SDBH 0.9.4 is the semantic resource, under CC BY-SA 4.0.
- **(b)** SDBH level 3 is the primary domain level, with the stratified-permutation null.
- **(c)** The smallest effect of interest is R = 1.10.
- **(d)** Torah + Prophets is the discovery half; the Writings are the replication half.
- **(e)** The two value-blind pre-freeze tasks were run (§4).

The steward may overrule any of these. If that happens after the run, the run stands as it was registered, and a new run is registered separately.

## 1. Frozen inputs

| Input | Identity |
|---|---|
| OSHB `wlc/*.xml` (39 files) | SHA-256s in `GEMATRIA_002/manifest.json` |
| SDBH `UBSHebrewDic-v0.9.4-en.JSON` | `1ab51887…dd6a`, commit `b5ec6936…` (full values in `GEMATRIA_002/sdbh_manifest.json`) |
| Strong's `HebrewStrong.xml` | `a628f4f89f8bdaf2483fd3faf1abc8653cc6717758dfc9f24beb7571d9bdd0c4` |
| Codex domains (exploratory) | `GEMATRIA_002/domain_lists_draft.json`, unchanged since `fca45e7` |
| `tools/gematria_feasibility.py` | `96f8485ab4acaa3139426ea591ff29d53142ad1ed1ffa4aaf535bba09e0478fd` |
| `tools/gematria_confirm.py` | `04e4ecdb5d58d5b55b6ca2d3712d327fba8d6e4525e1ce77db60a7b2549814b3` |

**Command:** `python3 -I tools/gematria_confirm.py run <SDBH> <wlc> <HebrewStrong.xml> <out.json>`

## 2. Hypotheses

- **H₁.** Among Hebrew stem items in the same corpus half that have equal standard values, different spellings, different SDBH roots, and are not anagrams, the share in the same SDBH level-3 domain exceeds what the stratified-permutation null predicts (R > 1).
- **H₀.** R = 1.

## 3. Procedure (as implemented in the frozen code)

**Items.**
- An item is an (OSHB lemma, stem spelling) pair within a corpus half. Aramaic is excluded.
- Only occurrences whose SDBH reference agrees exactly with the OSHB lemma at the mapped position are used.
- The item's domain is the majority level-3 domain among occurrences that carry exactly one level-3 domain. Tied items are excluded.

**Roots.** The SDBH rule of `GEMATRIA_002_FEASIBILITY.md` §6.

**Strata.**
- The full stratum key is (letter count, OSHB part of speech, sub-feature, frequency quartile, formative class). The sub-feature is gender and number for nouns and adjectives, and the binyan for verbs.
- Each item goes in the finest key level holding at least 5 items. The levels coarsen in a fixed order: drop formative class, then frequency, then sub-feature, then part of speech, then letter count.

**Null.**
- E₀ is the exact expected same-domain count under a within-stratum shuffle of domain labels.
- The p-value comes from 10,000 such shuffles (seed 1). It is one-sided: (1 + #{T* ≥ T}) / (1 + N).

**Effect and interval.**
- R = T / E₀.
- The 90% and 95% intervals come from a 2,000-replicate cluster bootstrap over roots.

**Decision rule.**
- **Positive:** both halves have p < 0.05 and R > 1.
- **Negligible:** the discovery 90% interval lies inside (0.91, 1.10).
- **Detectable but below the smallest effect of interest:** positive, with a discovery 90% upper bound below 1.10.
- **Inconclusive:** otherwise.

**Sensitivity analyses.** Each uses 2,000 shuffles, seed 2. None can replace the primary result.

| Code | Analysis |
|---|---|
| S1 | level-4 domains |
| S3 | anagram pairs included |
| S4 | root-consonant guard applied |
| S5a | Strong's roots, original lexicon |
| S5b | Strong's roots with the two documented overrides (H6304 → 6299; H2425 → 2421) |
| S6 | unanimous-domain items only |
| S7 | explicit-root items only |
| S8 | extended (Gadol) value |

**Dropped before freezing: S2, SDBH contextual domains.** The field (`CONMeanings`) is empty in all 16,645 meanings of the frozen file. This was found before any value was crossed with a domain.

**Exploratory.**
- For each of the twelve Codex domains: pairs touching one of its lemmas. Report R and a permutation p from the primary shuffles, Holm-adjusted across domains.
- Results are labelled exploratory. Traditional correspondences are not part of the test.

## 4. Pre-freeze results (value-blind)

| | Discovery | Replication |
|---|---|---|
| Items, any domain status | 16,377 | 11,680 |
| Items with a level-3 domain | 15,408 | 10,851 |
| Strong's root chain agrees with the SDBH root, all items | 12,624 (77%) | 8,918 (76%) |
| Strong's agrees where SDBH names a root explicitly | 2,918 / 3,434 (85%) | 2,241 / 2,585 (87%) |
| Eligible equal-value pairs (all items) | 198,261 | 107,239 |
| Removed by the root-consonant guard | 1,258 (0.6%) | 681 (0.6%) |

## 5. Calibration: decoy run

The full pipeline was run with the standard values shuffled at random among items (seed 20261211). This destroys any real value structure and shows nothing about the real values.

**Primary analysis:**
- Discovery: R = 0.986, 90% CI [0.935, 1.041], p = 0.93.
- Replication: R = 0.998, 90% CI [0.954, 1.039], p = 0.58.

**Sensitivity analyses:** R between 0.94 and 1.00 across all of them, and every 90% interval contains 1. The method does not manufacture enrichment, and with null data it can reach the "negligible" verdict.

## 6. Prohibitions (steward, §5)

- No post hoc selection of numerical relationships.
- No change to categories, strata or rules after the run.
- Traditional correspondences are kept out of the evidence.
- No inference of divine authorship, supernatural encoding or metaphysical causation from enrichment alone.

## 7. Licence

SDBH is © United Bible Societies, CC BY-SA 4.0. The run's output holds only aggregate counts and domain codes in summary form, and is committed with this attribution.

## 8. Run record

*(appended after the run)*

**Run conditions.**
- Run on 11 December 2026, after freeze commit `d30180f`, on the steward's approval ("Proceed").
- Before running: the working tree was clean, and the code hashes matched §1 (`04e4ecdb…`, `96f8485a…`).
- Output: `GEMATRIA_002/confirmatory_run.json` (aggregate counts only).

### Primary result

| Half | Items | Equal-value pairs | Same domain, observed | Expected under null | R | 90% CI | 95% CI | p (one-sided) |
|---|---|---|---|---|---|---|---|---|
| Discovery (Torah + Prophets) | 15,408 | 174,543 | 12,912 | 12,943.6 | **0.998** | 0.940–1.054 | 0.933–1.067 | 0.60 |
| Replication (Writings) | 10,851 | 92,316 | 6,836 | 6,880.2 | **0.994** | 0.942–1.045 | 0.934–1.054 | 0.71 |

**Verdict under the §3 rule: NEGLIGIBLE.**
- The discovery 90% interval (0.940–1.054) lies inside the pre-set band (0.91, 1.10).
- The replication interval lies inside it too.
- Same-value word pairs from different roots share an SDBH semantic domain at the rate that matched non-equal pairs would. Any enrichment larger than about 5% is excluded.

### Sensitivity analyses (none changes the picture)

| | Discovery R (90% CI) | Replication R (90% CI) |
|---|---|---|
| S1 level-4 domains | 1.002 (0.916–1.090) | 1.001 (0.938–1.070) |
| S3 anagrams included | 0.997 (0.940–1.059) | 1.000 (0.952–1.051) |
| S4 root-consonant guard | 0.998 (0.941–1.059) | 0.993 (0.942–1.044) |
| S5a Strong's roots, original | 0.997 (0.941–1.059) | 0.993 (0.944–1.045) |
| S5b Strong's roots, with overrides | 0.997 (0.941–1.059) | 0.993 (0.944–1.045) |
| S6 unanimous-domain items | 1.011 (0.951–1.073) | 1.000 (0.948–1.055) |
| S7 explicit-root items only | 0.959 (0.831–1.106) | 1.009 (0.862–1.164) |
| S8 extended (Gadol) value | 1.012 (0.954–1.074) | 0.990 (0.936–1.047) |

- **S5a and S5b are identical.** The two analytical overrides do not affect any eligible pair, so whether they are applied makes no difference to the result.
- **No sensitivity analysis gives p < 0.05.**

### Exploratory: the twelve Codex domains

These are subsets, Holm-adjusted across the twelve domains.

- **Discovery:** no domain is notable. The largest R are ORIGO 1.26 (raw p 0.26) and AGAPE 1.20 (raw p 0.11), and every Holm-adjusted p is 1.
- **Replication:** three domains have raw p < 0.05:
  - REDEMPTIO: R 1.55, p 0.020;
  - LUX: R 1.61, p 0.023;
  - VITA: R 1.37, p 0.043.

  After Holm adjustment none survives (0.23, 0.25 and 0.43). In discovery the same three domains were below 1 (0.95, 0.77 and 0.87).
- **Reading:** with twelve subsets per half, about one raw "hit" per half is expected by chance, and these three do not replicate across halves. They are recorded here because negative and noisy findings are reported. They are not evidence of anything.
- AGAPE swung from 1.20 in discovery to 0.54 in replication, and SPIRITUS sat at 0.21 in discovery. This is the scale of noise in subsets of this size.

### What this does and does not say

**It says:** in the Hebrew Bible as classified by SDBH, sharing a standard (or extended) Gematria value carries no detectable information about shared meaning between words of different roots. This holds after controlling for length, part of speech, frequency, formative letters, root and dependence. Any enrichment above about 5–6% is excluded.

**It does not say anything about:**
- the traditional correspondences, which were never evidence and remain tradition;
- the contemplative or devotional use of Gematria;
- other semantic classifications, other corpora, or relationships other than equality, e.g. Atbash, or sums such as 13 + 13 = 26.

Per the steward's §5, no inference about authorship, encoding or metaphysical cause is drawn, in either direction.

*Numerus illuminat, non dominatur*: here the number illuminated a null.
