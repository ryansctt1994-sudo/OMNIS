#!/usr/bin/env python3
"""Apply kb/sources/consolidation_003.py (Consolidation 003) to kb/omnis_kb.json. Idempotent."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "kb" / "sources"))
import consolidation_003 as X  # noqa: E402

KB = ROOT / "kb" / "omnis_kb.json"


def apply(kb):
    by = {n["id"]: n for n in kb["nodes"]}
    for nid, ch in X.CHANGES.items():
        n = by[nid]
        for field in ("title", "summary"):
            if field in ch and n[field] != ch[field]:
                n.setdefault("superseded_" + field, []).append(
                    {"text": n[field], "superseded_by": X.TAG, "note": ch.get("why", "")})
                n[field] = ch[field]
        for old, new in ch.get("claims_replace", {}).items():
            for i, c in enumerate(n["claims"]):
                if c["text"] == old:
                    n.setdefault("superseded_claims", []).append(dict(c, superseded_by=X.TAG))
                    n["claims"][i] = dict(new)
        texts = {c["text"] for c in n["claims"]}
        for c in ch.get("claims_add", []):
            if c["text"] not in texts:
                n["claims"].append(dict(c, **{"pass": X.TAG}) if "v" in c else dict(c))
        for q in ch.get("questions_add", []):
            if q not in n["questions"]:
                n["questions"].append(q)
    for nd in X.NODES:
        if nd["id"] not in by:
            kb["nodes"].append(nd)
    have = {(e["a"], e["b"]) for e in kb["edges"]}
    for a, b, kind, lane, note in X.EDGES:
        if (a, b) not in have:
            kb["edges"].append(dict(a=a, b=b, kind=kind, lane=lane, note=note))
    # Provenance: CONS-002 claims named sources by title only; fill their empty url fields (a claim read "via" a source links to that source).
    for n in kb["nodes"]:
        for cl in n["claims"]:
            if "url" not in cl and cl.get("pass") == "CONS-002":
                for title, url in X.BACKFILL.items():
                    if title in cl.get("src", ""):
                        cl["url"] = url
                        break
    return kb


if __name__ == "__main__":
    kb = apply(json.loads(KB.read_text(encoding="utf-8")))
    KB.write_text(json.dumps(kb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(kb["nodes"]), "nodes,", len(kb["edges"]), "edges")
