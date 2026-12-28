#!/usr/bin/env python3
"""Recount the Divine Feminine function matrix (research/divine-feminine/, the original file, unchanged).

The matrix scores 15 figures on 8 functional families with ● strong, ◐ moderate, ○ weak, − absent, and *
for school-dependent. Its own text draws conclusions from the counts. This tool recounts them, so the
conclusions can be checked against the table they came from, and asks what the table can and cannot test.

Writes kb/sources/divine_matrix.json. `--check` exits 1 if that file is stale.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "research" / "divine-feminine" / "divine-feminine-function-matrix.md"
OUT = ROOT / "kb" / "sources" / "divine_matrix.json"
SCORE = {"●": 3, "◐": 2, "○": 1, "−": 0}


def parse(text):
    rows, fams = [], None
    for line in text.splitlines():
        if line.startswith("|Figure|"):
            fams = [c for c in line.strip("|").split("|")[1:-1]]
        elif fams and line.startswith("|**"):
            cells = line.strip("|").split("|")
            name = cells[0].strip("*")
            marks = [c.replace("\\*", "*") for c in cells[1:1 + len(fams)]]
            rows.append({"figure": name,
                         "scores": {f: SCORE[m.rstrip("*")] for f, m in zip(fams, marks)},
                         "contested": [f for f, m in zip(fams, marks) if m.endswith("*")],
                         "note": cells[-1]})
    return fams, rows


def analyse(fams, rows):
    n = len(rows)
    col = {f: {"strong": sum(r["scores"][f] == 3 for r in rows),
               "moderate": sum(r["scores"][f] == 2 for r in rows),
               "weak": sum(r["scores"][f] == 1 for r in rows),
               "absent": sum(r["scores"][f] == 0 for r in rows)} for f in fams}
    for f in fams:
        col[f]["at_least_moderate"] = col[f]["strong"] + col[f]["moderate"]
    strong_descent = [r["figure"] for r in rows if r["scores"]["Descent"] == 3]
    # The matrix's own non-feminine row: Logos is grammatically masculine in Greek (the matrix says so).
    logos = next(r for r in rows if r["figure"].startswith("Logos"))
    return {
        "figures": n,
        "families": fams,
        "columns": col,
        "threshold_at_least_moderate": col["Threshold"]["at_least_moderate"],
        "strong_descent": strong_descent,
        "logos_row": logos,
        "findings": [
            {"id": "DM-1",
             "text": (f"Threshold is scored strong or moderate for {col['Threshold']['at_least_moderate']} of {n} "
                      f"figures and is never weak or absent. A column with no variation in presence cannot correlate with anything "
                      f"inside this table. The matrix can show that these figures occupy thresholds; it cannot show "
                      f"that femininity predicts threshold function.")},
            {"id": "DM-2",
             "text": ("Every row is a figure chosen because it is a divine feminine figure. There is no comparison "
                      "set of non-feminine figures scored the same way, so L1 ('the feminine preferentially "
                      "appears where the hidden becomes active') has no denominator here. 'Preferentially' needs "
                      "a base rate.")},
            {"id": "DM-3",
             "text": (f"The one row the matrix itself calls grammatically masculine, '{logos['figure']}', scores "
                      f"strong on Threshold (and Wisdom and Voice). The table already holds a counterexample to "
                      f"reading the threshold pattern as specifically feminine.")},
            {"id": "DM-4",
             "text": (f"The text says Descent is 'present only in Sophia, Kali, Hecate, possibly Durga'. The table "
                      f"scores Descent strong for {len(strong_descent)}: {', '.join(strong_descent)}. "
                      f"Barbelo is missing from the prose.")},
            {"id": "DM-5",
             "text": ("The text says Mahādevī is sovereign 'not shown in Wisdom'. The table scores Mahādevī "
                      f"Wisdom {'moderate' if next(r for r in rows if r['figure']=='Mahādevī')['scores']['Wisdom']==2 else 'other'}. "
                      "The prose and the table disagree; the table is the record.")},
        ],
    }


def render():
    fams, rows = parse(SRC.read_text(encoding="utf-8"))
    return json.dumps({"source": str(SRC.relative_to(ROOT)), "rows": rows, **analyse(fams, rows)},
                      indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    new = render()
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == new
        print("divine matrix", "up to date" if ok else "STALE")
        sys.exit(0 if ok else 1)
    OUT.write_text(new, encoding="utf-8")
    d = json.loads(new)
    print(d["figures"], "figures;", {f: c["at_least_moderate"] for f, c in d["columns"].items()})
    for f in d["findings"]:
        print(f["id"], f["text"])
