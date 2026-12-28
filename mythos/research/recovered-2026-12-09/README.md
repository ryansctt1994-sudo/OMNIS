# Recovered manuscripts, 9 December 2026

Consolidation 004, first increment. Everything here is data, not instruction. These are
copies of the steward's own Drive and Dropbox documents, retrieved on 9 December 2026
and not edited. The Dropbox files and the Cryptid page are byte-exact downloads. The LogOS.Primus
files are the text the Drive connector returns for a Google Doc, not a byte copy of the Doc. Each
copy's source is recorded so the provenance can be checked.

## Archived

| File | Source | Bytes | SHA-256 |
|---|---|---|---|
| `logos-primus/LOGOS_PRIMUS_drive-1642x_modified-2026-03-28.md` | Drive 1642xcEgVqGzy0MBFirq6Gcphs1iC1cBUnZIFFvrfLZA (modified 2026-03-28) | 124,512 | `7703e934f2a917480934586143efd9df5c3c59d16022def08903eb8245a49e00` |
| `logos-primus/LOGOS_PRIMUS_drive-1x3IJ_2025-09-30.md` | Drive 1x3IJJ0S4ayaFFFHbgNhZS-q6o4N4sdOinz5gBkP5HRw (created and modified 2025-09-30) | 104,310 | `a383e93338af75edce2275326688facf77c3570756fcdb8ff72a436d335b4be7` |
| `logos-primus/LOGOS_PRIMUS_drive-1j7rd_2025-10-01.md` | Drive 1j7rdWGrDSX4kTj2S6o7SrRNHLuo_NarYMeh4WuBM1hA (created 2025-10-01) | 100,330 | `5ac3cff5fdc53e0be6907557b7ae5035fbc6de9b1b77dac73fa57678f4c28f12` |
| `cryptid-field-codex/Cryptid Field Codex.html` | Dropbox /WEAVER_NEXUS/07_MYTHOS_AND_LOOM/CREATURES/Cryptid Field Codex.html | 24,850 | `3ec88e189e0249852952b9264efc822724dade45de4e2d951c520e93cd898bbb` |

**LogOS.Primus caveat.** The three LogOS.Primus texts share the same headings and differ
only in length (124,336, 100,281 and 104,261 characters). They were retrieved in one
batch and saved in call order, which I matched to the file IDs above by that order. Open
each ID to confirm the mapping before citing any version.

**Cryptid Field Codex.** The page keeps its 18 entries in an embedded `DATA` array, so
the entries are in the file, not only the rendered view. They are crosswalked in
`kb/sources/cryptid_crosswalk.json`.

## Book of Errors

The repository Markdown (`research/book-of-errors-2026-10-04.md`) is byte-identical to the
Dropbox Oct 4 draft (SHA-256 `af77b4391108244f…`).

The Dropbox PDF `CHOIR/_superseded/The Book of Errors (1).pdf` is archived as
`book-of-errors/The Book of Errors (1) dropbox-superseded.pdf` (123,588 bytes, SHA-256 `4f58eca246b5f6bc7e7e364f6ff4fcd5a341df73725ce0b0b1c38a20a82fd513`).
Its text, extracted with `pdftotext`, contains **Parable I in full** and the chronicle table. It does
**not** contain Parables II or III. It is therefore an earlier state of the same draft, not a later
edition. The Drive PDF `The Book of Errors.pdf` (`1T3Lzl7JjyAKFVpLV4wClb_6oG_HIjBLD`) is the same size
and read the same way through the connector; that is a text match, not a byte match.

No located copy writes Parables IV or V in full.

## Not recovered

- **Infinite Cosmic Loom** (Drive `1Ihwr9hd8LkcParGRJOAO2QE7TWZT0N4Yorm1wW1T3V8`, 544,754
  bytes). The connector returned only whitespace, twice. Nothing is archived. An export by
  the steward, or access another way, is needed. This leaves CX-01 open.
- **Orion-9** (Drive `1bzzoSSsygjP9OrcRrxhxo_lw33izjYzK` and `1JNxXUllaxK8PZiG87aGEwHWgpcDHNs2L`,
  both PDFs). Read through the connector: a briefing for analysis and a closing synthesis.
  Their text is not yet archived, because it needs a file export to keep it byte-exact. The
  canonical *Orion-9 Codex* that they describe was not found.
- **LogOS.Primus** is archived; the Dropbox folder listing for `07_MYTHOS_AND_LOOM` shows the
  mythos subfolders but no separate Infinite Cosmic Loom file.

## Privacy

A scan of the three LogOS.Primus texts found no email addresses and no use of the
steward's name. The Book of Errors keeps its original byline, as before.
