#!/usr/bin/env python3
"""Assemble OPUS_GEMINUM_MANUSCRIPT.md from the current version of each chapter."""
from pathlib import Path

H = Path(__file__).resolve().parent
S, A, B, R = "snapshots-2026-12-11", "drafts-2026-12-11", "drafts-2026-12-27", "drafts-renaissance-4"
N = H / "renaissance-5"  # notes printed after a chapter; the chapter files are never altered; a chapter revised here needs no note
ORDER = [("De Veritate", ["renaissance-5/reading-edition/L2_ch1_reading.md", "renaissance-5/reading-edition/L2_ch2_reading.md", f"{S}/L2_ch3.md", f"{A}/L2_ch4_rev14.md", f"{B}/L2_ch5_rev1.md", f"{R}/L2_ch6_rev1.md",
                          f"{R}/L2_ch7_rev1.md", f"{B}/L2_ch8_rev1.md", f"{B}/L2_ch9_rev1.md", f"{B}/L2_ch10_rev1.md"]),
         ("De Sapientia", [f"{S}/L3_ch1.md", "renaissance-5/L3_ch2_rev2.md"] + ["renaissance-5/reading-edition/L3_ch3_reading.md", "renaissance-5/reading-edition/L3_ch4_reading.md", f"{S}/L3_ch5.md", f"{S}/L3_ch6.md"] + ["renaissance-5/L3_ch7_rev3.md"] + [f"{R}/L3_ch{n}_rev2.md" for n in range(8, 11)] + ["renaissance-5/L3_supplement_rev1.md"])]


def chapter(f):
    text = (H / f).read_text().strip()
    note = N / "corrigenda" / ("_".join(Path(f).stem.split("_")[:2]) + ".md")
    return text + ("\n\n## Notes added in review, 28 December 2026\n\n" + note.read_text().strip() if note.exists() and "renaissance-5" not in f else "")


def build():
    parts = [(H / "EDITORIAL_INTRODUCTION.md").read_text()]
    for book, files in ORDER:
        parts.append(f"# {book.upper()}\n")
        parts += [chapter(f) for f in files]
    parts.append("# APPENDIX\n")
    parts.append((H / f"{B}/STUDY_001_PROVERBS_8_30_AND_LOGOS_PATER.md").read_text())
    parts.append((N / "STUDY_002_THE_ONE_WHO_IS_ADDRESSED.md").read_text())
    return "\n\n---\n\n".join(p.strip() for p in parts) + "\n"


if __name__ == "__main__":
    text = build()
    (H / "OPUS_GEMINUM_MANUSCRIPT.md").write_text(text)
    print(len(text.split()), "words")
