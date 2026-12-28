#!/usr/bin/env python3
"""Build the Bestiary register from Creature Atlas audit 002.

    python3 mythos/tools/import_creatures.py DIR    # writes kb/sources/creature_audit_002.json

DIR must hold grades.csv and corrections_v2.csv, from Dropbox
/agentic/OMNIS/Creature_Audit_002/. The originals are only read.

The register keeps each record's audit grade and V-level, and the corrections proposed for
it. Corrections that name a creature outside the graded set are kept apart, not dropped. It deliberately does not add culture, region or description: the audit files do not carry
them (they live in the Creature Atlas records themselves), and this tool does not invent them.
Records already in the knowledge base are linked to their node.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "kb" / "sources" / "creature_audit_002.json"
KB = ROOT / "kb" / "omnis_kb.json"
FIELDS = ("omn_id", "name", "original_tier", "audit_batch", "grade", "v_level", "source_quality",
          "access", "cultural_authority", "evidence_type", "physical_existence", "note")


def dropbox_hash(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).hexdigest()


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    src = Path(argv[1])
    raw = {f: (src / f).read_bytes() for f in ("grades.csv", "corrections_v2.csv")}
    grades = list(csv.DictReader(raw["grades.csv"].decode("utf-8").splitlines()))
    corr = list(csv.DictReader(raw["corrections_v2.csv"].decode("utf-8").splitlines()))
    kb = json.loads(KB.read_text(encoding="utf-8"))
    node_of = {n["origin"]: n["id"] for n in kb["nodes"] if n["origin"].startswith("OMN-")}
    by = {}
    for g in grades:
        rec = {k: g[k] for k in FIELDS}
        rec["kb_node"] = node_of.get(g["omn_id"])
        rec["corrections"] = []
        by[g["omn_id"]] = rec
    keep = ("correction_id", "type", "field", "problem", "proposed_fix", "repair_status")
    unattached = []
    for c in corr:
        r = by.get(c["omn_id"])
        if r is not None:
            r["corrections"].append({k: c[k] for k in keep})
        else:
            # A correction can name a creature the audit did not grade. Keep it rather than drop it.
            unattached.append({"omn_id": c["omn_id"], **{k: c[k] for k in keep}})
    out = {
        "source": {
            "title": "OMNIS Creature Atlas audit 002",
            "dropbox_folder": "/agentic/OMNIS/Creature_Audit_002/",
            "files": {f: {"bytes": len(b), "dropbox_content_hash": dropbox_hash(b)} for f, b in raw.items()},
            "note": "Grades and corrections only. Culture, region and descriptions are in the Creature Atlas "
                    "records, which this register does not reproduce.",
        },
        "records": sorted(by.values(), key=lambda r: r["omn_id"]),
        "unattached_corrections": unattached,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    linked = sum(1 for r in by.values() if r["kb_node"])
    print(f"wrote {OUT.relative_to(ROOT.parent)}: {len(by)} records, {len(corr)} corrections "
          f"({len(unattached)} name creatures outside the graded set), "
          f"{linked} linked to knowledge-base nodes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
