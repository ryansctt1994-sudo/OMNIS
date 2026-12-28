#!/usr/bin/env python3
"""Frontier engine: where is the knowledge graph thin, and which threads are missing?

It reads kb/omnis_kb.json and computes, without adding anything to it:

  bridges      for every pair of realms, how many threads join them and the strongest lane
               among those threads; pairs with none are unexplored bridges
  leads        unconnected pairs of subjects in different realms that share distinctive words.
               A lead is a research suggestion, never a thread: it carries no lane until
               someone investigates it and records an edge under the charter
  questions    open questions per realm, so the most questioning realms show
  orphans      subjects with no threads at all

Usage:
  python3 mythos/tools/frontier.py           # summary
  python3 mythos/tools/frontier.py --json    # everything

Deterministic: the same knowledge base always gives the same frontier.
"""
import json
import math
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

KB = Path(__file__).resolve().parent.parent / "kb" / "omnis_kb.json"
STRENGTH = {"speculation": 0, "tradition": 1, "interpretation": 2, "evidence": 3}

STOP = set("""a about above after again against all also am an and any are as at be because been before
being below between both but by can could did do does doing down during each early few for from further
had has have having he her here hers him his how i if in into is it its itself just later late least less
like made make many may more most much must my no nor not now of off on once one only or other our out
over own same she should so some such than that the their them then there these they this those through
to too two under until up upon very was we were what when where which while who whom why will with
would you your yet three four five six seven eight nine ten first second third c bce ce ad bc th st nd rd
century centuries mill millennium years year time known found used use uses using shows show shown
called name names named says said record records claim claims source sources text texts pass checked
unchecked omnis question open whether still new old may might around about near part parts kind kinds
reading readings read same different common group groups set sets work works way ways thing things
million millions roughly showed human humans survive survives review reviewed support supported finds
built located citation distinct hypothesis evidence material materially documented attested interpreted
academically traditionally archaeological archaeology study studies paper papers abstract report reported
article modern ancient fact facts possible possibly probably likely argue argues argued point points level
levels earlier case cases place places example examples within without across among based whose idea ideas
people world large small long short high low most best real true false number numbers today recent
scholar scholars scholarly author authors evidence-lane lane lanes speculation interpretation tradition
remain remains survive survived single several often never always every""".split())
MIN_LEN = 4


def tokens(n):
    text = " ".join([n["title"], n["summary"]] + [c["text"] for c in n.get("claims", [])])
    words = re.findall(r"[a-zà-öø-ÿ][a-zà-öø-ÿ'-]+", text.lower())
    out = set()
    for w in words:
        w = w.strip("'-")
        if len(w) < MIN_LEN or w in STOP:
            continue
        if w.endswith("ies") and len(w) > 5:
            w = w[:-3] + "y"
        elif w.endswith("s") and not w.endswith("ss") and len(w) > 4:
            w = w[:-1]
        if w not in STOP:
            out.add(w)
    return out


def frontier(kb, max_leads=40):
    nodes, edges = kb["nodes"], kb["edges"]
    realms = list(kb["meta"]["realms"])
    by_id = {n["id"]: n for n in nodes}
    linked = {frozenset((e["a"], e["b"])) for e in edges}
    degree = Counter()
    for e in edges:
        degree[e["a"]] += 1
        degree[e["b"]] += 1

    # bridges between realms
    count, best = Counter(), {}
    for e in edges:
        ra, rb = by_id[e["a"]]["realms"], by_id[e["b"]]["realms"]
        seen = set()
        for x in ra:
            for y in rb:
                if x == y:
                    continue
                key = tuple(sorted((x, y)))
                if key in seen:
                    continue
                seen.add(key)
                count[key] += 1
                if key not in best or STRENGTH[e["lane"]] > STRENGTH[best[key]]:
                    best[key] = e["lane"]
    bridges = []
    for x, y in combinations(realms, 2):
        key = tuple(sorted((x, y)))
        bridges.append({"a": key[0], "b": key[1], "threads": count.get(key, 0), "strongest": best.get(key)})
    gaps = [b for b in bridges if b["threads"] == 0]

    # Leads. House and project nodes are left out: links into house mythology are creative
    # choices, and project nodes join everything they contain.
    N = len(nodes)
    plain = {i for i, n in by_id.items() if n["kind"] not in ("house", "project")}
    nbrs = {i: set() for i in by_id}
    for e in edges:
        nbrs[e["a"]].add(e["b"])
        nbrs[e["b"]].add(e["a"])
    leads, taken = [], set()
    # 1. structural: two subjects that already share two or more neighbours but no thread
    for a, b in combinations(sorted(plain), 2):
        if frozenset((a, b)) in linked:
            continue
        common = sorted(x for x in nbrs[a] & nbrs[b] if by_id[x]["kind"] != "project")
        if len(common) >= 2:
            leads.append({"a": a, "b": b, "kind": "shared neighbours", "score": float(len(common)),
                          "why": common, "realms": sorted(set(by_id[a]["realms"]) | set(by_id[b]["realms"]))})
            taken.add(frozenset((a, b)))
    # 2. lexical: subjects in different realms that share three or more distinctive words
    toks = {i: tokens(by_id[i]) for i in plain}
    df = Counter(w for t in toks.values() for w in t)
    idf = {w: math.log(N / df[w]) for w in df}
    lex = []
    for a, b in combinations(sorted(plain), 2):
        na, nb = by_id[a], by_id[b]
        if frozenset((a, b)) in linked or frozenset((a, b)) in taken or set(na["realms"]) & set(nb["realms"]):
            continue
        shared = {w for w in toks[a] & toks[b] if df[w] <= max(2, N // 20)}    # distinctive words only
        if len(shared) < 3:
            continue
        score = sum(idf[w] for w in shared) / math.sqrt(len(toks[a]) * len(toks[b]) or 1)
        lex.append({"a": a, "b": b, "kind": "shared words", "score": round(score, 4),
                    "why": sorted(shared, key=lambda w: (-idf[w], w))[:6],
                    "realms": sorted(set(na["realms"]) | set(nb["realms"]))})
    leads.sort(key=lambda l: (-l["score"], l["a"], l["b"]))
    lex.sort(key=lambda l: (-l["score"], l["a"], l["b"]))
    leads += lex

    questions = Counter()
    for n in nodes:
        for r in n["realms"]:
            questions[r] += len(n.get("questions", []))
    orphans = sorted(n["id"] for n in nodes if degree[n["id"]] == 0)
    return {
        "realms": realms,
        "bridges": bridges,
        "gaps": [(g["a"], g["b"]) for g in gaps],
        "leads": leads[:max_leads],
        "questions_by_realm": {r: questions.get(r, 0) for r in realms},
        "orphans": orphans,
        "stats": {"nodes": N, "edges": len(edges), "realm_pairs": len(bridges), "unexplored_pairs": len(gaps),
                  "leads_total": len(leads)},
    }


def main(argv):
    kb = json.loads(KB.read_text(encoding="utf-8"))
    f = frontier(kb)
    if "--json" in argv:
        print(json.dumps(f, ensure_ascii=False, indent=1))
        return 0
    s = f["stats"]
    print(f"{s['nodes']} subjects, {s['edges']} threads; {s['unexplored_pairs']} of {s['realm_pairs']} realm pairs "
          f"have no thread; {s['leads_total']} leads found")
    print("unexplored bridges:", ", ".join(f"{a}–{b}" for a, b in f["gaps"]))
    print("top leads:")
    for l in f["leads"][:12]:
        print(f"  {l['a']} ~ {l['b']}  [{l['kind']}: {', '.join(l['why'])}]")
    print("orphans:", ", ".join(f["orphans"]) or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
