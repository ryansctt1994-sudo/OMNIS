#!/usr/bin/env python3
"""Validate the OMNIS Mythos knowledge base against the charter.

Usage: python3 mythos/tools/validate_kb.py [path/to/omnis_kb.json]

Exit status 0 when the file passes, 1 with a list of problems otherwise.
The checks are the charter's rules written as code: every node, claim and
edge has a lane; edges join real nodes; house mythology stays in the
speculation lane; no edge claims more than its kind allows.
"""
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "kb" / "omnis_kb.json"

LANES = ("evidence", "interpretation", "tradition", "speculation")
STRENGTH = {"speculation": 0, "tradition": 1, "interpretation": 2, "evidence": 3}
KINDS = ("subject", "house", "project", "hypothesis")
EDGE_KINDS = ("lineage", "parallel", "explains", "contests", "instance", "inspires")
CLASSES = (
    "Archaeologically documented",
    "Historically attested in primary sources",
    "Materially evidenced",
    "Traditionally claimed",
    "Academically interpreted",
    "Hypothetical reconstruction",
    "Speculative or anomalous",
    "Disputed",
    "Unsupported by current evidence",
    "Unknown",
    "Computationally demonstrated",
    "House mythology (unratified)",
)
NODE_FIELDS = ("id", "title", "realms", "kind", "lane", "class", "summary",
               "claims", "questions", "origin", "checked")


def validate(kb):
    """Return a list of problem strings; empty means valid."""
    errs = []
    realms = set(kb.get("meta", {}).get("realms", {}))
    if not realms:
        errs.append("meta.realms is missing or empty")
    ids = set()
    for i, n in enumerate(kb.get("nodes", [])):
        where = f"node[{i}] {n.get('id', '?')}"
        for f in NODE_FIELDS:
            if f not in n:
                errs.append(f"{where}: missing field '{f}'")
        nid = n.get("id", "")
        if nid in ids:
            errs.append(f"{where}: duplicate id")
        ids.add(nid)
        if not nid or not all(c.isalnum() or c == "-" for c in nid) or nid != nid.lower():
            errs.append(f"{where}: id must be lowercase letters, digits and hyphens")
        if n.get("lane") not in LANES:
            errs.append(f"{where}: bad lane {n.get('lane')!r}")
        if n.get("kind") not in KINDS:
            errs.append(f"{where}: bad kind {n.get('kind')!r}")
        if n.get("class") not in CLASSES:
            errs.append(f"{where}: unknown evidence class {n.get('class')!r}")
        rs = n.get("realms") or []
        if not rs:
            errs.append(f"{where}: needs at least one realm")
        for r in rs:
            if r not in realms:
                errs.append(f"{where}: unknown realm {r!r}")
        if n.get("kind") == "house":
            if n.get("lane") != "speculation":
                errs.append(f"{where}: house mythology must stay in the speculation lane")
            if n.get("class") != "House mythology (unratified)":
                errs.append(f"{where}: house nodes carry the class 'House mythology (unratified)'")
        if n.get("class") == "House mythology (unratified)" and n.get("kind") != "house":
            errs.append(f"{where}: only house nodes may use the house class")
        if n.get("kind") == "hypothesis" and n.get("lane") == "evidence":
            errs.append(f"{where}: a hypothesis cannot sit in the evidence lane")
        for j, c in enumerate(n.get("claims", [])):
            cw = f"{where} claim[{j}]"
            if c.get("lane") not in LANES:
                errs.append(f"{cw}: bad lane {c.get('lane')!r}")
            if not c.get("text"):
                errs.append(f"{cw}: empty text")
            if c.get("lane") == "evidence" and not c.get("src"):
                errs.append(f"{cw}: evidence claims need a source")
        if not n.get("summary"):
            errs.append(f"{where}: empty summary")
    pairs = set()
    for i, e in enumerate(kb.get("edges", [])):
        where = f"edge[{i}] {e.get('a')}->{e.get('b')}"
        for end in ("a", "b"):
            if e.get(end) not in ids:
                errs.append(f"{where}: unknown node {e.get(end)!r}")
        if e.get("a") == e.get("b"):
            errs.append(f"{where}: self-loop")
        key = frozenset((e.get("a"), e.get("b")))
        if key in pairs:
            errs.append(f"{where}: duplicate edge between the same two nodes")
        pairs.add(key)
        if e.get("kind") not in EDGE_KINDS:
            errs.append(f"{where}: bad kind {e.get('kind')!r}")
        if e.get("lane") not in LANES:
            errs.append(f"{where}: bad lane {e.get('lane')!r}")
        if e.get("kind") == "inspires" and e.get("lane") != "speculation":
            errs.append(f"{where}: 'inspires' edges are creative use and must be speculation")
        if e.get("kind") == "parallel" and e.get("lane") == "evidence":
            # A resemblance can be evidenced (two blues both exist) but the
            # note must not claim descent. We only flag obvious descent words.
            note = (e.get("note") or "").lower()
            for w in ("descends from", "derived from", "inherited from", "borrowed from"):
                if w in note:
                    errs.append(f"{where}: a parallel edge's note claims descent ('{w}'); use lineage")
        if not e.get("note"):
            errs.append(f"{where}: every edge needs a note saying why")
    by_id = {n.get("id"): n for n in kb.get("nodes", [])}
    for i, e in enumerate(kb.get("edges", [])):
        a, b = by_id.get(e.get("a")), by_id.get(e.get("b"))
        if not a or not b or e.get("lane") not in STRENGTH:
            continue
        if "house" in (a.get("kind"), b.get("kind")) and e.get("lane") != "speculation" \
                and e.get("kind") != "instance":
            errs.append(f"edge[{i}] {e['a']}->{e['b']}: a link into house mythology is speculation")
    return errs


def stats(kb):
    from collections import Counter
    nodes, edges = kb["nodes"], kb["edges"]
    return {
        "nodes": len(nodes),
        "edges": len(edges),
        "node_lanes": dict(Counter(n["lane"] for n in nodes)),
        "edge_lanes": dict(Counter(e["lane"] for e in edges)),
        "kinds": dict(Counter(n["kind"] for n in nodes)),
        "realms": dict(Counter(r for n in nodes for r in n["realms"])),
        "unchecked": sum(1 for n in nodes if not_opened(n)),
    }


def not_opened(n):
    """Never checked, or checked only as far as V0/V1: no source content was read."""
    return n["checked"] == "unchecked" or bool(re.search(r"\bV[01]$", n["checked"]))


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT
    kb = json.loads(path.read_text(encoding="utf-8"))
    errs = validate(kb)
    if errs:
        print(f"{len(errs)} problem(s) in {path}:")
        for e in errs:
            print("  -", e)
        return 1
    s = stats(kb)
    print(f"OK: {s['nodes']} nodes, {s['edges']} edges")
    print("  node lanes:", s["node_lanes"])
    print("  edge lanes:", s["edge_lanes"])
    print("  nodes whose sources are not yet read (unchecked, V0 or V1):", s["unchecked"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
