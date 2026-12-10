# Consolidation 005 — The Living Atlas

Status: proposed, unratified; first increment. Parent: 1a7a05eb4d5682e606d27785db23cad560937c4d (PR #16). Engineering excluded.

## Archive custody
ZIP CRC checks passed locally. SHA-256 of supplied archives:
- CARTOGRAPH Expedition 004: 57a5cb1b92eb27b9688da008948991715283cd1bd37af4b3a3a62f37929914ac
- Convergence 001: 9ae34c405bd872eba342693879c782d1f7a8cef24d2a80b5dc21c03d78bfd952
- CARTOGRAPH Expedition 005: cae9c15720cc168e093f96b42ace105c3b9479f5feb484710918c84c49038465

All eleven Expedition 004 members match Convergence's original_expedition_004 copies byte-for-byte. Expedition 005 embeds the exact Convergence ZIP. These are custody checks, not truth checks. Archive bytes not yet committed. Existing mythos/EXPEDITION_004.md is a separate Observatory lineage; do not overwrite it. Preserve native IDs within lineage namespaces. Do not equate verification ladders or promote AI agreement to evidence.

## Gates
Retain existing charter, graph, Museum, contradiction register and Observatory. Preserve CX-01, CX-03, CX-13, CX-17 and prior resolutions. Do not ratify taxonomy changes. Archive publication review, member manifest checks, import crosswalk, typed relationship projection, Museum integration, and full regression remain pending. VERITAS is an additive research validation contract, not a truth oracle. No automatic merge.

## Grand Integrity Audit 001 — current checkpoint

This checkpoint supersedes the initial status above without erasing its historical record. On the local fixture, archive verifier returned [10, 21, 6]; all 29 unique native textual members were compared directly against the Convergence and Expedition 005 ZIPs. Nine of those documents are committed remotely (all seven Expedition 005 documents and Convergence README and protocol); their Git blob hashes were checked against the local archive members. The remaining 20 native documents and three ZIPs are prepared in a separately supplied binary Git patch, not yet pushed. Do not count local fixture files as published research.

Local Python 3.13.5 unittest discovery in mythos/tools on the reconstructed research fixture returned 22 tests, OK. Hardened veritas.py blob c4098fb756b70ad05fc91bbd312df95e839fb1f5 and test_veritas.py blob 9c748e427ea2023d9547fd137943a07ea11d0ffe were re-fetched after commits and match tested files. All 17 VERITAS and five Expedition 005 tests passed. New checks enforce one colon per staging ID, no whitespace in ID components, no duplicate source IDs or citations, source requirements for evidence edges, and symmetric edge uniqueness except directional documented influence. The latter remains a proposed relationship requiring substantive source review; citation presence does not establish independent corroboration.

The last observed GitHub run 48441086489 ended in startup_failure. The last executed full legacy suite passed 97/98; the runtime-portability test correction has not yet been exercised in the full suite. Full legacy regression, remote archive import, relationship projection into the existing graph, Museum/Observatory integration and independent review remain open. No merge, no canonization and no Engineering changes.

## Observatory research view checkpoint

Expedition 005 is now exposed through observatory/cartograph.html, linked from index.html and museum.html. This is a read-only noncanonical projection, not a migration into the legacy graph or Museum. The existing one-edge-per-pair graph schema and generated kb.js are unchanged. The separate build_cartograph.py validates six native manifest entries, discovery and source projection, VERITAS relationships and original contradiction wording before writing cartograph.js. Use python mythos/tools/build_cartograph.py --check to detect a stale payload.

Local fixture execution under Python 3.13.5: 25 unittest cases passed (17 VERITAS, 8 Expedition 005), including freshness, native tampering rejection and unresolved relationship rejection; builder --check passed; archive manifest counts [10,21,6]. The builder, payload, page, updated test and staging status files match committed Git blob hashes. Chromium in-memory smoke test with the exact local page and payload (external stylesheet omitted, payload inlined) passed: 10 discoveries, 10 source links, 2 edges, 5 exhibits, lane and search filters, no JavaScript page errors. Direct file:// navigation was blocked by the browser environment, so deployed styling and complete navigation were not tested. No claim of remote deployment or full legacy regression.

Outstanding: remaining remote archive import, full legacy CI, cross-lineage graph migration, substantive review of source dependence and historical claims, and independent review. No canonical promotion or merge.

## Source dependence and manifest trust checkpoint

The separate source_dependencies.py auditor derives a report from the validated Expedition 005 payload. Ten native source IDs map to nine recorded bibliographic work groups and four hosting domains; EXP5-S005 and EXP5-S006 refer to different passages of the same Enneads translation. These groupings are provisional bibliographic metadata, not evidence weights. Distinct work groups or hosts do not imply independent corroboration. All ten source independence reviews and both relationship independence assessments are unassessed. No original source IDs or claims changed. The generated report is checked by the existing Expedition 005 regression suite and source_dependencies.py --check.

The Observatory builder now checks the SHA-256 of the original native manifest before trusting its listed member hashes. The pinned digest 6f22b5da5583e2788a5e7857255fb73332ac75da1016392bae357b5899fd4375 matches the local original manifest (Git blob ef5cf1137dc6d7aea6ed23155113367875981c02). The new test rejects a rewritten report accompanied by a rewritten manifest. This guards against changes to the native corpus and its checksum list together, not against a compromised verifier or malicious repository administrator. Intentional archival updates need an explicitly reviewed new lineage/version.

Local fixture Python 3.13.5 execution: 31 tests passed (17 VERITAS, 14 Expedition 005); builder and source dependency report freshness checks passed; original archive verification [10,21,6] passed. Committed source_dependencies.py (495235c3639c0bb408784b794e04a31eace526b8), generated dependency report (e8135d47d9a1c258961283f4d567ec3d9ef845b9), build_cartograph.py (e168ba2385431975deb288bcd0776bb52691c5c0), and test_cartograph_exp5.py (012c03316714975c284bc23dc2193f89b0e04e3c) match the executed local fixture. No claim of complete legacy regression or external source validation. GitHub run 48441914075 still showed startup_failure; no further speculative workflow changes. Remaining archive transfer, review, full CI and merge gates remain open.
