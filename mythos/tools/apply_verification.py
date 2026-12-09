#!/usr/bin/env python3
"""Apply a verification pass to the knowledge base.

  python3 mythos/tools/apply_verification.py          # apply VP-001
  python3 mythos/tools/apply_verification.py --check  # report only

The pass lives in kb/sources/verification_001.py: for each node, the level
each claim reached, what was opened and what it showed. Corrected claims
replace the old wording; the old claim is kept under superseded_claims, as
the charter requires. Running it twice changes nothing.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
KB_PATH = ROOT / "kb" / "omnis_kb.json"
SRC = ROOT / "kb" / "sources" / "verification_001.py"
OUT = ROOT / "kb" / "sources" / "verification_001.json"
LEVELS = ["V0", "V1", "V2", "V3", "V4", "V5"]


def load_pass(path=SRC):
    spec = importlib.util.spec_from_file_location("verification_pass", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def node_level(node, tag=None):
    """Lowest level among the claims a reader would lean on (speculation excluded).

    With a tag, only that pass's claims count, so a later pass that adds a weaker claim to the
    node does not rewrite the level this pass recorded."""
    claims = [c for c in node["claims"] if tag is None or c.get("pass") == tag] or node["claims"]
    vs = [c.get("v") for c in claims if c["lane"] != "speculation" and c.get("v") in LEVELS]
    if not vs:
        vs = [c.get("v") for c in claims if c.get("v") in LEVELS]
    return min(vs, key=LEVELS.index) if vs else "V0"


def apply(kb, vp):
    """Merge the pass into kb in place. Returns counts."""
    by_id = {n["id"]: n for n in kb["nodes"]}
    tag = vp.PASS
    stats = {"nodes": 0, "claims": 0, "replaced": 0, "added": 0, "disputed": 0}
    for nid, entry in vp.V.items():
        node = by_id[nid]  # KeyError means the pass names a node that does not exist
        stats["nodes"] += 1
        later = [c for c in node.get("superseded_claims", [])
                 if c.get("pass") == tag and c.get("superseded_by") != tag]
        for i, rec in sorted(entry.get("claims", {}).items()):
            if any(c.get("note") == rec.get("note") and c.get("v") == rec["v"] for c in later):
                continue  # a later record (e.g. EXPEDITION-003) superseded this claim; positions moved
            claim = node["claims"][i]
            rep = rec.get("replace")
            if rep and claim["text"] != rep["text"]:
                old = dict(claim)
                old["superseded_by"] = tag
                node.setdefault("superseded_claims", []).append(old)
                claim = {"lane": rep.get("lane", claim["lane"]), "text": rep["text"], "src": rep["src"]}
                node["claims"][i] = claim
                stats["replaced"] += 1
            elif rep:
                claim["src"] = rep["src"]  # same wording, better citation: not a correction of the claim
            claim["v"] = rec["v"]
            claim["pass"] = tag
            for k in ("url", "note", "verdict"):
                if rec.get(k):
                    claim[k] = rec[k]
            if rec.get("verdict"):
                stats["disputed"] += 1
            stats["claims"] += 1
        texts = {c["text"] for c in node["claims"]}
        for add in entry.get("add", []):
            if add["text"] not in texts:
                node["claims"].append(dict(add, **{"pass": tag}))
                stats["added"] += 1
        lvl = node_level(node, tag)
        node["checked"] = f"{tag} {vp.DATE} {'house record ' if entry.get('house') else ''}{lvl}"
    return stats


def records(kb, vp):
    """Flat record of the pass, for kb/sources/verification_001.json."""
    by_id = {n["id"]: n for n in kb["nodes"]}
    out = []
    for nid, entry in vp.V.items():
        n = by_id[nid]
        out.append({"node": nid, "title": n["title"], "house": bool(entry.get("house")), "level": node_level(n, vp.PASS),
                    "claims": [{"text": c["text"], "lane": c["lane"], "v": c.get("v"), "verdict": c.get("verdict"),
                                "url": c.get("url"), "note": c.get("note")}
                               for c in n["claims"] if c.get("pass") == vp.PASS],
                    "superseded": [c["text"] for c in n.get("superseded_claims", []) if c.get("superseded_by") == vp.PASS]})
    return {"pass": vp.PASS, "date": vp.DATE, "nodes": out}


def main(argv):
    sys.path.insert(0, str(HERE))
    from validate_kb import validate
    vp = load_pass()
    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    stats = apply(kb, vp)
    errs = validate(kb)
    if errs:
        print("the pass would make the knowledge base invalid:", *errs[:20], sep="\n  ")
        return 1
    lv = {}
    for n in kb["nodes"]:
        if n["checked"].startswith(vp.PASS):
            k = n["checked"].split()[-1]
            lv[k] = lv.get(k, 0) + 1
    print(f"{vp.PASS}: {stats}; node levels {dict(sorted(lv.items()))}")
    if "--check" in argv:
        return 0
    KB_PATH.write_text(json.dumps(kb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not OUT.exists():  # the record is written once; later expeditions append their own
        OUT.write_text(json.dumps(records(kb, vp), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
