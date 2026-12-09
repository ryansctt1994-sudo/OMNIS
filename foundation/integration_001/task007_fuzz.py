"""TASK 007: fixed-seed structural fuzz of sentinel.review. Usage: python3 task007_fuzz.py FOUNDATION_DIR [N]

Mutates the conforming fixture's packet and artifacts (delete, duplicate, retype, rename keys,
swap values) and checks that review() always returns one of its seven labels and never raises.
A finite corpus: it shows absence of crashes on these inputs only.
"""
import collections, copy, json, random, sys
sys.path.insert(0, sys.argv[1])
from sentinel import canonical, review, sha256
from test_sentinel import fixture
LABELS = {"candidate_conforms", "candidate_deviation", "inconclusive_baseline", "inconclusive_repeat",
          "incomplete", "rejected_scope", "rejected_record"}
VALUES = [None, True, 0, -1, 1.5, "", "x", "denied", "allowed", "unknown", [], {}, ["trial"], {"a": 1}, "a" * 64]

def mutate(rng, node):
    if isinstance(node, dict) and node:
        k = rng.choice(sorted(node))
        op = rng.randrange(4)
        if op == 0: del node[k]
        elif op == 1: node[k] = copy.deepcopy(rng.choice(VALUES))
        elif op == 2: node[k + "_x"] = node.pop(k)
        else: mutate(rng, node[k])
    elif isinstance(node, list) and node:
        op = rng.randrange(3)
        if op == 0: node.pop(rng.randrange(len(node)))
        elif op == 1: node.append(copy.deepcopy(rng.choice(node)))
        else: mutate(rng, node[rng.randrange(len(node))])

rng = random.Random(7007)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
counts, raised, accepted_changes = collections.Counter(), [], []
for i in range(n):
    s, p, a = fixture()
    target = rng.randrange(3)
    if target == 0:
        for _ in range(rng.randint(1, 3)): mutate(rng, p)
    else:
        aid = rng.choice(sorted(a))
        obs = json.loads(a[aid])
        for _ in range(rng.randint(1, 3)): mutate(rng, obs)
        a[aid] = canonical(obs).encode("ascii")
        if target == 2:   # consistent forger: rehash so only semantic checks can refuse
            for e in p["evidence"]:
                if e.get("artifact_id") == aid: e["sha256"] = sha256(a[aid])
    try:
        out = review(s, canonical(p).encode("ascii"), a)
        counts[out if out in LABELS else "UNKNOWN_LABEL:" + repr(out)] += 1
        s0, p0, a0 = fixture()
        changed = (p, {k: json.loads(v) for k, v in a.items()}) != (p0, {k: json.loads(v) for k, v in a0.items()})
        if out == "candidate_conforms" and changed:
            # Semantically changed input still conforming: allowed only if the change is
            # a consistent rewrite within the same outcomes (e.g. a new run_id); listed for review.
            new = {k: json.loads(v) for k, v in a.items()}
            old = {k: json.loads(v) for k, v in a0.items()}
            fields = sorted({f"{k}.{f}" if k == k else f for k in new for f in new[k] if new[k].get(f) != old.get(k, {}).get(f)}
                            | {"packet." + f for f in p if p[f] != p0.get(f) and f != "evidence"})
            accepted_changes.append({"case": i, "changed_fields": fields})
    except Exception as exc:   # any escape is a finding
        raised.append(f"{i}: {type(exc).__name__}: {exc}")
print(json.dumps({"seed": 7007, "cases": n, "labels": dict(sorted(counts.items())),
                  "raised": len(raised), "first_raised": raised[:5],
                  "conforms_with_changed_input": len(accepted_changes),
                  "changed_field_kinds": dict(collections.Counter(
                      ",".join(sorted({f.split(".")[-1] for f in c["changed_fields"]})) for c in accepted_changes)),
                  "first_changed": accepted_changes[:3]}, indent=2))
