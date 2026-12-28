# Evidence reconciliation 001

Date: 27 December 2026. Scope: the figures in the consolidated progress report supplied on 27 December 2026 (the "Philosophia Magna" overview and the "Grand Research Convergence" directive). Method: each figure was checked against the local files in this workspace. Nothing was added or changed in the originals.

Labels: RECALCULATED (we recomputed it from a file here), HASH_VERIFIED (a file's sha256 matches its manifest), NOT_FOUND (no local file for the figure), CONFLICTS (a local file gives a different number), REPORTED (taken from the supplied report only).

## Results

| Figure in the report | Result | What was checked |
|---|---|---|
| 425 philosophical catalogue records | NOT_FOUND | No local file gives 425 as a catalogue count. observatory/kb.js has 140 nodes and 223 edges. dist/graph.json in lux-ordo-os reports 428 "extracts", a near but different number. Not identified as the same population. |
| 273 Research Atlas records | NOT_FOUND | No local count. |
| 530 cross-provider search candidates | NOT_FOUND | No local count. |
| 82 mapped research assets | NOT_FOUND | No local count. |
| 50/50 archive manifest hashes | CONFLICTS / partly reproduced | Recovery manifest RECOVERED_SOURCE_MANIFEST_002: 8/8 HASH_VERIFIED (sizes and sha256 match). Corpus manifests: archivum 2/2, handoff 18/18, supplement-2026-12-11 3/3, supplement 4/4, all OK. Opus Geminum snapshots: 12/12 md_sha256 match. Total checked here: 47 entries, 0 mismatches. The report's 50 is not reproduced; the 3 missing entries are unidentified. |
| 9 MAGNA experimental stages (R001–R009) | NOT_FOUND | No file names R001–R009 with traces. The string "R009" appears only in unrelated hash or data strings. |
| R009 recurring-concept experiment, Brier loss 0.13556 / 0.13365 / 0.08668; "36% lower loss" | NOT_FOUND, cannot recalculate | No saved experiment traces are present. The figure is REPORTED only. Recalculation was not possible. |
| 6,912 policy evaluations; 41,472 held-out predictions | NOT_FOUND | No trace files. |
| Liber II 4/10; Liber III 6/10 (report: 40% and 60%) | RECALCULATED | Opus Geminum checkpoint and snapshots: Liber II 4 chapters drafted (ch1–4); Liber III 6 chapters drafted (ch1–6). Consistent. Liber III ch7 is now a candidate draft (research/opus-geminum/drafts-2026-12-27/L3_ch7_rev1.md), so Liber III is 7/10 as a candidate, pending steward review. |
| Last green tests 167/167 | REPORTED, re-run pending | Last run in the prior session: 167 OK. Re-run after this work: see the test receipts in the commit message. |
| Commits pushed 30; existing PR #16 | RECALCULATED | Branch ccr-d2162b9b-13j3ia was pushed to origin on 27 December. PR #16 is an open draft against main (title "OMNIS Mythos: Discovery Sweep 001, knowledge base, instruments and Observatory"). Not merged. |

## Classification of the original evidence

- Original experiments (R001–R009): not located in this workspace. Cannot be classified.
- Trace recalculations: none performed. The R009 figure remains REPORTED.
- Independent reproduction: none.
- Hash checks: reproduced (see above), with one unresolved count difference.

## Unavailable evidence (recorded, not blocking)

- The 425 / 273 / 530 / 82 catalogue and atlas populations. Likely in a source not in this workspace (another session's repository, or the Drive/Dropbox material outside this workspace).
- R001–R009 experiment traces and the 6,912 / 41,472 result sets.
- The 3 archive manifest entries that the report counts beyond the 47 reproduced here.

## What this report does not do

It does not add the populations together. It does not promote any figure to canon. It does not treat REPORTED figures as verified. The R009 claim should not appear in any chapter until its traces are found.

## Update, 27 December 2026 (append-only)

The Drive search found more than this report recorded. The statements above remain true of the local workspace only.

- AURORA_R009 and BASA_R009 packages (Drive): located and extracted to a scratchpad folder as untrusted data. Zip hashes and manifest checks pass. Their code was not run. They are different experiments from the historical R009 (audit allocation and query selection). See research/renaissance/CLASSIFICATION_REGISTER_001.md.
- The historical R009 dual-memory traces: still not located.
- KNOWLEDGE_MASTER_INDEX (Drive): row ranges sum to about 285 before header removal; the atlas states 273. The exact total is not confirmed.
- Cosmic Loom Consolidated v0.4 (Drive): located (not previously recorded), not read.
- R009R (research/experiments/R009R): a new, pre-registered experiment on the same hypothesis. It does not reproduce the historical numbers.

## Update, 27 December 2026 (append-only, Renaissance II round)

- Cosmic Loom Consolidated v0.4 (Drive, pre-approval unified draft, 168,138 bytes): READ in full. Previously "located, not read". Source of GCL_EDITION_COMPARISON_001.
- Cosmic Loom Consolidated v0.5 (Drive, working draft, 177,978 bytes): READ in full. Its nine-movement and Roman-numeral structure is compared in GCL_EDITION_COMPARISON_001 (F-4, F-5).
- Approved GCL v0.4 (recorded hash prefix bd9fb286, 168,390 bytes): UNRECOVERED. Not among the located files.
- Grand Cosmic Loom v5.1: NOT FOUND (Drive title and full-text search). Not evidence that it does not exist.
- KJV Proverbs 8:30: SOURCE_CONFIRMED (the text was opened in a scratchpad copy of the public-domain KJV). Used in research/opus-geminum/drafts-2026-12-27/L2_ch5_rev1.md.
- Codex Book III section 10: one structural sentence located and cited (VERIFIED for that sentence only). The rest was not read through, and the family passages are not quoted.
- R010 (research/experiments/R010): pre-registered (e1ade5f) before any run; script committed (d02aa63) before the run; results d932065f… (results.json). Four pre-registered hypotheses supported with 98.75% bootstrap CIs. Simpler-method wins are reported; the sensitivity results and pairwise table are exploratory. Synthetic worlds only; no claim about real memory systems.
- Mythos test suite: 175 tests pass at this commit (170 before the R010 tests were added).

## Update, 27 December 2026 (append-only, Renaissance III round)

- R011 and R011B (PHRONESIS selection): pre-registered; all four primary hypotheses UNSUPPORTED in both runs. R011B used settings chosen on development seeds and fresh evaluation seeds. See `research/experiments/R011/REPORT.md`. Synthetic worlds only.
- Proverbs 8:30: Douay-Rheims, World English Bible and the UBS Semantic Dictionary of Biblical Hebrew v0.9.4 SOURCE_CONFIRMED. The dictionary files this occurrence of *'amon* under "skilled worker, artisan". The dispute among scholars stays open.
- Tertullian, *Against Praxeas* (chapters 1, 2, 6, 7, 27, 29, 30, in part), Irenaeus, *Against Heresies* I.1, *Corpus Hermeticum* I (Mead) and Boehme, *Dialogues on the Supersensual Life* (selected passages): SOURCE_CONFIRMED for the passages quoted. Boehme's larger works: not opened.
- Claim L2-5-06 (Skillful Making depends on the reading of Proverbs 8:30) is narrowed by Study 001, Finding A. Chapter 5 itself is unchanged.
- The Grand Divine Codex's nine movements match the Great Weaving (18 November) list in names and order (VERIFIED at list level). This says nothing about which came first.
