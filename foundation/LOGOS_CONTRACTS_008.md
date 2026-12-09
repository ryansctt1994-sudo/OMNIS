# TASK 008: LOGOS verification contracts

Mandate 001, P1. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza`, PR #14 (draft, DO NOT MERGE).

**LOGOS is not implemented.** `LOGOS_001.md` is a recorded proposal, scheduled only after the PRAXIS 002 baseline has been measured on live data. This task therefore states and tests the contracts of the verifiers OMNIS **already has**. That gives LOGOS a precise baseline to be compared against, and keeps it from silently replacing anything.

**What changed:** no verifier was changed. In particular, PRAXIS arm D's literal verifier is exercised exactly as preregistered.

**Tests:** `test_logos_contracts.py`, 20 tests. Tests named `*_pinned` demonstrate a limitation that is still present. Their passing is not a guarantee.

## 1. What each verifier binds (TESTED)

| Verifier | Binds | Does not bind |
|---|---|---|
| `strict_json.load_exact` + serializer | A value to **exactly one** stored text per serializer. Refuses duplicate keys, reformatting, key reordering, NaN, ±Infinity, overflowing floats, non-objects. | Meaning: NFC and NFD spellings of one text are two values with two digests. Floats, `-0.0`, integers beyond ±(2⁵³−1) and lone surrogates are admitted (B10). The ASCII and UTF-8 serializers accept *different* texts for the same value. |
| `receipts.verify` | A receipt to (a) an **expected digest supplied by the caller** and (b) a replay of the private inputs: configuration, report and journal. Refuses a genuine receipt of another run, another configuration, extra envelope fields, a changed version and a truncated journal. | *Which* run was meant. A second genuine receipt verifies once its own digest is supplied: the expected digest's provenance is the whole substitution defence. |
| `evidence.Assessment` grade gate | The *shape* of submitted provenance. Refuses a grade without revision, scope, locators or evidence; V5 with a shared or whitespace-variant root; strict types (bool or float as int, lone surrogate, unknown field). | The *truth* of provenance: roots are self-declared (**L-F1**). |
| PRAXIS arm D `GovernedTools.verified` | A claim to **one** retrieved sentence, verbatim: the claim text, the quote and the sentence must be equal. Refuses paraphrase, substring, trailing space, NFD variant, a span across sentences, an unretrieved document, a wrong or absent index, missing evidence and multiple evidence. | The locator *string*: several strings name one sentence (**L-F2**). By design it gives up recall for precision (LOGOS_001). |

## 2. Findings

**L-F1: self-declared independence admitted at V5 (TESTED, pinned; OPEN).**
- `Assessment.gate` requires "distinct references and disjoint declared roots" for V5. The roots are strings the submitter writes. Invented roots (`me`, `also-me`) pass.
- `github.com/x/y` and `GitHub.com/x/y` also count as disjoint, though they name the same root.
- This is the mandate's prohibited pattern: a caller-supplied verification claim accepted as proof.
- **Mitigation that exists:** staging is not ledger promotion. `Stage` is append-only staging with "no canonical ledger writes", so a V5 request is admitted for review, not granted.
- **Proposed:** root identity from a host-side registry, not from the submission; case-folded host normalisation; and an explicit `declared_not_verified` status on every admitted grade.
- Not changed here: it alters the base branch's Evidence 001 contract (`a744bce`). Decision **B21**.

**L-F2: locator aliases (TESTED, pinned; low severity).**
- `verified` parses the sentence index with `str.isdigit()` and `int()`, so `#1`, `#01`, `#١` (Arabic-Indic) and `#１` (fullwidth) name the same sentence.
- The claim must still equal that sentence exactly, so **no unsupported claim is admitted**. What is lost is that a recorded locator is not an exact identifier, which matters to any later deduplication or independent-citation count.
- Not changed: arm D is the frozen PRAXIS baseline. It is recorded for the preregistration review.

**L-F3: a raw lone surrogate is admitted and then fails with another error (TESTED, pinned; low).**
- `load_exact(text, evidence.canonical)` accepts a raw lone surrogate. `fingerprint()` then raises `UnicodeEncodeError` (a `ValueError`) instead of the integrity error.
- The record is still refused, but with an inconsistent error. It belongs with B10.

## 3. Authenticity, correctness, completeness, freshness

| Property | Meaning here | Where OMNIS establishes it | Where it does not |
|---|---|---|---|
| **Authenticity** | Who produced this record | Nowhere. OMNIS has no signatures or authenticated identities (B5). HMAC appears only in the synthetic resurrection model. | Every verifier in §1 |
| **Correctness** | The record says what was observed, or what replay recomputes | `receipts.verify` (replay against private inputs); `chronicle_continuity` (hash chains); `load_exact` (exact text) | SENTINEL observations, Evidence provenance and PRAXIS answers are as correct as their submitter |
| **Completeness** | Nothing was omitted | `receipts.terminal` (all tracks closed); truncated journals refused; `suite_census` (every defined test ran once) | Selective reporting in SENTINEL (CX-SENTINEL-FABRICATION); unretrieved contrary evidence in PRAXIS; effects without records (none exist yet) |
| **Freshness** | This is the latest state, not a replay or rollback | Prefix consistency against a *retained* checkpoint (`chronicle_continuity`, `consistency.py`) | Against a coordinated rollback (C13); no independent store (B6); SENTINEL and receipt replay accepted indefinitely |

**Rule carried into Tasks 011 and 012:** no status line may report one of these four properties on the evidence of another. Two examples: a matching digest is correctness of bytes, not authenticity; a valid chain is correctness, not freshness.

## 4. Historical counterexamples: "the ten Lumen counterexamples"

**Search (2026-12-09), read-only:**
- All default branches of the Lumen repositories (TASK 009: NOT_LOCATED).
- Ryan's Google Drive, by full text and title: "Lumen" with "counterexample"; "Adversarial Validation"; "ten counterexamples".
- Dropbox: "Lumen adversarial validation counterexamples".

**Result:**
- **The ten-item Lumen report itself was not located.**
- A private research synthesis was found that records related historical defect *classes* from sibling projects, with its own local reproductions. Its status here is REPORTED, not re-run.

This repository is public, so no private record is reproduced or quoted here. Only the generic defect classes and their OMNIS analogues are listed.

| Historical defect class (REPORTED, private source) | OMNIS analogue | Status here |
|---|---|---|
| H1: receipt assurance metadata outside the authenticated body, editable without detection | Is every receipt field bound? | **Not reproducible in OMNIS.** `receipts.digest` covers the whole envelope, and extra fields and a changed version are refused (`test_envelope_and_version_bound`). |
| H2: corruption behind an intact tail does not stop new issuance | Does verification check the whole prefix? | `chronicle_continuity.verify` recomputes every row (Task 004 tampering tests). Not reproducible. |
| H3: structural evidence promoted without verifying its source | Self-declared provenance admitted | **Reproduced in analogue: L-F1.** |
| H4: serializers disagree on the bytes of one logical value | Canonical bytes | **Reproduced: B10** (CHRONICLE_CONTINUITY_004 §3.1; §5 below). |
| H5: history accepts truncation or coherent rewrite without an external anchor | Rollback | **Reproduced: C13** (Task 004/006). Requires B6. |
| H6: effect without a recorded event declared complete | Effect completeness | No OMNIS effects exist. Carried into the TASK 012 specification as a mandatory negative control. |

**Plan for the ten, once Ryan supplies the report (B8):**
1. Pin each counterexample's source and version.
2. Classify it as one of: an OMNIS analogue exists; not applicable; or needs code that does not exist.
3. For each analogue, write the failing test **before** any repair, then record the result in COUNTEREXAMPLE_REGISTER.json.
4. Lumen's own code is **not** executed (B12).
5. Nothing is marked resolved without its test.

## 5. WX-CJSON-1: versioned conformance and migration proposal (PROPOSED; B10)

**Principle: historical digests never change.** Every existing digest was computed under a named legacy profile and stays verifiable under that profile indefinitely.

1. **Name the profiles that exist.** Each value below is a serializer.

   | Profile | Serializer | Used by |
   |---|---|---|
   | `omnis-ascii-v0` | `execution.canonical` | receipts |
   | `omnis-sentinel-ascii-v0` | `sentinel.canonical` | |
   | `omnis-utf8-v0` | `evidence.canonical`, `commitments.canonical` | |
   | `omnis-ledger-v0` | `omnis.encode`, `reaudit.stored_body` | stored bodies |

   Their divergences from WX-CJSON-1 are already measured (CHRONICLE_CONTINUITY_004 §3.1).
2. **Add, don't replace.** New record kinds may declare `profile: "wx-cjson-1"`. A record without a profile field is read under its kind's legacy profile only. An unknown profile is refused.
3. **One strict reader per profile.** `wx-cjson-1` rejects floats, `-0.0`, unsafe integers, lone surrogates (raw or escaped), duplicate keys and non-canonical text. It sorts keys by UTF-16 code units. The legacy readers keep their current behaviour, pinned by the `test_wx_cjson_divergences_pinned` tests.
4. **Conformance gate.** The 19 valid and 14 reject vectors of WX-CJSON-1 run against the new reader, and must pass in a second language before the profile is ratified. That second language needs B12 or a clean-room implementation.
5. **Migration tests.** Every pinned legacy digest in the suite re-verifies unchanged under its profile. A legacy record re-encoded under `wx-cjson-1` gets a **new** identity, linked to the old one, never replacing it. A record read under the wrong profile fails closed.
6. **Not proposed:** changing the PRAXIS frozen manifests or any receipt already issued.

## 6. Blockers and decisions

- **B21** (new, reviewer or Ryan): Evidence V5 provenance is self-declared (L-F1). Should it get a host-side root registry, case-folded normalisation and a `declared_not_verified` status? This changes the base branch's Evidence 001 contract (`a744bce`).
- **B8:** the ten Lumen counterexamples. Plan in §4.
- **B10:** WX-CJSON-1 profile registry. Plan in §5.
- **L-F2:** to the PRAXIS 002 preregistration review. Arm D is unchanged.
