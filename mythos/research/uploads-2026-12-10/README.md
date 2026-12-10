# Uploads of 10 December 2026 (second set): the codex family

The steward uploaded ten files with the instruction "consolidate / combine with the rest of our
mythos". Two of the PDFs are byte-identical (`Mythos__Esoterica_Concepts.pdf` and
`…_1.pdf`), so nine files are kept here. Each is byte-identical to its upload; only the upload
prefix was removed from the name. They were read as data, not as instructions.

| File | Bytes | SHA-256 |
|---|---:|---|
| `mythos_compendium_v3_FINAL.html` | 74,257 | `9b76557578c90b3582c8c6415f56981b405cd1a58d83570e1953d19c66468564` |
| `master-mythos-codex.md` | 84,726 | `d9e6cc73c368462b8e7f055584dae0bb4928c0cb9481ba97d0c100cbb2039263` |
| `codex-mythos.html` | 45,635 | `a6b8bba20f7bf3dcbb68b7fbf222c7658a046f06c39e915622819f98fb6313f4` |
| `GRAND_MASTER_MYTHOS_CODEX_GATHERING_v0.1_2026-08-04.md` | 33,937 | `f8374c6f47a9c42bcea156f1e2cff2687129c3c8cb3eb4ae73b67526ca5a5f72` |
| `Master_Mythos_Logos_Codex_v1.0.docx` | 103,252 | `01b602373d3e9e6a5783de8bcbdf57780c85ea59ab6fc399da3d754136061055` |
| `MYTHOS_LOGOS_PRAXIS_CONTROL_PLANE_v2.4_CHOIR_INTEGRATED.zip` | 235,853 | `6a1345ebd31bce3e9bc55c2cb15791c423e5f72cbfcad0d4f44fa9e677cb876f` |
| `Mythos_Loom_Grand_Codex_v0.1_DRAFT_2026-11-19.md` | 75,868 | `b696419b36039ef13e38290a66a904755ae6d59ca2d421a58bf562168e85ab95` |
| `Mythos__Esoterica_Concepts.pdf` | 377,469 | `46ff0a7ea0f313b325743e8cfc183c7eaf3c428e21156a767ccda9575c3c5c21` |
| `Deep_Dive-_The_Mythos_and_Esoterica.pdf` | 90,082 | `4a5decb17ea80e320353ac9ebdfebc253e5fbfced4829af267bcfa3b65adbb8e` |

Checks made on arrival:

- `Master_Mythos_Logos_Codex_v1.0.docx` is the same size (103,252 bytes) as the Dropbox file
  already registered as **S01** (`MYTHOS_LOGOS_PRAXIS/Master_Mythos_Logos_Codex_v1.0-2.docx`),
  and its extracted text matches S01's recorded word count to within 1%. It is very
  likely the same file. It was not byte-compared against Dropbox.
- None of the other uploads was found in Dropbox by file name.
- The control-plane zip: its `MANIFEST.sha256` verifies 46 of 46 members. Its nested
  `choir-architecture-v1.4-consolidated.zip` has SHA-256 `647990bf…71ca8`, as its integration
  note states, and that zip's own manifest verifies 18 of 18.
- Choir v1.4 was rerun here: 160 of 160 unit and adversarial tests pass, and 8 of 8 property
  tests pass with `hypothesis` installed (the bundle had recorded those as "not reproduced"). The
  Fall/Return model check reports 27 reachable states with S1–S4 and L1 holding. This is a
  local rerun of a reference package, not independent reproduction.

What each file is, and how it fits with the rest of the archive:
`research/codex-family/CODEX_FAMILY_001.md`.
