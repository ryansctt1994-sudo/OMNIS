# ARCHIVUM ET CONCORDIA 001: consolidation checkpoint

**Date:** 11 December 2026 · **Standing:** record of work done, CANDIDATE_UNRATIFIED for anything it proposes
**Prompted by:** the steward's pasted "Concordia Integration Review", with "You may proceed how you see fit … You have my full permissions"
**Scope:** preservation, editorial integrity, reconciliation. No new canon, no new theology, no new architecture, no remote push.

The review proposed eight objectives and listed eight open matters. Each is answered below with what was done, what was checked and what stays open.

## 1. Open matters from the review

| Ref | Matter | Outcome |
|---|---|---|
| UX-01 | Concordia missing from the primary navigation | **Fixed.** Concordia now has its own entry between Sources and Hermetic Axis, and a browser test checks it is marked current on `#concordia`. |
| UX-02 | Blank sphere names in the gateway table | **Not a defect in the app.** The names render as buttons, which the Markdown export dropped. A screenshot of the live table shows all seven, and a browser test now checks every row names its sphere. |
| GEM-P01 | Was the reproduction really independent? | **No. Corrected** in `GEMATRIA_002_VERIFICATION.md` §5 (append-only). It was a computational reproduction: same code, same seeds, same container, same agent. The Writings partition is a held-out replication of the *finding*, not of the *code*. The verdict is unchanged; the claim of independence is withdrawn. The Numerus ledger wording is corrected to match. |
| GEM-P02 | Preserve the SDBH inputs externally | **Done another way; see §2.** The Drive upload failed on quota, and the Dropbox connector writes only text up to 5 MB (the main SDBH file is 25 MB). So every input is now **pinned to an immutable public commit** and recoverable by script, with each hash verified. |
| CU-R09 | Unconfirmed Christos paraphrases | **Reserved for the steward**, unchanged. |
| CU-R10 | Provenance of the two attested Christos forms | **Evidence gathered; not resolved** (§4). |
| DI-Q01–08 | Open divine mysteries | **Kept open.** All eight are present in the Editio and none is touched. Canon item 3 names DI-Q01–Q07; DI-Q08 (breath and spirit) belongs to the Ruach article. |
| RD-006 | Spheres II and III have no Liber | **Kept open.** The review's suggestion is recorded as a candidate in §5, not adopted. |

## 2. Preservation (objectives 1–3)

**The GEMATRIA_002 input lock.** `research/gematria/GEMATRIA_002/inputs_lock.json` pins all 46 input files to upstream commits:

| Input | Repository | Commit | Files |
|---|---|---|---:|
| OSHB WLC | openscriptures/morphhb | `db6c5c9b46b8f39346f10915ddb1a70dcd429901` | 39 |
| Strong's Hebrew | openscriptures/HebrewLexicon | `21c9add13bc727d3a951361778e97e3ff7afd1ce` | 1 |
| SDBH 0.9.4 (CC BY-SA 4.0) | ubsicap/ubs-open-license | `b5ec693622d2a116eb3b0442e37b7e078275e16d` | 6 |

- **A gap closed.** The WLC manifest said only "branch master, fetched 11 Dec". A later upstream commit could have silently made the inputs unrecoverable. The commit above is master's head, and all 39 files match the recorded hashes.
- **Recovery.** `python3 -I tools/gematria_recover_inputs.py <dir>` re-fetched all 46 files: 46 matched, 0 mismatched.
- **End-to-end check.** The frozen confirmatory script was re-run on the *recovered* inputs (2 min 41 s). Its output is **byte-identical** to the recorded `confirmatory_run.json` (sha256 `c381f42d5cc4049eca3e0887d99acd8edd8975ef831f8b2b6a2b7c236a01b5c3`). The chain from public commits to verdict is now shown to be closed. This is still a computational reproduction, not an independent replication (GEM-IR stays open).
- **The local zip.** `SDBH_0.9.4_GEMATRIA_002_inputs.zip` (sha256 `6545bfca…1692`) checks clean against its SHA256SUMS. It was sent to the steward earlier. It is a convenience copy now, not the only one: the lock and the public commits are the durable record.
- **Temporary inputs.** Nothing was deleted.

**The LUX ORDO release.** The historical baselines are kept, and each change is logged in `tests/baseline/HISTORY.md`. The release state is in §6.

## 3. Canon nodes against the Editio (objectives 4–5)

This check is now a permanent test (`tests/concordia.test.mjs`, last test). It covers:

- **Extracts.** All 23 Editio extracts appear verbatim in the pinned source (`Editio_Concordia_rev3.md`, sha256 `9ec2748e…2407`). The only text not from the source is the column labels the extractor adds ("Limits kept with it:", "In practice:" and the like).
- **Citations.** All 22 Codex-canon nodes and 26 Codex-canon edges cite an extract marked CANON.
- **Glosses.** Each gloss either opens with the canon's own sentence or is one of three named editorial summaries:
  - `cu:canon`: a description of the collection;
  - `cu:divine-family`: the member list, condensed;
  - `cu:agape`: "love" plus the symbol's practice line.

  Each of the three is faithful to its source, but none is the canon's own wording. Any new paraphrase will fail the test until it is named.
- **Older entries.** The earlier LUX ORDO and CODEX SOPHIA entries keep their labels, which an existing test checks. Nothing was relabelled.

## 4. CU-R10: the evidence so far (objective 7)

| Form | Wording after "…out of love" | Where it appears |
|---|---|---|
| A | ". The embodiment is real, not a disguise, and it opens the way to restored relationship." | The ratified list of 10 Dec and Master Edition §2.3, both as reported by the Editio; Editio rev. 3 (canon table and Liber II) |
| B | "; the embodiment is real and opens the way to restored relationship" | The canon registry Doc of 10 Dec (`research/uploads-2026-12-10d`, sha256 `687e925f…`); the quotation in the steward's CU-R09 message |

- **Searches that found no other witness.** Neither Dropbox nor Drive returned a copy of the sentence. The Master Edition is a Claude Docs document, and its revision history cannot be reached from here.
- **What still needs the steward.** Which form the steward wrote first, and whether B is a deliberate shortening or a slip.
- **What governs meanwhile.** Form A, the ratified list's wording (as the Editio already holds). Nothing here changes that.

## 5. Candidates recorded, not adopted

- **Sphere II, Temple of the Flesh.** The review suggests Liber III Sophia and Liber IV Syzygy, for embodiment, life, wisdom and relationship.
- **Sphere III, Stones of the Ancestors.** The review suggests a gateway across several volumes of history rather than a single Liber.
- **The review's triad.** "Codex / Cathedral / Nexus" with OMNIS · VERITAS · GEOMATRIA · PRAXIS is an editorial framing, not a decision.

Each awaits the steward's word. RD-006 already says the overlay is editorial and revocable.

## 6. Release manifest (objective 8)

| Component | State |
|---|---|
| LUX ORDO OS | commit `5fa69a0`. 107 data tests and 76 browser checks pass. Published as artifact version 13. |
| Graph | 317 nodes, 491 edges. The 295 / 462 v1.0 baseline is unchanged under its own test. |
| OMNIS mythos | 163 tests pass. This record and the input lock are committed with it. |
| GEMATRIA_002 | Verdict NEGLIGIBLE. Run hash `c381f42d…` was reproduced twice: in place, and from the recovered inputs. |
| Editio Concordia rev. 3 | sha256 `9ec2748e…2407`, 60,011 bytes, in `corpus/supplement-2026-12-11`. |
| Remote | Nothing pushed, per the steward. |

## 7. Correction notices on earlier records

Two earlier records say "reproduced byte for byte" in a way that could be read as independent replication:

- `canon/RATIFICATION_RECORD_001.md`, the rationale for RD-003;
- `research/proposals/LUX_ORDO_CODEX_ARCHITECTURE_2026-12-11.md`, the fact-check table.

Both are left as written. `GEMATRIA_002_VERIFICATION.md` §5 governs how they are read: a computational reproduction, not an independent replication. RD-003 still stands, since its substance (a verified negative finding) is unaffected.

## 8. Unresolved-question register

| ID | Question | Owner | Standing |
|---|---|---|---|
| CU-R09 | Candidate Christos phrasings | Steward | Reserved |
| CU-R10 | Which attested form came first (§4) | Steward | Evidence gathered |
| DI-Q01–Q08 | The divine mysteries | None. Open on purpose | Open |
| RD-006a | A gateway for Sphere II | Steward | Candidate (§5) |
| RD-006b | A gateway for Sphere III | Steward | Candidate (§5) |
| GEM-IR | Independent replication of GEMATRIA_002: another person, machine or implementation | Anyone | Open; the inputs are now recoverable for it |
| ED-Q | The Grandfather; is the Infinite Table the Open Table? | Steward | Open |
| — | Quinque Fundamenta, Lex texts, Concordia Canonica, the consolidated declaration | Steward | Unratified |

*Veritas non possidetur. Mysterium non clauditur.*

---

## Update (11 December 2026, later): the steward's ratification

These entries in §8 were settled by the steward in `canon/RATIFICATION_RECORD_002.md`. The entries above are left as written.

- **CU-R10: closed.** The ratified wording governs, and the shorter form is a variant.
- **New in the register:**
  - **LL-Q.** Whether Liber III Sophia, VIII Gnosis and X Praxis get laws of their own. Their candidate lines stay candidates. Owner: the steward.
  - **CC-D.** Whether the organisational part of Concordia Canonica becomes a DECISION. Owner: the steward.
