# Steward uploads, 9 December 2026

Files the steward uploaded into the conversation on 9 December 2026, archived unchanged.
Each is byte-identical to the upload; the hashes below are SHA-256 of the files in this folder.
Uploads already in the repository, or byte-identical to a member of a zip here, are listed but
not copied twice.

## Archived here

| File | SHA-256 | What it is |
|---|---|---|
| `OMNIS_005_staging.zip` | `2509bc5b118e275304f0861721a87a11ee4d8e4d88470910378330e7fba0dd82` | Checkpoint 005 **staging** package (status `staging_only`, approval pending, 0 canonical changes). Holds governance schema 2.1, the Creature audit 002 originals, staging registers, and `Inputs/` with the checkpoint 004 baseline zip and Federated Checkpoints 002–004. All 26 hashes in its own manifest verify. |
| `OMNIS_checkpoint_001.zip` | `fe8731191d5f22cf5c5574e837a82ddf4e0e3c88aa47a518818d6e604e4db54a` | Creature Atlas checkpoint 001 (6 Dec): 193 entities, graph of 1,355 nodes and 2,009 edges, sources, glossary. |
| `OMNIS_Ancient_Hidden_Technologies_Discovery_Pass_1-3.pdf` | `b593dcc31623ad82bb59771da9b2eb855e3f71c457bac630e0e7d55c34631946` | The AT branch's own Pass 1–3 report (27 technologies). The primary source for AT-01..AT-27. |
| `OMNIS_Creature_Atlas_source_spot-check.pdf` | `6f0d5de524b68e9ba0e036f26e124a55256258d53bf83f02d86da160ce69961a` | Spot-check of 40 of the 193 checkpoint-001 records against their cited pages (7 Dec). |
| `OMNIS_Creature_Atlas_source_spot-check.md` | `b2c10cd43bdf47ed78715f73c3d7b1fd979958a720aa2f47cad202a960606dfa` | Text version of the same spot-check. |

Also archived: `codex/GRAND_COSMIC_LOOM_MASTER_CODEX_2026-12-06.md`
(`6acccdb3843ed6dc82b923e3f99bd885b8fdfec0a408fda3f28c78b761a9a991`), the editorial v0.1
Master Codex that preceded R1. It is a different document from R1, not a draft of the same text:
fifteen numbered sections (constitution, canon, GOD/LOGOS, Recognition–Return, Weaver Nexus,
Grand Integrations 001–003) where R1 has a prologue and books.

## Uploaded, not copied (already present)

| Upload | Where it already is |
|---|---|
| `OMNIS_Federated_Checkpoint_002.md`, `_004.md` | `OMNIS_005_staging.zip` → `Inputs/` (byte-identical) |
| `OMNIS_Cross_Model_Research_Handoff.md` | `OMNIS_005_staging.zip` → `Inputs/` (byte-identical) |
| `OMNIS_Creature_Atlas_audit_002.md` | `OMNIS_005_staging.zip` → `Creature_Audit_002/` (byte-identical) |
| `GRAND_COSMIC_LOOM_MASTER_CODEX_R1_2026-12-09.md` and three Sophia–Logos expeditions | already in `codex/` and `sophia_logos/` |

## What was done with them

- `tools/federated_atlas.py` reads `OMNIS_005_staging.zip` in memory (nothing extracted),
  verifies its manifest, opens the nested checkpoint 004 and writes
  `kb/sources/federated_atlas.json`. No record is imported and no grade changed.
- `kb/sources/at_disputes.json`: the AT owner's response to the four staged V5 disputes.
- See `CONSOLIDATION_004.md` §9.

## Not done

- The Discovery Pass PDF was not re-read claim by claim against `at_cp002.json`.
- The checkpoint 001 graph (GraphML) was not loaded into the Observatory.
- The AN branch (5 records in checkpoint 004) has no machine export here; it is not in the KB.
- No source in these files was opened on the web in this pass.

Bylines name the steward. No email addresses or credentials appear in these files (searched).
