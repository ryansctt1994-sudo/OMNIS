"""Additive VERITAS contract for proposed comparative research records."""
LANES = {"evidence", "tradition", "interpretation", "speculation"}
RELATIONS = {"documented_influence", "structural_resemblance", "shared_terminology",
             "philosophical_compatibility", "contradiction", "speculative_association"}

SYMMETRIC = RELATIONS - {"documented_influence"}

def valid_id(key):
    return isinstance(key, str) and key.count(":") == 1 and all(
        part and not any(c.isspace() for c in part) for part in key.split(":"))

def validate(records, sources, edges):
    """Validate references and lane constraints, not truth or source independence."""
    errors = []
    if not isinstance(records, list) or not isinstance(edges, list):
        return ["records and edges must be lists"]
    if not isinstance(sources, (dict, set, list, tuple)) or any(not isinstance(s, str) for s in sources):
        return ["sources must contain string identifiers"]
    if any(not valid_id(s) for s in sources):
        errors.append("invalid namespaced source identifier")
    if len(sources) != len(set(sources)):
        errors.append("duplicate source identifier")
    ids = set()
    for r in records:
        if not isinstance(r, dict):
            errors.append("record must be an object")
            continue
        key = r.get("id")
        if not valid_id(key):
            errors.append("missing namespaced record id")
            continue
        if key in ids:
            errors.append("duplicate record: " + key)
        ids.add(key)
        if not isinstance(r.get("lane"), str) or r.get("lane") not in LANES:
            errors.append("invalid lane: " + key)
        refs = r.get("sources", [])
        if not isinstance(refs, list) or any(not isinstance(s, str) or s not in sources for s in refs):
            errors.append("unresolved source: " + key)
        elif len(refs) != len(set(refs)):
            errors.append("duplicate record source: " + key)
        elif r.get("lane") == "evidence" and not refs:
            errors.append("evidence without source: " + key)
        if r.get("canonical") is not False:
            errors.append("canonical status not explicitly false: " + key)
    seen = set()
    for e in edges:
        if not isinstance(e, dict):
            errors.append("edge must be an object")
            continue
        a, b, kind, lane = (e.get(k) for k in ("a", "b", "kind", "lane"))
        if not all(isinstance(x, str) for x in (a, b, kind, lane)):
            errors.append("edge fields must be strings")
            continue
        if a not in ids or b not in ids or a == b:
            errors.append("invalid edge endpoints")
        if kind not in RELATIONS or lane not in LANES:
            errors.append("invalid edge type or lane")
        edge_key = (*sorted((a, b)), kind) if kind in SYMMETRIC else (a, b, kind)
        if edge_key in seen:
            errors.append("duplicate typed edge")
        seen.add(edge_key)
        if not isinstance(e.get("note"), str) or not e["note"].strip():
            errors.append("edge requires rationale")
        refs = e.get("sources", [])
        valid_refs = isinstance(refs, list) and all(isinstance(s,str) and s in sources for s in refs)
        if not valid_refs:
            errors.append("unresolved edge source")
        elif len(refs) != len(set(refs)):
            errors.append("duplicate edge source")
        if lane == "evidence" and (not valid_refs or not refs):
            errors.append("evidence edge requires source")
        if kind == "documented_influence" and (not valid_refs or not refs):
            errors.append("influence requires its own source")
        if kind == "structural_resemblance" and lane == "evidence":
            errors.append("resemblance cannot establish influence or evidence")
        if kind == "speculative_association" and lane != "speculation":
            errors.append("speculative association requires speculation lane")
    return errors
