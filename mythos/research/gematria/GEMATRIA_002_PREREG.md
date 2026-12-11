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
