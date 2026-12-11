# GEMATRIA_002 · Concordantia Numerica: numerical correspondence and semantic significance

**Parent corpus:** Liber IX, Mathesis · **Research house:** GEOMATRIA
**Standing:** CANDIDATE_UNRATIFIED. Nothing here is canon, and no label changes.
**Status, 11 December 2026:**
- Phase I (corpus qualification) is complete.
- Phase II (the protocol) is drafted but **not frozen**: the steward's decisions in §3 come first.
- Phases III and IV have **not been run**. No correspondence result has been inspected.

## 1. Phase I: the corpus

| Item | Value |
|---|---|
| Text | Westminster Leningrad Codex (WLC 4.20), as carried in the Open Scriptures Hebrew Bible (OSHB) |
| Source | `github.com/openscriptures/morphhb`, `wlc/*.xml`, 39 books, fetched 11 Dec 2026 |
| Licence | WLC text: public domain. OSHB lemma and morphology: CC BY 4.0. Credit: Open Scriptures Hebrew Bible Project |
| Upstream commit | Not recorded. The files were fetched by path, so each file is pinned by its SHA-256 in `GEMATRIA_002/manifest.json` |
| Tokens | 306,785 (one `<w>` element each) |
| Distinct forms | 39,956 |
| Mean form length | 3.92 letters |
| Pipeline | `tools/gematria_wlc.py`. Deterministic: a second run reproduced the output files byte-for-byte |

**Normalization (stated):**
- Only the 22 consonant letters are kept, with finals as written.
- All vowel points, accents, meteg, dagesh and punctuation are removed.
- The OSHB `/` joins a prefix to its word, so the orthographic word is kept whole.
- The printed (Ketiv) text is used. The 119 alternative-reading notes are not added to the token
  stream.
- Spelling variants stay distinct forms.

**Two datasets, as proposed:**
- `wlc_forms.tsv` gives each distinct form with its count. Read once per form, it is the
  unique-form dataset.
- Read with counts, it is the frequency-weighted dataset.

## 2. The mathematical baseline

The collision probability among **distinct** forms is

P(match) = Σᵥ nᵥ(nᵥ − 1) / N(N − 1)

where N = 39,956 forms and nᵥ is the number of forms with value v.

| Convention | Distinct values | Largest class | P(match) |
|---|---:|---:|---:|
| Standard (Mispar Hechrechi) | 1,191 | 123 forms | **0.00142** |
| Extended (Mispar Gadol) | | | 0.000974 |

Two random distinct forms of the Hebrew Bible share a standard value about **1 time in 700**. With
39,956 forms, that is about 1.1 million matching pairs in the corpus. Any one word therefore has, on
average, about 57 numerical twins among the other forms. That is why a single match, however
striking, is not evidence on its own.

**A correction to the proposed method.** The formula above applies to distinct forms only. Over the
frequency-weighted dataset, identical tokens share a value by construction, so a token-level
"collision probability" mostly counts repetitions of the same word. The frequency-weighted dataset is
for usage-weighted tests in Phase III. It is not a collision baseline.

## 3. Phase II: findings that the protocol must settle before it is frozen

Checking the twelve seed words against the corpus showed three things the draft protocol has to
decide:

| Domain | Seed | Standard | Extended | Exact-form occurrences |
|---|---|---:|---:|---:|
| ORIGO | אחד | 13 | 13 | 500 |
| LOGOS | דבר | 206 | 206 | 798 |
| SOPHIA | חכמה | 73 | 73 | 77 |
| VERITAS | אמת | 441 | 441 | 58 |
| PATER | אב | 3 | 3 | 31 |
| MATER | אם | 41 | **601** | 812 |
| SPIRITUS | רוח | 214 | 214 | 214 |
| VITA | חיים | 68 | **628** | 85 |
| AGAPE | אהבה | 13 | 13 | 14 |
| LUX | אור | 207 | 207 | 57 |
| PAX | שלום | 376 | **936** | 135 |
| REDEMPTIO | גאולה | 45 | 45 | **0** |

1. **Forms are not lexemes.** גאולה (redemption, lemma 1353) occurs 14 times, but never in exactly
   that spelling:
   - mostly in the defective spelling גאלה, or with suffixes (גאלתו 5 times);
   - the full spelling appears once, with the article (הגאולה).

   A test on exact forms would silently drop REDEMPTIO. The domains must be defined by **lemma**,
   using the OSHB `lemma` attribute (augmented Strong's numbers). Each lemma then contributes all of
   its attested forms.
2. **One spelling, several words.** Of the 812 occurrences of the exact form אם, 789 are the
   particle "if" (lemma 518) and only 23 are "mother" (lemma 517). Across all its forms, "mother"
   occurs 220 times.
   The exact form דבר is likewise four lemmas:
   - the noun "word, matter" (444);
   - the verb "to speak" (333);
   - *dever*, "pestilence" (12);
   - a place name (6).

   The lemma attribute separates them; an exact-form test cannot.
3. **The convention changes the seeds.** Three seeds end in a final letter, so their extended values
   differ (601, 628, 936). The protocol must fix one convention for the confirmatory test before any
   result is seen. It may report the other only as exploratory.

**Decisions for the steward before freezing:**

- (a) Define domains by lemma, not exact form. **Recommended:** yes.
- (b) The word list for each domain: which lemmas belong to it, chosen without looking at any value.
  **Recommended:** a short list per domain, from a standard lexicon's glosses, written down and hashed
  before Phase III.
- (c) The confirmatory convention. **Recommended:** standard values.
- (d) The held-out split for replication. **Recommended:** the Torah and Prophets for discovery, and the
  Writings (Ketuvim) for replication, fixed now.
- (e) The acceptance criteria. **Recommended:** a permutation test against 10,000 matched control sets
  (same length and letter-frequency profile), with Holm correction across the twelve domains and an
  effect size with a 95% interval.

## 4. Not done, on purpose

- The correspondence search, the semantic-enrichment test, and any reading of results (Phase III).
- The historical correspondence register and the laboratory specification (Phase IV). They depend on
  Phase III.
- No result is fabricated or estimated. Every number above comes from `tools/gematria_wlc.py` on the
  hashed corpus.

Traditional correspondences, such as אחד and אהבה (both 13, both in the seed list), stay historical
examples. They cannot count as predictions of the test.

*Veritas non possidetur. Mysterium non clauditur.* (canon, item 9)

## 5. Update, 11 December: draft domain lists (appended)

The steward approved recommendations (a) to (e). Drafting the lists, value-blind, then showed that
four corrections and a power problem must be settled before anything is frozen. All are in
`GEMATRIA_002_LISTS_DRAFT.md`:
- the test must be Hebrew only;
- the unit must be the stem;
- identical spellings and shared roots must be excluded;
- four domains have a single root;
- the twelve short lists give about one expected chance match in each half of the corpus.

Recommendation (e) is therefore superseded by the options in that file. Nothing has been frozen or
run.
