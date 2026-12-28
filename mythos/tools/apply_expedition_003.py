#!/usr/bin/env python3
"""Apply kb/sources/expedition_003.py to kb/omnis_kb.json. Idempotent."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "kb" / "sources"))
import expedition_003 as X  # noqa: E402

KB = ROOT / "kb" / "omnis_kb.json"


def apply(kb):
    by = {n["id"]: n for n in kb["nodes"]}
    g = by["girih"]
    if g["summary"] != X.GIRIH["summary"]:
        g.setdefault("superseded_summary", []).append(
            {"text": g["summary"], "superseded_by": X.TAG, "note": X.GIRIH["why"]})
        g["summary"] = X.GIRIH["summary"]
    if g["title"] != X.GIRIH["title"]:
        g.setdefault("superseded_title", []).append({"text": g["title"], "superseded_by": X.TAG})
        g["title"] = X.GIRIH["title"]
    if not any(c.get("origin") == X.TAG or c in X.GIRIH["replace_claim0"] for c in g["claims"]):
        old = g["claims"].pop(0)
        g.setdefault("superseded_claims", []).append(dict(old, superseded_by=X.TAG))
        g["claims"][0:0] = [dict(c) for c in X.GIRIH["replace_claim0"]]
        g["claims"] += [dict(c) for c in X.GIRIH["add"]]
        g["questions"] += X.GIRIH["questions"]
    o = by["oumuamua"]
    for c in X.OUMUAMUA_ADD:
        if not any(k["text"] == c["text"] for k in o["claims"]):
            o["claims"].append(dict(c, **{"pass": X.TAG}) if "v" in c else dict(c))
    for nd in X.NODES:
        if nd["id"] not in by:
            kb["nodes"].append(nd)
    have = {(e["a"], e["b"]) for e in kb["edges"]}
    for a, b, kind, lane, note in X.EDGES:
        if (a, b) not in have:
            kb["edges"].append(dict(a=a, b=b, kind=kind, lane=lane, note=note))
    return kb


if __name__ == "__main__":
    kb = apply(json.loads(KB.read_text()))
    KB.write_text(json.dumps(kb, indent=1, ensure_ascii=False) + "\n")
    print(len(kb["nodes"]), "nodes,", len(kb["edges"]), "edges")
