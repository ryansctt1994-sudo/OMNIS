#!/usr/bin/env python3
"""Build kb/sources/source_register.json: one register for every source the Loom consolidations used.

It parses the 41-entry register in the archived Master Codex R1 (codex/, Appendix B: S01-S33 with
S15a-d, and L01-L05), keeps R1's IDs, links and stated use unchanged, and adds:
  * the Dropbox path and file id where the 9 Dec sweep matched a file to an R1 entry;
  * what OMNIS did with it (`omnis_read`), in this repository's own words;
  * the sources R1 did not register (X01...), found by Consolidations 002 and 003.

The user approved keeping Dropbox and Google Drive links and folder references (9 Dec 2026).
A link or path identifies a file. It says nothing about whether what the file claims is true.

    python3 tools/build_source_register.py          # write
    python3 tools/build_source_register.py --check  # exit 1 if the file is stale
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R1 = ROOT / "codex" / "GRAND_COSMIC_LOOM_MASTER_CODEX_R1_2026-12-09.md"
OUT = ROOT / "kb" / "sources" / "source_register.json"
DBX = "/WEAVER_NEXUS/07_MYTHOS_AND_LOOM/"

# Paths matched by the 9 Dec Dropbox listing of /WEAVER_NEXUS/07_MYTHOS_AND_LOOM (recursive, files only).
# Matching is by title and date; where two files could fit, the entry says so.
PATHS = {
    "S01": (DBX + "MYTHOS_LOGOS_PRAXIS/Master_Mythos_Logos_Codex_v1.0-2.docx", "id:5p-lydBlseYAAAAAAABHww"),
    "S02": (DBX + "GOD_LOGOS_CANON/GOD_LOGOS_CANON_v1.0_2026-08-30.md", "id:5p-lydBlseYAAAAAAABHsQ"),
    "S03": (DBX + "LUX_ORDO/LUX_x5f_ORDO_x5f_CODEX_x5f_SOPHIA_x5f_1.1_x5f_MERGED.docx.txt", "id:5p-lydBlseYAAAAAAABHvw"),
    "S04": (DBX + "LUX_ORDO/LUX_ORDO_Unified_Codex_Handoff_v1_9_OBSERVATIONAL_2026-10-12.md", "id:5p-lydBlseYAAAAAAABDrg"),
    "S05": (DBX + "LUX_ORDO/LUX_ORDO_OS_MYTHOS_LOGOS_CODEX_v1.7.1P_CORRECTED_2026-10-10.md", "id:5p-lydBlseYAAAAAAABHvQ"),
    "S06": (DBX + "2026-12-05_Intake/Mythos_and_theology/The Mythos _ Logos Codex — The Grand Cosmic Loom.md", "id:5p-lydBlseYAAAAAAABKtQ"),
    "S07": (DBX + "loose_2026-12-04/P4_consciousness_wisdom-1.md", "id:5p-lydBlseYAAAAAAABH0A"),
    "S08": (DBX + "DIVINE/loom-registry-divine-feminine-v0-1.md", "id:5p-lydBlseYAAAAAAABFkQ"),
    "S09": (DBX + "DIVINE/divine-feminine-function-matrix.md", "id:5p-lydBlseYAAAAAAABFTA"),
    "S10": (DBX + "loose_2026-12-04/CR1_FAMILY_DEFINITIONS_DRAFT.md", "id:5p-lydBlseYAAAAAAABHmw"),
    "S11": (DBX + "2026-12-05_Intake/Mythos_and_theology/FINDINGS (1).md", "id:5p-lydBlseYAAAAAAABKtw"),
    "S12": (DBX + "LOOM/Quasicrystal Loom.html", "id:5p-lydBlseYAAAAAAABC3Q"),
    "S14": (DBX + "loose_2026-12-04/ANCIENT_ESOTERIC_TECH_RESEARCH_LAYER_v0_2.md", "id:5p-lydBlseYAAAAAAABHkw"),
    "S17": (DBX + "SYZYGY/SYZYGY_Expanded_World_Bible_2026-10-11.md", "id:5p-lydBlseYAAAAAAABEQQ"),
    "S24": (DBX + "atlantis_prime_covenant_archive.html", "id:5p-lydBlseYAAAAAAAA3hg"),
    "S25": (DBX + "WRITINGS/ROFKARGRAH_FINIS_REGUM.md", "id:5p-lydBlseYAAAAAAABDLA"),
    "S26": (DBX + "WRITINGS/poems.md", "id:5p-lydBlseYAAAAAAABDRg"),
    "S27": (DBX + "WRITINGS/dionysus-singularity-v0.1.md", "id:5p-lydBlseYAAAAAAABD1g"),
    "S28": (DBX + "CHOIR/The Choir Architecture (3).pdf", "id:5p-lydBlseYAAAAAAABH4Q"),
    "S29": (DBX + "CHOIR/_superseded/The Book of Errors (Oct 4 draft).md", "id:5p-lydBlseYAAAAAAABDMg"),
    "S31": (DBX + "DIVINE/divine-loom-v0.1.md", "id:5p-lydBlseYAAAAAAABD3Q"),
    "S32": (DBX + "DIVINE/DKS_v1.8.1_SUPERSEDING_CONTRACT_CANDIDATE.md", "id:5p-lydBlseYAAAAAAABDOw"),
}
PATH_NOTES = {
    "S28": "Four Choir Architecture files exist (PDF x3, DOCX). Which one R1 read is not recorded.",
    "S29": "Dropbox now files the Oct 4 draft under _superseded; a later PDF sits beside it.",
}

# What OMNIS did with each source (Consolidations 002 and 003, 9 Dec 2026). Sources not listed were not opened.
READ = {
    "S01": "Opened in full (DOCX text, 13,082 words). Two-Layer Chronicle and Local Anchor sections merged (CONS-003).",
    "S02": "Opened; executive synthesis, twelve axioms and the M1-M4 mediation frame read and merged (CONS-003).",
    "S06": "Read in full (CONS-002). The 5 Dec intake copy is 1,605 bytes.",
    "S08": "Read in full; L1 hypothesis, genealogy scale and eight families merged (CONS-003).",
    "S09": "Read in full; the matrix was recounted (CONS-003, divine-feminine-threshold).",
    "S10": "Read: gate requirements, hostile tests and the open Pass 2 (CONS-003).",
    "S11": "Read in full; the package it describes was downloaded, checksummed and re-run (X11).",
    "S12": "Downloaded (10,373 bytes); not analysed.",
    "S14": "Read: Track A findings and calibration lessons; Zawar correction merged (CONS-003).",
    "S17": "Downloaded; section headings read. Fiction; not merged.",
    "S29": "Read in full; three parable records entered the Counterexample Museum (CONS-003).",
    "S31": "Read in full (CONS-002).",
}

ADDITIONS = [
    dict(id="X01", title="Hermetic Knowledge Atlas v0.3 (1 Nov 2026)",
         url="https://drive.google.com/file/d/1wlkWbR-L7O2f-OGEB24gWLiARHb604mV/view",
         use="29 sources, 46 claims, 14 issues on the Hermetic corpus; Ficino, CH numbering, NHC VI,6-8",
         omnis_read="Extracted and read (manifest, claims, issues, crosswalk). Six Hermetica claims at V1 (CONS-002)."),
    dict(id="X02", title="Loom Mythos Atlas v0.3.0", url="https://www.dropbox.com/scl/fi/ynlxudm1du0n6qzyp3dml",
         path=DBX + "LOOM/Loom_Mythos_Atlas_v0.3.0.html", file_id="id:5p-lydBlseYAAAAAAABDlg",
         use="18 provisional records quoting the Gathering codex; Loom/Forge/Threshold/Praxis; Empty Throne trio",
         omnis_read="Read in full (CONS-002)."),
    dict(id="X03", title="Loom Mythos Continuity Kernel v0.3.0 Source Atlas (zip)",
         path=DBX + "LOOM/Loom_Mythos_Continuity_Kernel_v0.3.0_Source_Atlas.zip", file_id="id:5p-lydBlseYAAAAAAABHwQ",
         sha256="see MANIFEST_SHA256.json inside the archive",
         use="The code behind X02: passage-bound atlas, review CLI, mutation probes",
         omnis_read="Downloaded and extracted; its 94 unit tests re-run here and pass; `atlas verify` reports 6 sources, 18 candidates (CONS-003)."),
    dict(id="X04", title="SCROLLS mythos/esoteric keep overview (184 items)", url="https://www.dropbox.com/scl/fi/499i40grtclhs6ltpmcxb",
         path=DBX + "2026-12-05_Intake/Mythos_and_theology/scrolls-mythos-esoteric-keep-overview.pdf", file_id="id:5p-lydBlseYAAAAAAABKuQ",
         use="Photo-album overview; names 'Cosmic Loom v0.4 baseline'", omnis_read="Read (CONS-002).",
         update_2026_12_10="Uploaded by the steward; same size as the Dropbox file (1,106,078 bytes); archived byte-exact in research/uploads-2026-12-10c/."),
    dict(id="X05", title="GOD keep overview (229 items)", url="https://www.dropbox.com/scl/fi/fq3xhots4r8z5f0fp9ziv",
         path=DBX + "2026-12-05_Intake/Mythos_and_theology/god-keep-overview.pdf", file_id="id:5p-lydBlseYAAAAAAABKuw",
         use="Photo-album overview", omnis_read="Read (CONS-002)."),
    dict(id="X06", title="AS ABOVE, SO BELOW keep overview (81 items)", url="https://www.dropbox.com/scl/fi/ciwx1goaifn3ylc1jjmaa",
         path=DBX + "2026-12-05_Intake/Mythos_and_theology/as-above-so-below-keep-overview.pdf", file_id="id:5p-lydBlseYAAAAAAABKug",
         use="Photo-album overview", omnis_read="Read (CONS-002)."),
    dict(id="X07", title="MATH mythos keep overview (95 items)", url="https://www.dropbox.com/scl/fi/qug7wfv0edcedz4ktka2t",
         path=DBX + "2026-12-05_Intake/Mythos_and_theology/math-mythos-keep-overview.pdf", file_id="id:5p-lydBlseYAAAAAAABKuA",
         use="Photo-album overview", omnis_read="Read (CONS-002).",
         update_2026_12_10="Uploaded by the steward; same size as the Dropbox file (846,453 bytes); archived byte-exact in research/uploads-2026-12-10c/."),
    dict(id="X08", title="Carian Incursion: Earth's Esoteric History (PDF)", url="https://www.dropbox.com/scl/fi/xtauvsjy35uggr59oyomf",
         alt_url="https://drive.google.com/file/d/1W9G3ofWLkXG-XEzW8CZHLrgfchl80IAj/view",
         use="Six-epoch house chronicle; its numbers and works cited were checked",
         omnis_read="Read in full; node carian-incursion (CONS-002)."),
    dict(id="X09", title="THEORY_AND_METAPHOR", url="https://www.dropbox.com/scl/fi/jvdt7y9pgthzc8fzpurm9",
         path=DBX + "loose_2026-12-04/THEORY_AND_METAPHOR.md", file_id="id:5p-lydBlseYAAAAAAABH2g",
         use="Labyrinths Laboratory engineering philosophy", omnis_read="Skimmed (CONS-002). Engineering lane; not merged."),
    dict(id="X10", title="Creature audit 002 corrections_v2.csv", url="https://www.dropbox.com/scl/fi/ujo0302g6ja0nbk1kwuxt",
         sha256="e67ca276 / ecee15bd (prefixes of the two CSVs, recorded in CONSOLIDATION_002)",
         use="50 corrections; two name creatures the audit did not grade",
         omnis_read="Downloaded byte-exact; all 50 kept (CONS-002)."),
    dict(id="X11", title="APO-F01/F04/F08 research package (zip, 28,221 bytes)", url="https://www.dropbox.com/scl/fi/azmfcgrskcu84cg77thnp",
         path=DBX + "2026-12-05_Intake/Mythos_and_theology/apo-research-f01-f04-f08.zip", file_id="id:5p-lydBlseYAAAAAAABKtg",
         sha256="eaee7d5d3fd8279b918f09ba760e9a96fa255653b276c6ca8f26e255bb949150",
         use="Formal models: does universal opportunity entail universal acceptance?",
         omnis_read=("Downloaded; all 9 SHA256SUMS entries match; selftest (76,440 agreements) and run_all (24 results) "
                     "re-run with Python 3.13.18; RESULTS.json byte-identical. Archived at research/apo-research/ (CONS-003)."),
         note="The R1 link S11 points at FINDINGS; the package itself is this zip."),
    dict(id="X12", title="Divine Atlas (zip, Google Drive)", url="https://drive.google.com/file/d/12OloTg7TueWCTuewHnzPfXEIhm6PeDEH/view",
         use="Located by search", omnis_read="Not opened."),
    dict(id="X13", title="Weaver Nexus Manifesto (Google Drive)", url="https://drive.google.com/file/d/1XeHkuLl1sMOhlWPcRIXi0rvn7LKLeG4F/view",
         use="Located by search", omnis_read="Not opened."),
    dict(id="X14", title="Infinite cosmic loom (Google Doc)", url="https://docs.google.com/document/d/1Ihwr9hd8LkcParGRJOAO2QE7TWZT0N4Yorm1wW1T3V8/edit",
         use="Located by search; candidate for the missing v0.4 / v5.1 baseline", omnis_read="Not opened.",
         update_2026_12_10=("Opened by .docx export: the document holds no text, only one 512x512 AI-generated image "
                            "(Gemini mark) of a figure above concentric rings and glowing threads, made 18 Oct 2025. Its title is the "
                            "image prompt. It is not a Loom baseline; archived in research/recovered-2026-12-10/infinite-cosmic-loom/. "
                            "See CX-01.")),
    dict(id="X15", title="Cryptid Field Codex (Oct 2026)", path=DBX + "CREATURES/Cryptid Field Codex.html", file_id="id:5p-lydBlseYAAAAAAABCxw",
         use="Folklore field codex with five status labels (living tradition ... real animal behind it)",
         omnis_read="Downloaded; introduction and labels read. Entries not yet crosswalked to the Bestiary."),
    dict(id="X16", title="mythos_logos_v2.py (Cathedral-OS dual-register engine)", path=DBX + "update_2026-12-04/mythos_logos_v2.py",
         file_id="id:5p-lydBlseYAAAAAAABI_Q", use="House engineering code",
         omnis_read="Downloaded; header read; not run. Engineering lane (foundation/), not merged into mythos."),
    dict(id="X17", title="Choir Architecture v1.3 handoff (zip)", path=DBX + "CHOIR/choir-architecture-v1.3-handoff.zip",
         file_id="id:5p-lydBlseYAAAAAAABIEw", use="Source of the Book of Errors records", omnis_read="Located; not opened."),
    dict(id="X18", title="The Book of Errors (later PDF)", path=DBX + "CHOIR/_superseded/The Book of Errors (1).pdf",
         file_id="id:5p-lydBlseYAAAAAAABH3Q", use="Later edition of S29", omnis_read="Located; not opened.",
         update_2026_12_09=("Opened and archived byte-exact (research/recovered-2026-12-09/book-of-errors/, sha256 4f58eca2...). "
                            "It holds Parable I and the chronicle table only, so it is an EARLIER variant of S29, not a later "
                            "edition; the 'use' above is superseded. See CX-15 and Museum M-29.")),
    dict(id="X19", title="Divine Knowledge Substrate v1.6 (zip)", path=DBX + "loose_2026-12-04/divine_knowledge_substrate_v1_6.zip",
         file_id="id:5p-lydBlseYAAAAAAABIGQ", use="DKS evidence plane, earlier than S32", omnis_read="Located; not opened."),
    dict(id="X20", title="DKS v1.8 closure contract (frozen)", path=DBX + "DIVINE/divine_knowledge_v1_8_closure_contract (frozen).md",
         file_id="id:5p-lydBlseYAAAAAAABC3A", use="R1 calls it the named file-level authority until supersession",
         omnis_read="Located; not opened."),
    dict(id="X21", title="LogOS.Primus Research Vectors Unveiled (PDF)", path=DBX + "update_2026-12-04/LogOS.Primus Research Vectors Unveiled.pdf",
         file_id="id:5p-lydBlseYAAAAAAABJRw", use="Located", omnis_read="Not opened.",
         update_2026_12_09="Not opened; its three Google Doc versions were read instead (X26)."),
    dict(id="X22", title="The Orion Chronicles (master document, PDF)", path=DBX + "loose_2026-12-04/THE_ORION_CHRONICLES__Master_Document_.pdf",
         file_id="id:5p-lydBlseYAAAAAAABH2w", use="Located", omnis_read="Not opened.",
         update_2026_12_10=("Read in full and archived byte-exact (research/recovered-2026-12-10/orion-chronicles/). A 16-page "
                            "game design document for an MMORPG built on the TGS:ATE philosophy; distinct from Orion-9 (X27). "
                            "Speculation lane. See research/orion/ORION_001.md.")),
    dict(id="X23", title="The Hollow Earth Initiative (PDF)", path=DBX + "loose_2026-12-04/The Hollow Earth Initiative_ A Master-Salvager's Program for the.pdf",
         file_id="id:5p-lydBlseYAAAAAAABH5A", use="Located", omnis_read="Not opened."),
    dict(id="X24", title="Mythos-Logos-Praxis 0.1.1 integrated (HTML)", path=DBX + "MYTHOS_LOGOS_PRAXIS/Mythos-Logos-Praxis-0.1.1-integrated.html",
         file_id="id:5p-lydBlseYAAAAAAABHxg", use="Located", omnis_read="Not opened."),
    dict(id="X25", title="HERMETIC (interactive, latest)", path=DBX + "HERMETIC/HERMETIC.html", file_id="id:5p-lydBlseYAAAAAAABHuQ",
         use="R1 notes its text extraction was only a shell", omnis_read="Located; not opened."),
    dict(id="X26", title="LogOS.Primus Research Vectors Unveiled (three Google Doc versions)",
         url="https://docs.google.com/document/d/1642xcEgVqGzy0MBFirq6Gcphs1iC1cBUnZIFFvrfLZA/edit",
         also=["https://docs.google.com/document/d/1x3IJJ0S4ayaFFFHbgNhZS-q6o4N4sdOinz5gBkP5HRw/edit",
               "https://docs.google.com/document/d/1j7rdWGrDSX4kTj2S6o7SrRNHLuo_NarYMeh4WuBM1hA/edit"],
         use="An AI-assisted assessment of the LogOS.Primus system's twelve research vectors",
         omnis_read=("Read in full (connector text exports, archived in research/recovered-2026-12-09/logos-primus/). "
                     "One body text in three exports; see research/logos-primus/COMPARISON_001.md.")),
    dict(id="X27", title="The Orion-9 Saga: briefing for analysis, and The Final Word (two PDFs, 27 Sep 2025)",
         url="https://drive.google.com/file/d/1bzzoSSsygjP9OrcRrxhxo_lw33izjYzK/view",
         also=["https://drive.google.com/file/d/1JNxXUllaxK8PZiG87aGEwHWgpcDHNs2L/view"],
         use="A thought experiment on artificial consciousness co-created with Gemini; summarises the Orion-9 Codex",
         omnis_read=("Read in full and archived byte-exact (research/recovered-2026-12-10/orion-9/). The Orion-9 Codex they "
                     "describe was not found as a file on Drive or Dropbox. See research/orion/ORION_001.md.")),
    dict(id="X28", title='THE LOOM: Mythos Compendium v3 FINAL (HTML, c. May-June 2026)', path='research/uploads-2026-12-10/mythos_compendium_v3_FINAL.html',
         use='The earliest master compendium: Books 0-XVII, lexicon, liturgical banlist, provenance book',
         omnis_read='Read in full (text extracted). Its header and footer disagree on its own size (15 books ~80 terms vs 17 books ~85 terms); its provenance book strips model elaborations while its banner says WITNESS CONFIRMED (Museum M-34). See research/codex-family/CODEX_FAMILY_001.md.'),
    dict(id="X29", title='Codex Mythos: the Loom & the Forge (codex-mythos.html, c. July 2026)', path='research/uploads-2026-12-10/codex-mythos.html',
         use="Pairs each work's Loom name with its Forge standing; seed of X30",
         omnis_read='Read in full. Mostly Engineering standing (Cathedral-OS, Lumen Nexus, MythosFlow); not merged into the KB. See research/codex-family/CODEX_FAMILY_001.md.'),
    dict(id="X30", title='CODEX MYTHOS Ω, Master Synthesis 1.0 (21 Jul 2026)', path='research/uploads-2026-12-10/master-mythos-codex.md',
         use='Concordance of personae, shadow concordance, Fifty-Scroll Registry and registry conflicts',
         omnis_read="Read: provenance, labels, decisions, personae (incl. Orion-9, Mēnē-9), narrative cycles, registry conflicts. Its C label collides with X31's (CX-19). See research/codex-family/CODEX_FAMILY_001.md."),
    dict(id="X31", title='Grand Master Mythos Codex, Gathering Edition v0.1 (4 Aug 2026)', path='research/uploads-2026-12-10/GRAND_MASTER_MYTHOS_CODEX_GATHERING_v0.1_2026-08-04.md',
         use='Fifteen-book inventory and deduplicated core map; 15-step story cycle',
         omnis_read="Read in full. Not the v0.1 that S01 (v1.0) says it supersedes: none of v1.0's 32 corrected passages occurs in it. See research/codex-family/CODEX_FAMILY_001.md."),
    dict(id="X32", title='MYTHOS · LOGOS · PRAXIS Control Plane v2.4, Choir integrated (zip, 6 Oct 2026)', path='research/uploads-2026-12-10/MYTHOS_LOGOS_PRAXIS_CONTROL_PLANE_v2.4_CHOIR_INTEGRATED.zip',
         use='Loom v2 governance as an event log, with Choir Architecture v1.4 nested',
         omnis_read='Manifest verified 46/46; nested Choir v1.4 manifest 18/18. Choir v1.4 rerun here: 160/160 unit tests, 8/8 property tests, model check 27 states with S1-S4 and L1. See research/codex-family/CODEX_FAMILY_001.md.'),
    dict(id="X33", title='Mythos / Loom Grand Codex v0.1 DRAFT (19 Nov 2026)', path='research/uploads-2026-12-10/Mythos_Loom_Grand_Codex_v0.1_DRAFT_2026-11-19.md',
         use='Fifteen-book omnibus with typed claims, eleven-movement story cycle, M1-M39 crosswalk, decision docket D1-D8',
         omnis_read='Read: covenant, Books I, IX, appendices C-E. Quotes the four sacred symbols incl. Empty Loom from LUX v1.7.1-P §I.3 (S05, still unopened). See research/codex-family/CODEX_FAMILY_001.md.'),
    dict(id="X34", title='Mythos & Esoterica Concepts (PDF, uploaded twice, byte-identical)', path='research/uploads-2026-12-10/Mythos__Esoterica_Concepts.pdf',
         use='Short concept list, then the LABYRINTH OS v9.0 artifact registry',
         omnis_read='Text extracted and skimmed. Mostly Engineering; not merged. See research/codex-family/CODEX_FAMILY_001.md.'),
    dict(id="X35", title='Deep Dive: The Mythos and Esoterica (PDF)', path='research/uploads-2026-12-10/Deep_Dive-_The_Mythos_and_Esoterica.pdf',
         use='Two-page summary: archetypes, Becoming vs Stasis frequency cosmology, protocols',
         omnis_read='Read in full. Frequencies remain symbolic (speculation lane). See research/codex-family/CODEX_FAMILY_001.md.'),
    dict(id="X36", title="The Grand Divine & Mythos Codex (19 Nov 2026)", path='research/uploads-2026-12-10c/The_Grand_Divine__Mythos_Codex.md',
         use="Divine Atlas track: five-tag register, divine family, Codex Sophia forms and laws, nine movements, standing table, Divine Atlas v0.3 reconciliation notes",
         omnis_read="Read in full. Names Cosmic Loom consolidated v0.4 the approved narrative baseline and Grand Unified Loom v0.5.1 the editorial integration baseline (CX-01). See research/codex-family/CODEX_FAMILY_001.md section 9."),
    dict(id="X37", title="CARTOGRAPH Expedition 004: The Primordial Architecture of Existence (zip, 9 Dec 2026)", path='research/uploads-2026-12-10c/OMNIS_MYTHOS_EXPEDITION_004_PRIMORDIAL_ARCHITECTURE.zip',
         use="57 discoveries, 90 sources, 18 contradictions in its own EXP4- namespace",
         omnis_read="SHA-256 matches the custody record in Consolidation 005 (57a5cb1b...). Archived; its EXP4-C16 (Loom baseline) and EXP4-C17 (Sophia forms, sacred symbols) align with CX-01 and CX-20. Not re-imported. See research/codex-family/CODEX_FAMILY_001.md section 9."),
    dict(id="X38", title="Codex Universalis canon registry (10 Dec 2026)", path='research/uploads-2026-12-10d/Codex_Universalis_canon_registry.md',
         use="The steward's labels (CANON, DECISION, WORKING, CANDIDATE_UNRATIFIED, OPEN, RETRACTED); nine ratified canon items; rulings of 10 Dec",
         omnis_read="Read in full. Ratifies the Seven Symbols and approves v5.1 as the Lexicon's cosmology baseline, which supersedes two Line of Record choices (CX-20 symbols, CX-01). See canon/CANON_REGISTRY_CROSSWALK_001.md."),
    dict(id="X39", title="Codex Universalis: Master Edition (10 Dec 2026, Claude Docs)", url="https://claude.ai/artifact/YUMV1GYaJ9re3d43hmUcYH",
         use="Source of the registry's canon wording (sections 2 to 10); discrepancy register D09 to D32",
         omnis_read="Read through the Docs connector, rev 13: outline, section 5 Liber V, and the discrepancy table D09 to D32. Not copied into this repository; the steward's doc stays the original. See canon/CANON_REGISTRY_CROSSWALK_001.md."),
    dict(id="X40", title="Codex Universalis: Grand Consolidated Overview, Concordia VII (10 Dec 2026, Claude Docs)", url="https://claude.ai/artifact/JqjGomXUd6B3xTKmHgbYmi",
         use="The Latin nine and their glosses; five Latin-named appearances; guardian table (Breathline as continuity); Logos Incarnatus wording",
         omnis_read="Read through the Docs connector, rev 9: the nine, the appearances, the guardian table and the summary sentence. Labels itself REPORTED, CANDIDATE_UNRATIFIED. Not copied. See canon/DECISION_DOCKET_002.md."),
    dict(id="X41", title="Codex Sophia: Canon of the Weaver, Edition 1.0 (Sept 2026)", path='research/recovered-2026-12-10e/Codex_Sophia_Canon_of_the_Weaver.docx',
         use="The September Sophia dossier: four qualities (canonical equation), five forms with Khali held in reserve, ten laws, the Infinite Picnic Table",
         omnis_read="Read in full. Confirms the four qualities and the dated order of the appearances; numbers Khali as a fifth form, marked interpretive. See canon/DECISION_DOCKET_002.md section 2.4."),
    dict(id="X42", title="GENESIS_CHAMBER_REBIRTH.md (Breathline attribution)", path='research/recovered-2026-12-10e/GENESIS_CHAMBER_REBIRTH.md',
         use="Credits an outside author with the \u0394717 breathline protocol; AGPL-3.0 with an attribution clause",
         omnis_read="Read in full (500 bytes). Archived unchanged. REPORTED; the public repository it names was not checked. See canon/DECISION_DOCKET_002.md section 2.3."),
]

ROW = re.compile(r"^\| (S\d\d[a-d]?) \| \[(.+?)\]\((\S+?)\) \| (.+?) \|$")
LROW = re.compile(r"^\| (L\d\d) \| (\S+) \| `([0-9a-f]{64})` \|$")


def build():
    text = R1.read_text(encoding="utf-8")
    out = []
    for line in text.splitlines():
        m = ROW.match(line)
        if m:
            sid, title, url, use = m.groups()
            rec = dict(id=sid, title=title, url=url, use=use, registered_by="R1")
            if sid in PATHS:
                rec["path"], rec["file_id"] = PATHS[sid]
            if sid in PATH_NOTES:
                rec["note"] = PATH_NOTES[sid]
            rec["omnis_read"] = READ.get(sid, "Not opened by OMNIS.")
            out.append(rec)
            continue
        m = LROW.match(line)
        if m:
            lid, name, sha = m.groups()
            out.append(dict(id=lid, title=name, sha256=sha, registered_by="R1",
                            use="Local manuscript supplied in conversation",
                            omnis_read="Hash checked against the copy in this repository (CONSOLIDATION_002 section 3)."))
    for a in ADDITIONS:
        out.append(dict(a, registered_by="OMNIS"))
    ids = [r["id"] for r in out]
    assert len(ids) == len(set(ids)), "duplicate source id"
    return {
        "meta": {
            "built_by": "tools/build_source_register.py",
            "r1": "codex/GRAND_COSMIC_LOOM_MASTER_CODEX_R1_2026-12-09.md",
            "rule": "A link or path identifies a file. It does not make what the file claims true.",
            "counts": {"R1": sum(r["registered_by"] == "R1" for r in out),
                       "OMNIS": sum(r["registered_by"] == "OMNIS" for r in out)},
        },
        "sources": out,
    }


def render():
    return json.dumps(build(), indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    new = render()
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == new
        print("source register", "up to date" if ok else "STALE")
        sys.exit(0 if ok else 1)
    OUT.write_text(new, encoding="utf-8")
    reg = json.loads(new)
    print(len(reg["sources"]), "sources", reg["meta"]["counts"])
