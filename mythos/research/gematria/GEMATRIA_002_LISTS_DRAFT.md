# GEMATRIA_002 · Draft domain lists and protocol findings

**Standing:** CANDIDATE_UNRATIFIED. **Status:** DRAFT for the steward's approval, **not frozen**. No
domain's numerical matches have been looked at, and Phase III has not been run.

## 1. How the lists were drafted (value-blind)

- **Source of glosses.** Strong's Hebrew Dictionary, as carried by OpenScriptures `HebrewLexicon`.
  Strong's and BDB text is public domain; the OpenScriptures markup is CC BY 4.0. The OSHB lemma
  attribute uses the same Strong's numbers.
- **Selection.** For each domain I chose lemmas whose Strong's gloss names the domain's sense
  directly. The drafting scripts print glosses and occurrence counts only. They import no letter
  values and compute none.
- **Disclosure.** The values of the twelve seed words were already seen in GEMATRIA_001 and Phase I.
  The other 32 lemmas were chosen without values. The famous traditional pair (אחד and אהבה, both 13)
  lies *between* two domains, so it cannot feed a within-domain statistic.
- **Roots.** Each lemma's family comes from Strong's derivation links, checked by hand. There are two
  overrides:
  - † H6304 פְּדוּת: Strong's prints "from 6929", very likely a transposition of 6299 (פדה). BDB
    files it under פדה, and so does this list.
  - \* H2425 חָיַי: Strong's calls it "a primitive root (compare 2421)". It is treated as a by-form
    of חיה.
- **Counts.** Hebrew tokens only, using the stem (prefixes and suffixes removed; see §2). The table
  gives tokens / distinct stem spellings.

### ORIGO (4 lemmas, 4 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H259 | אֶחָד | united, one, first | אחד | 836 / 3 | 140 / 3 |
| H3173 | יָחִיד | united, sole, beloved, lonely, life | יחד | 7 / 2 | 5 / 3 |
| H7225 | רֵאשִׁית | first, firstfruit | ראש | 35 / 2 | 16 / 2 |
| H4726 | מָקוֹר | dug, source, pudenda | קור | 9 / 2 | 9 / 1 |

### LOGOS (5 lemmas, 3 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H1697 | דָּבָר | word, matter, spoken, thing, cause | דבר | 1088 / 3 | 367 / 4 |
| H1696 | דָבַר | arrange, speak, subdue | דבר | 951 / 25 | 193 / 23 |
| H561 | אֵמֶר | something said | אמר | 9 / 1 | 40 / 3 |
| H565 | אִמְרָה |  | אמר | 9 / 1 | 28 / 2 |
| H4405 | מִלָּה | word, discourse, topic | מלל | 1 / 1 | 37 / 6 |

### SOPHIA (6 lemmas, 3 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H2451 | חׇכְמָה | wisdom | חכם | 45 / 2 | 104 / 2 |
| H2449 | חָכַם | be wise | חכם | 4 / 4 | 24 / 14 |
| H2450 | חָכָם | wise | חכם | 51 / 6 | 86 / 3 |
| H998 | בִּינָה | understanding | בין | 7 / 3 | 31 / 2 |
| H8394 | תָּבוּן | intelligence, argument, caprice | בין | 15 / 4 | 28 / 5 |
| H1847 | דַּעַת | knowledge | ידע | 29 / 1 | 64 / 1 |

### VERITAS (4 lemmas, 1 root; no cross-root pair possible)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H571 | אֶמֶת | stability, certainty, truth, trustworthiness | אמן | 62 / 1 | 65 / 1 |
| H530 | אֱמוּנָה | firmness, security, fidelity | אמן | 15 / 4 | 34 / 4 |
| H539 | אָמַן | go to the right hand, build up, support, foster, | אמן | 61 / 25 | 47 / 20 |
| H543 | אָמֵן | sure, faithfulness, truly | אמן | 19 / 1 | 11 / 1 |

### PATER (1 lemmas, 1 root; no cross-root pair possible)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H1 | אָב | father | אב | 880 / 6 | 333 / 7 |

### MATER (2 lemmas, 2 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H517 | אֵם | mother | אם | 162 / 3 | 58 / 4 |
| H7358 | רֶחֶם | womb | רחם | 18 / 2 | 8 / 1 |

### SPIRITUS (2 lemmas, 2 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H7307 | רוּחַ | wind, breath, exhalation, life, anger, unsubstan | רוח | 239 / 4 | 139 / 2 |
| H5397 | נְשָׁמָה | puff, wind, angry, vital breath, divine inspirat | נשם | 13 / 3 | 11 / 2 |

### VITA (3 lemmas, 1 root; no cross-root pair possible)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H2416 | חַי | alive, raw, fresh, strong, life | חיה | 357 / 7 | 146 / 7 |
| H2421 | חָיָה | live, revive | חיה | 209 / 28 | 56 / 15 |
| H2425 | חָיַי | live, revive | חיה* | 19 / 2 | 1 / 1 |

### AGAPE (5 lemmas, 3 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H160 | אַהֲבָה |  | אהב | 18 / 2 | 22 / 2 |
| H157 | אָהַב | have affection | אהב | 118 / 17 | 93 / 12 |
| H2617 | חֶסֶד | kindness, piety, reproof, beauty | חסד | 74 / 3 | 177 / 2 |
| H7355 | רָחַם | fondle, love, compassionate | רחם | 40 / 12 | 7 / 5 |
| H7356 | רַחַם | compassion, womb, cherishing, maiden | רחם | 21 / 4 | 24 / 3 |

### LUX (4 lemmas, 2 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H216 | אוֹר | illumination, luminary | אור | 61 / 1 | 60 / 2 |
| H215 | אוֹר | be, make, luminous | אור | 18 / 11 | 25 / 10 |
| H3974 | מָאוֹר | luminous, luminary, light, brightness, cheerfuln | אור | 16 / 5 | 3 / 1 |
| H5051 | נֹגַהּ | brilliancy | נגה | 17 / 1 | 2 / 1 |

### PAX (3 lemmas, 1 root; no cross-root pair possible)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H7965 | שָׁלוֹם | safe, well, happy, friendly, welfare | שלם | 183 / 5 | 54 / 5 |
| H7999 | שָׁלַם | be safe, be, make, completed, be friendly, recip | שלם | 71 / 20 | 45 / 16 |
| H8003 | שָׁלֵם | complete, friendly | שלם | 17 / 4 | 11 / 3 |

### REDEMPTIO (5 lemmas, 2 roots)

| Strong's | Headword | Gloss (Strong's) | Root | Torah+Prophets tokens / stems | Writings tokens / stems |
|---|---|---|---|---:|---:|
| H1350 | גָּאַל | redeem, be the next of kin, buy back, marry | גאל | 68 / 12 | 37 / 9 |
| H1353 | גְּאֻלָּה | redemption, relationship | גאל | 12 / 2 | 2 / 2 |
| H6299 | פָּדָה | sever, ransom, release, preserve | פדה | 39 / 17 | 20 / 8 |
| H6304 | פְּדוּת | distinction, deliverance | פדה† | 2 / 2 | 2 / 1 |
| H6306 | פִּדְיוֹם | ransom | פדה | 2 / 2 | 1 / 1 |

## 2. Findings that change the protocol

1. **Aramaic was in the Phase I baseline.** It holds 4,948 tokens (in Daniel, Ezra, Jeremiah 10:11 and
   Genesis 31:47). The confirmatory test should be Hebrew only, with the baseline rerun on Hebrew,
   using the OSHB `morph` attribute (H or A). The Phase I numbers stand as a description of the full
   text.
2. **The unit should be the stem.** The OSHB text splits a word into prefix, stem and suffix, and the
   lemma omits the pronominal suffix. So the stem is the segment at the lemma's own position.
   Prefixes such as "and", "in" and "the", and suffixes such as "his" and "my", add letters with no
   bearing on meaning.
3. **Identical spellings and shared roots must be excluded.** The noun and verb דבר are spelled the
   same, and so are חכם the adjective and חכם the verb. Without a rule, these would count as
   "numerical correspondences". **Rule:** count only pairs with different spellings from different
   roots. The control sets obey the same rule.
4. **Four domains have only one root.** VERITAS (אמן), PATER (אב), VITA (חיה) and PAX (שלם) can
   contain no cross-root pair, so a within-domain test is empty for them. Holm correction across
   twelve domains, as agreed in (e), does not fit.
5. **The test is badly underpowered.** Under chance, these 44 lemmas give:

   | Part | Distinct stem spellings | Global P(match) | Within-domain cross-root pairs | Expected matches |
   |---|---:|---:|---:|---:|
   | Torah and Prophets | 14,079 | 0.00152 | 811 | **1.24** |
   | Writings | 10,363 | 0.00164 | 687 | **1.13** |

   With about one expected match in each half, even a threefold enrichment would give only three or
   four matches. A positive result would be fragile, and a negative one would show nothing. (The
   global P is a property of the whole corpus. It looks at no domain's matches.)

## 3. Options

- **A. Expand the twelve domains** to roughly 30 to 60 lemmas each, using an independent
  semantic-domain resource, not my own choices. Roughly ten times the pairs gives roughly ten times
  the expected matches. A real 1.5 to 2× enrichment would then be detectable.
- **B. Test the question globally (recommended).** Classify the whole lexicon by an independent
  semantic-domain resource. Then ask: among all equal-value, cross-root, different-spelling pairs,
  are same-domain pairs more common than chance?
  - This is one test, with no multiplicity, and it has the most power.
  - It answers the research question directly: do numerical twins share meaning more often than
    chance?
  - The Codex's twelve domains become exploratory subsets, reported with Holm correction.
  - It needs a suitably licensed resource. The *Semantic Dictionary of Biblical Hebrew* is the
    leading candidate; its licence and data access have not yet been checked.
- **C. Run the twelve lists as they stand,** labelled an exploratory pilot. It would be informative
  only if it found something very large.

## 4. Decisions for the steward

1. Approve the corrections: Hebrew only, stems, and the cross-root and different-spelling rule.
2. Choose A, B or C. **Recommended: B**, with the twelve lists above as the exploratory subsets.
3. Approve, amend or reject the 44 lemmas above, including the two root overrides.

Nothing will be frozen or run until these are answered.
