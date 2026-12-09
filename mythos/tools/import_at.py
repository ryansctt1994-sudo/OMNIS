#!/usr/bin/env python3
"""Import AT Checkpoint 002 (Ancient & Hidden Technologies, Pass 4) into the knowledge base.

Two steps, so the knowledge base can be rebuilt without access to Dropbox:

    # 1. parse the four checkpoint files (read from Dropbox /agentic/OMNIS/AT_Checkpoint_002/)
    python3 mythos/tools/import_at.py parse DIR      # writes kb/sources/at_cp002.json

    # 2. merge the parsed records into kb/omnis_kb.json (idempotent)
    python3 mythos/tools/import_at.py merge

DIR must hold part1.md .. part4.md (the four checkpoint parts, in order). The originals
stay where they are; this tool only reads them.

Merge rules (CHARTER.md):
- A record's lane comes from its leading evidence class; the full class string is kept.
- Each claim keeps its checkpoint id, V-level and class. 'Unknown' claims become open
  questions, not claims. 'Unsupported by current evidence' claims stay in the evidence
  lane with verdict 'unsupported', as the charter's mapping table says.
- Corrections are appended, never overwritten: when a record already in the knowledge base
  gets the Pass 4 claims, its earlier Pass 3 claims move to 'superseded_claims' with a
  pointer to what replaced them.
- Relations from the checkpoint's register become typed edges. Transmission needs a source
  (lineage); independent development and shared domain are resemblance only (parallel).
- The checkpoint's 'Synthesis (Mythos layer)' becomes speculation-lane 'inspires' edges
  into house mythology, never evidence.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB_PATH = ROOT / "kb" / "omnis_kb.json"
OUT = ROOT / "kb" / "sources" / "at_cp002.json"
TAG = "AT-CP002"
CHECKED = "AT-CP002 2026-12-08"

# OMNIS evidence class -> lane (CHARTER.md, 'Mapping to the archive's existing grades').
CLASS_LANE = [
    ("Archaeologically documented", "evidence"),
    ("Historically attested in primary sources", "evidence"),
    ("Historically attested", "evidence"),
    ("Materially evidenced", "evidence"),
    ("Academically interpreted", "interpretation"),
    ("Hypothetical reconstruction", "interpretation"),
    ("Disputed", "interpretation"),
    ("Traditionally claimed", "tradition"),
    ("Speculative or anomalous", "speculation"),
    ("Unsupported by current evidence", "evidence"),
    ("Unknown", None),
]
CANONICAL_CLASS = {"Historically attested": "Historically attested in primary sources"}

# Existing knowledge-base ids for records imported in Sweep 001 (kept, never renamed).
EXISTING = {
    "AT-01": "at-01-wootz", "AT-02": "at-02-wind-furnaces", "AT-05": "at-05-delhi-pillar",
    "AT-06": "at-06-roman-concrete", "AT-07": "at-07-lycurgus", "AT-08": "at-08-egyptian-blue",
    "AT-09": "at-09-maya-blue", "AT-11": "at-11-antikythera", "AT-12": "at-12-su-song",
    "AT-13": "at-13-al-jazari", "AT-14": "at-14-qanats", "AT-18": "at-18-khipu",
    "AT-19": "at-19-wayfinding", "AT-22": "at-22-wet-sand", "AT-23": "at-23-chavin",
    "AT-24": "at-24-baghdad-battery", "AT-25": "at-25-dendera",
}
# Ids for records new to the knowledge base.
NEW_IDS = {
    "AT-03": "at-03-african-iron", "AT-04": "at-04-ulfberht", "AT-10": "at-10-rubber",
    "AT-15": "at-15-angkor", "AT-16": "at-16-waru-waru", "AT-17": "at-17-terra-preta",
    "AT-20": "at-20-sunstone", "AT-21": "at-21-inca-masonry", "AT-26": "at-26-greek-fire",
    "AT-27": "at-27-burning-mirrors", "AT-28": "at-28-central-asian-steel",
    "AT-29": "at-29-sri-lankan-crucible", "AT-30": "at-30-pulad-texts", "AT-31": "at-31-meroe-iron",
    "AT-32": "at-32-igbo-ukwu", "AT-33": "at-33-great-zimbabwe", "AT-34": "at-34-marib-dam",
    "AT-35": "at-35-tiwanaku-cramps", "AT-36": "at-36-hohokam-canals",
    "AT-37": "at-37-stick-charts", "AT-38": "at-38-chinese-cast-iron", "AT-39": "at-39-wari-khipus",
}
# Realms for new records, chosen by domain. ANCIENTIS always.
REALMS = {
    "AT-03": ["ANCIENTIS"], "AT-04": ["ANCIENTIS", "MYTHOS"], "AT-10": ["ANCIENTIS", "BIOS"],
    "AT-15": ["ANCIENTIS"], "AT-16": ["ANCIENTIS", "BIOS"], "AT-17": ["ANCIENTIS", "BIOS"],
    "AT-20": ["ANCIENTIS", "COSMOS"], "AT-21": ["ANCIENTIS", "ANOMALIS"],
    "AT-26": ["ANCIENTIS", "ARCANA"], "AT-27": ["ANCIENTIS", "ANOMALIS"],
    "AT-28": ["ANCIENTIS"], "AT-29": ["ANCIENTIS"], "AT-30": ["ANCIENTIS", "ARCANA"],
    "AT-31": ["ANCIENTIS"], "AT-32": ["ANCIENTIS", "MORPHOS"], "AT-33": ["ANCIENTIS"],
    "AT-34": ["ANCIENTIS"], "AT-35": ["ANCIENTIS", "ANOMALIS"], "AT-36": ["ANCIENTIS"],
    "AT-37": ["ANCIENTIS", "COSMOS", "SEMIOSIS"], "AT-38": ["ANCIENTIS"],
    "AT-39": ["ANCIENTIS", "SEMIOSIS", "NUMERUS"],
}
# Relation types in the checkpoint's register -> (edge kind, lane).
RELATION = {
    "documented transmission": ("lineage", "evidence"),
    "hypothesised transmission": ("lineage", "interpretation"),
    "possible contribution": ("lineage", "interpretation"),
    "antecedent": ("lineage", "interpretation"),
    "parallel development": ("parallel", "interpretation"),
    "architectural comparison": ("parallel", "interpretation"),
    "shared domain": ("parallel", "interpretation"),
    "open question": ("parallel", "interpretation"),
}
# The checkpoint's own Mythos-layer synthesis, as house links (speculation only).
SYNTHESIS = [
    ("at-28-central-asian-steel", "great-work",
     "Sealed fire: crucible steel transforms iron shut in a clay vessel in fire, close to the "
     "alchemical sealed vessel. Symbolic only; no source links steelmakers to alchemy (AT-CP002 synthesis)."),
    ("at-39-wari-khipus", "grand-cosmic-loom",
     "Thread as memory: knotted cords that keep accounts are literal weavings of knowledge "
     "(AT-CP002 synthesis). Symbolic, not evidence."),
    ("at-37-stick-charts", "grand-cosmic-loom",
     "Thread as memory: stick charts bind sticks and shells into maps of waves (AT-CP002 synthesis)."),
    ("at-26-greek-fire", "drp",
     "Lost recipes: knowledge compartmentalised, then faded, mirrors DRP's Concealment and "
     "Gradualism themes, as a theme only (AT-CP002 synthesis)."),
    ("at-38-chinese-cast-iron", "loom-and-forge",
     "Many threads, one pattern: Pass 4 keeps finding separate routes to steel, which favours many "
     "threads reaching similar patterns over one hidden source (AT-CP002 synthesis)."),
]


# --------------------------------------------------------------------------- parse

# Short citations for sources with no author-year form.
SHORT = {
    "S09": "Föll, Iron, Steel and Swords (lecture script)",
    "S23": "British Museum object 103021",
    "S29": "ASCE Hohokam landmark page",
    "S33": "Han & Chen, Casting iron in ancient China",
    "S36": "Needham, Wang & Price 1960",
    "S41": "NAU image record 6358",
    "S22": "Vogt 2007",
    "P19": "Erickson, Expedition (Penn Museum)",
    "P22": "Finney 1976 voyage account",
    "P25": "Univ. of Amsterdam on Fall et al. 2014",
    "P07": "IUPAC Chemistry International 2005",
    "P10": "ISIS, First synthetic pigment",
    "P17": "UNESCO WHC 1506",
    "P24": "NOVA Q&A with Protzen",
    "P26": "Stanford CCRMA Chavín project",
    "P30": "Rorres, Burning mirrors (NYU)",
    "P31": "MIT 2.009 mirror test 2005",
}

def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _class_lane(cls):
    """Return (canonical leading class, lane) for a possibly compound class string."""
    head = cls.split(";")[0].strip()
    head = re.sub(r"\s*\(.*\)$", "", head)
    for name, lane in CLASS_LANE:
        if head.startswith(name):
            return CANONICAL_CLASS.get(name, name), lane
    raise ValueError(f"unknown evidence class: {cls!r}")


def parse_bibliography(text):
    bib = {}
    for m in re.finditer(r"^- \*\*([SP]\d+):\*\* (.+)$", text, re.M):
        key, body = m.group(1), m.group(2)
        url = re.search(r"https?://\S+", body)
        access = re.search(r"\(([^()]*(?:\([^()]*\))?[^()]*)\)\s*$", body)
        cite = body[:url.start()].strip() if url else body
        short = re.match(r"^(.*?)\s(\d{4})[a-z]?\.", cite)
        if short:
            authors = re.sub(r",? (?:[A-Z][a-z]?\.(?:-?[A-Z]\.)*\s?)+(?=,| &| et al| \(|$)", "", short.group(1)).strip(" ,")
            authors = re.sub(r"\s*\(tr\.\)", "", authors)
            short_cite = f"{authors} {short.group(2)}"
        else:
            short_cite = cite.split(". ")[0].rstrip(".")
        short_cite = SHORT.get(key, short_cite)
        bib[key] = {"cite": cite, "short": short_cite, "url": url.group(0) if url else "",
                    "access": access.group(1) if access else ""}
    return bib


def parse_records(text):
    recs = []
    for block in re.split(r"^### ", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        m = re.match(r"(AT-\d\d) (.+)", head.strip())
        if not m:
            continue
        rec = {"id": m.group(1), "name": m.group(2).strip(), "claims": []}
        for fm in re.finditer(r"^- \*\*(.+?):\*\* (.+)$", body, re.M):
            rec[fm.group(1).lower().replace(" ", "_")] = fm.group(2).strip()
        for line in body.splitlines():
            if line.startswith(f"| {rec['id']}-C"):
                c = _cells(line)
                rec["claims"].append(dict(zip(
                    ("id", "text", "v", "class", "sources", "locator", "access", "notes"), c)))
        recs.append(rec)
    return recs


def parse_relations(text):
    sec = text.split("## Relations", 1)[1].split("\n## ", 1)[0]
    rels = []
    for line in sec.splitlines():
        if line.startswith("| AT-") or line.startswith("| From") is False and line.startswith("| ") and "AT-" in line:
            c = _cells(line)
            if len(c) == 5 and c[0].startswith("AT-"):
                rels.append(dict(zip(("from", "to", "type", "basis", "sources"), c)))
    return rels


def parse_list_section(text, title):
    sec = text.split(f"## {title}", 1)[1].split("\n## ", 1)[0]
    return [m.group(1).strip() for m in re.finditer(r"^- (.+)$", sec, re.M)]


def parse_disputes(text):
    sec = text.split("## Disputes", 1)[1].split("\n## ", 1)[0]
    out = []
    for line in sec.splitlines():
        if line.startswith("| AT-"):
            out.append(dict(zip(("record", "question", "a", "b", "status"), _cells(line))))
    return out


def dropbox_hash(data):
    """Dropbox content_hash for files under 4 MiB: sha256 of the one block's sha256."""
    return hashlib.sha256(hashlib.sha256(data).digest()).hexdigest()


def cmd_parse(src_dir):
    src = Path(src_dir)
    parts, raw = [], ""
    for i in range(1, 5):
        data = (src / f"part{i}.md").read_bytes()
        parts.append({"part": i, "bytes": len(data), "dropbox_content_hash": dropbox_hash(data)})
        raw += data.decode("utf-8") + "\n"
    records = parse_records(raw)
    ids = [r["id"] for r in records]
    expected = [f"AT-{i:02d}" for i in range(1, 40)]
    if ids != expected:
        raise SystemExit(f"expected AT-01..AT-39 in order, got {ids}")
    out = {
        "source": {
            "title": "OMNIS AT Checkpoint 002 (Pass 4)",
            "dropbox_folder": "/agentic/OMNIS/AT_Checkpoint_002/",
            "compiled": "2026-12-07", "files_modified": "2026-12-08",
            "parts": parts,
            "note": "Parsed by mythos/tools/import_at.py. The originals are unchanged in Dropbox.",
        },
        "records": records,
        "relations": parse_relations(raw),
        "disputes": parse_disputes(raw),
        "unresolved": parse_list_section(raw, "Unresolved questions"),
        "frontier": parse_list_section(raw, "Frontier for Pass 5"),
        "bibliography": parse_bibliography(raw),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n_claims = sum(len(r["claims"]) for r in records)
    print(f"wrote {OUT.relative_to(ROOT.parent)}: {len(records)} records, {n_claims} claims, "
          f"{len(out['relations'])} relations, {len(out['bibliography'])} sources")
    return 0


# --------------------------------------------------------------------------- merge

def _src(codes, locator, bib):
    keys = [k.strip() for k in codes.split(";") if k.strip()]
    names = [f"{bib[k]['short']} ({k})" if k in bib else k for k in keys]
    s = "; ".join(names)
    return f"{s}, {locator}" if s and locator else s


def kb_id(at):
    return EXISTING.get(at) or NEW_IDS[at]


def claim_entry(c, bib):
    cls, lane = _class_lane(c["class"])
    e = {"lane": lane, "text": c["text"], "src": _src(c["sources"], c["locator"], bib),
         "id": c["id"], "v": c["v"], "class": c["class"]}
    if cls == "Unsupported by current evidence":
        e["verdict"] = "unsupported"
    elif cls == "Disputed":
        e["verdict"] = "disputed"
    if c.get("notes"):
        e["note"] = c["notes"]
    if not e["src"]:
        del e["src"]
    return e


def build_node(rec, bib, questions):
    cls, lane = _class_lane(rec["evidence_class"])
    claims, qs = [], []
    for c in rec["claims"]:
        if _class_lane(c["class"])[1] is None:      # Unknown: an open question, not a claim
            qs.append(f"{c['text']} ({c['id']}, {c['v']}: {c.get('notes') or 'unknown'})")
        else:
            claims.append(claim_entry(c, bib))
    qs += questions
    summary = (f"{rec['domain']} · {rec['region']} · {rec['period']}. "
               f"{rec.get('pass_4_annotation', '')}").strip()
    return {
        "id": kb_id(rec["id"]), "title": rec["name"], "realms": REALMS.get(rec["id"], ["ANCIENTIS"]),
        "kind": "subject", "lane": lane, "class": cls, "summary": summary,
        "claims": claims, "questions": qs, "origin": rec["id"], "checked": f"{CHECKED} {rec['v_level']}",
        "record": {
            "checkpoint": TAG, "v": rec["v_level"], "evidence_class": rec["evidence_class"],
            "status": rec.get("status", ""), "source_quality": rec.get("source_quality", ""),
            "accessibility": rec.get("accessibility", ""),
            "physical_existence": rec.get("physical_existence", ""),
            "cultural_authority": rec.get("cultural_authority", ""),
        },
    }


def merge(kb, cp):
    bib = cp["bibliography"]
    by_id = {n["id"]: n for n in kb["nodes"]}
    # open questions per record, from the dispute and unresolved registers
    qmap = {}
    for d in cp["disputes"]:
        qmap.setdefault(d["record"], []).append(
            f"{d['question']} A: {d['a']}. B: {d['b']}. Status: {d['status']}.")
    for u in cp["unresolved"]:
        for at in re.findall(r"AT-\d\d", u):
            if not any(u.split(" (")[0] in q for q in qmap.get(at, [])):
                qmap.setdefault(at, []).append(re.sub(r"\s*\(AT-\d\d(?:, AT-\d\d)*\)(?=[?.]?$)", "", u))
    added, updated = 0, 0
    for rec in cp["records"]:
        new = build_node(rec, bib, qmap.get(rec["id"], []))
        old = by_id.get(new["id"])
        if old is None:
            kb["nodes"].append(new)
            by_id[new["id"]] = new
            added += 1
            continue
        if old.get("record", {}).get("checkpoint") == TAG:   # already merged: refresh in place
            for k in ("claims", "checked", "record", "class", "lane"):
                old[k] = new[k]
            old["questions"] = list(dict.fromkeys(old.get("questions", []) + new["questions"]))
            continue
        superseded = [dict(c, superseded_by=TAG) for c in old.get("claims", [])]
        old.setdefault("superseded_claims", []).extend(superseded)
        old["claims"] = new["claims"]
        old["questions"] = list(dict.fromkeys(old.get("questions", []) + new["questions"]))
        old["checked"], old["record"] = new["checked"], new["record"]
        old["class"], old["lane"] = new["class"], new["lane"]
        old["summary"] = old["summary"].rstrip() + " Pass 4: " + rec.get("pass_4_annotation", "")
        updated += 1
    pairs = {frozenset((e["a"], e["b"])) for e in kb["edges"]}
    edges = 0
    for r in cp["relations"]:
        if not (r["from"].startswith("AT-") and r["to"].startswith("AT-")):
            continue      # links to things outside the graph stay as claims on the record
        kind, lane = RELATION[r["type"]]
        a, b = kb_id(r["from"]), kb_id(r["to"])
        if frozenset((a, b)) in pairs:
            continue
        kb["edges"].append({"a": a, "b": b, "kind": kind, "lane": lane,
                            "note": f"{r['type'].capitalize()}: {r['basis']} ({TAG}; {r['sources']})."})
        pairs.add(frozenset((a, b)))
        edges += 1
    for a, b, note in SYNTHESIS:
        if b in by_id and frozenset((a, b)) not in pairs:
            kb["edges"].append({"a": a, "b": b, "kind": "inspires", "lane": "speculation", "note": note})
            pairs.add(frozenset((a, b)))
            edges += 1
    # the project node records the import
    proj = by_id.get("ancient-tech-atlas")
    if proj is not None:
        proj["checked"] = CHECKED
        for at in cp["records"]:
            k = frozenset(("ancient-tech-atlas", kb_id(at["id"])))
            if k not in pairs:
                kb["edges"].append({"a": "ancient-tech-atlas", "b": kb_id(at["id"]), "kind": "instance",
                                    "lane": "evidence", "note": f"{at['id']} in AT Checkpoint 002."})
                pairs.add(k)
                edges += 1
    return added, updated, edges


def cmd_merge():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from validate_kb import validate
    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    cp = json.loads(OUT.read_text(encoding="utf-8"))
    added, updated, edges = merge(kb, cp)
    errs = validate(kb)
    if errs:
        print("merge would make the knowledge base invalid:", *errs[:20], sep="\n  ")
        return 1
    KB_PATH.write_text(json.dumps(kb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"merged {TAG}: {added} new records, {updated} updated, {edges} new edges; "
          f"{len(kb['nodes'])} nodes, {len(kb['edges'])} edges")
    return 0


def main(argv):
    if len(argv) >= 3 and argv[1] == "parse":
        return cmd_parse(argv[2])
    if len(argv) == 2 and argv[1] == "merge":
        return cmd_merge()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
