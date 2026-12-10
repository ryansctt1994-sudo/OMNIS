"""Additive VERITAS contract for proposed comparative research records."""
LANES = {"evidence", "tradition", "interpretation", "speculation"}
RELATIONS = {"documented_influence", "structural_resemblance", "shared_terminology",
             "philosophical_compatibility", "contradiction", "speculative_association"}

def validate(records, sources, edges):
    """Validate references and lane constraints, not truth or source independence."""
    errors = []
    ids = set()
    for r in records:
        key = r.get("id")
        if not isinstance(key, str) or ":" not in key or any(not x.strip() for x in key.split(":")):
            errors.append("missing namespaced record id")
            continue
        if key in ids:
            errors.append("duplicate record: " + key)
        ids.add(key)
        if r.get("lane") not in LANES:
            errors.append("invalid lane: " + key)
        refs = r.get("sources", [])
        if not isinstance(refs, list) or any(not isinstance(s, str) or s not in sources for s in refs):
            errors.append("unresolved source: " + key)
        elif r.get("lane") == "evidence" and not refs:
            errors.append("evidence without source: " + key)
        if r.get("canonical") is not False:
            errors.append("canonical status not explicitly false: " + key)
    seen = set()
    for e in edges:
        a, b, kind, lane = (e.get(k) for k in ("a", "b", "kind", "lane"))
        if a not in ids or b not in ids or a == b:
            errors.append("invalid edge endpoints")
        if kind not in RELATIONS or lane not in LANES:
            errors.append("invalid edge type or lane")
        if (a,b,kind) in seen:
            errors.append("duplicate typed edge")
        seen.add((a,b,kind))
        if not isinstance(e.get("note"), str) or not e["note"].strip():
            errors.append("edge requires rationale")
        refs = e.get("sources", [])
        valid_refs = isinstance(refs, list) and all(isinstance(s,str) and s in sources for s in refs)
        if not valid_refs:
            errors.append("unresolved edge source")
        if kind == "documented_influence" and (not valid_refs or not refs):
            errors.append("influence requires its own source")
        if kind == "structural_resemblance" and lane == "evidence":
            errors.append("resemblance cannot establish influence or evidence")
        if kind == "speculative_association" and lane != "speculation":
            errors.append("speculative association requires speculation lane")
    return errors
