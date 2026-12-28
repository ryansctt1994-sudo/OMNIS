#!/usr/bin/env python3
"""Build kb/sources/creature_audit_003.json from research/creature-audit-003/.

Creature Atlas audit 003 grades the 122 OMN records that audit 002 did not reach,
against the pages the federated checkpoint 004 cites for them. The CSV files in
research/creature-audit-003/ are the record; this script checks them and writes
the register the Bestiary reads.

    python3 mythos/tools/creature_audit_003.py           # write
    python3 mythos/tools/creature_audit_003.py --check   # exit 1 if stale or invalid

Checks: every one of the 122 unaudited OMN ids in kb/sources/federated_atlas.json
is graded exactly once and nothing else is; V-levels are V0-V5; every correction
points at a graded record. Grades are proposals: OMN ids and their records belong
to their owner, and nothing here edits checkpoint 004.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research" / "creature-audit-003"
SRC = ROOT / "kb" / "sources"
OUT = SRC / "creature_audit_003.json"
LEVELS = ("V0", "V1", "V2", "V3", "V4", "V5")


def rows(name):
    with open(DIR / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def build():
    grades, corrections, followups = rows("grades.csv"), rows("corrections.csv"), rows("followups_002.csv")
    fed = json.loads((SRC / "federated_atlas.json").read_text(encoding="utf-8"))
    want = set(fed["creature_audit_vs_kb"]["unaudited_OMN_ids"])
    ids = [g["omn_id"] for g in grades]
    errs = []
    if len(ids) != len(set(ids)):
        errs.append("duplicate omn_id in grades.csv")
    if set(ids) != want:
        errs.append(f"coverage: missing {sorted(want - set(ids))}, extra {sorted(set(ids) - want)}")
    errs += [f"{g['omn_id']}: bad level {g['v_level']}" for g in grades if g["v_level"] not in LEVELS]
    errs += [f"{c['correction_id']}: unknown record" for c in corrections if c["omn_id"] not in set(ids)]
    a002 = json.loads((SRC / "creature_audit_002.json").read_text(encoding="utf-8"))
    known = {c["correction_id"] for r in a002["records"] for c in r["corrections"]}
    known |= {c["correction_id"] for c in a002["unattached_corrections"]}
    errs += [f"{f['followup_id']}: closes unknown {f['closes']}" for f in followups if f["closes"] not in known]
    if errs:
        raise SystemExit("creature audit 003 is invalid:\n  " + "\n  ".join(errs))

    kb = json.loads((ROOT / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
    titles = {n["title"].lower(): n["id"] for n in kb["nodes"]}
    by = {}
    for c in corrections:
        by.setdefault(c["omn_id"], []).append(
            {"correction_id": c["correction_id"], "type": c["type"], "field": "sources",
             "problem": "", "proposed_fix": c["proposed_fix"], "repair_status": c["repair_status"]})
    records = [{
        "omn_id": g["omn_id"], "name": g["name"], "original_tier": g["original_label"],
        "audit_batch": "audit 003", "grade": g["grade"], "v_level": g["v_level"],
        "provisional_v_before": g["provisional_v"], "source_quality": g["source_quality"],
        "access": g["access"], "cultural_authority": "source-specific; not inferred",
        "physical_existence": g["physical_existence"], "cited_url_status": g["http_status"],
        "note": g["note"], "kb_node": titles.get(g["name"].lower()),
        "corrections": by.get(g["omn_id"], [])} for g in grades]
    v = Counter(r["v_level"] for r in records)
    return {
        "source": {
            "title": "OMNIS Creature Atlas audit 003",
            "folder": "research/creature-audit-003/",
            "date": "2026-12-10",
            "note": ("Grades and corrections only, as proposals to the atlas owner. Each cited page was "
                     "fetched once on 10 Dec 2026; refusals and rate limits were not worked around."),
        },
        "summary": {
            "records": len(records),
            "v_levels": {k: v.get(k, 0) for k in LEVELS},
            "v3_or_better": sum(v.get(k, 0) for k in ("V3", "V4", "V5")),
            "unreachable_or_unreadable": v.get("V1", 0),
            "corrections": len(corrections),
            "followups_to_audit_002": len(followups),
        },
        "records": records,
        "followups_to_audit_002": followups,
    }


def text():
    return json.dumps(build(), indent=1, ensure_ascii=False) + "\n"


def main(argv):
    new = text()
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != new:
            print("creature_audit_003.json is stale; run tools/creature_audit_003.py", file=sys.stderr)
            return 1
        print("creature audit 003 up to date")
        return 0
    OUT.write_text(new, encoding="utf-8")
    s = json.loads(new)["summary"]
    print("wrote", OUT.relative_to(ROOT), "|", s["records"], "records |", s["v_levels"], "|", s["corrections"], "corrections")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
