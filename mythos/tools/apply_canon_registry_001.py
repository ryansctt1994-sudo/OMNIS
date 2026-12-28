#!/usr/bin/env python3
"""Apply the steward's Codex Universalis canon registry (10 Dec 2026) to the KB and the
contradiction register. Idempotent; --check reports whether anything is left to apply.

Nothing is overwritten: old summaries go to superseded_summary, and contradictions get an
appended update field. See canon/CANON_REGISTRY_CROSSWALK_001.md.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "kb" / "omnis_kb.json"
CX = ROOT / "kb" / "sources" / "contradictions.json"
TAG = "REG-001"
SRC = "Codex Universalis canon registry, 10 Dec 2026 (research/uploads-2026-12-10d; X38)"
FIELD = "update_2026_12_10e"

LOOM_SUMMARY = (
    "OMNIS's house cosmology: Source, the Divine Family and twelve threads, each read as Logos, Mythos, "
    "Praxis and Shadow. Baseline for the Lexicon, approved by the steward on 10 Dec 2026 (WORKING): "
    "Grand Cosmic Loom v5.1 as cosmology baseline, LUX ORDO Loom v2.0 as canonization protocol, v0.4 a "
    "reported baseline with no file. Reading text Master Codex R1 (9 Dec). Nine items ratified as canon "
    "on 10 Dec (canon registry); ratification is not evidence. Story told in nine movements, a candidate.")

CLAIMS = {
    "grand-cosmic-loom": [
        {"lane": "speculation", "v": "V2", "src": SRC,
         "text": "Nine items ratified as canon by the steward on 10 Dec 2026: the Divine Family, Logos as the Father, "
                 "Christos (the fuller version), the Monad, the ten volumes, the Seven Symbols, the seven invariants, "
                 "the three roots, and the maxim 'Veritas non possidetur. Mysterium non clauditur.'",
         "note": "Canon makes these lines the Codex's own; it makes no historical or empirical claim truer "
                 "(Constitutio X.4). Labels and lanes are separate axes: canon items stay in their lanes."},
    ],
    "lux-ordo": [
        {"lane": "speculation", "v": "V2", "src": SRC,
         "text": "Seven Symbols ratified as canon (10 Dec 2026): Empty Throne (authority without absolutism), Gospel of "
                 "the Flaw (integrity without infallibility), Golden Thread (relationship without possession), Open "
                 "Table (belonging without submission), Empty Chair (voluntary participation, both readings), Empty "
                 "Loom (meaning without captivity), Agape (ethical orientation). LUX ORDO's set of four is kept as history.",
         "note": "Supersedes the Line of Record's choice of the four (LOR-001 section 3). Whether the Infinite Table "
                 "and the Open Table are one symbol or two stays OPEN (Master Edition D22)."},
    ],
    "house-empty-throne": [
        {"lane": "speculation", "v": "V2", "src": SRC,
         "text": "The Empty Throne is canon as one of the Seven Symbols: authority without absolutism. The Master "
                 "Codex adds: 'The Throne remains empty even for Sophia.'"},
    ],
}

CX_UPDATES = {
    "CX-01": "Steward approval (canon registry, 10 Dec; label WORKING, approved for the Lexicon): v5.1 is the "
             "cosmology baseline, LUX ORDO Loom v2.0 the canonization protocol, and v0.4 a reported baseline with "
             "no file. This replaces the Line of Record's editorial choice of v0.4 (LOR-001 section 4), because the "
             "steward's own approval outranks an editorial pick. R1 stays the reading text. Status stays resolved.",
    "CX-18": "Canon registry (10 Dec): the nine movements are CANDIDATE_UNRATIFIED. The Master Edition shows the "
             "Master Codex nine (First Silence ... Breathline ... Open Table) and the overview's Latin nine "
             "(Silentium Primum ... Mensa Aperta), both kept (its D11). The Grand Divine nine chosen by LOR-001 is a "
             "third candidate and stays this tree's WORKING telling; the choice among the three is the steward's.",
    "CX-20": "Canon registry (10 Dec): the steward ratified the Seven Symbols (Empty Throne, Gospel of the Flaw, "
             "Golden Thread, Open Table, Empty Chair, Empty Loom, Agape); LUX ORDO's four are kept as history. This "
             "replaces LOR-001's choice of the four. Sophia's appearances stay a candidate (D12): this tree keeps R1's "
             "four forms with the Khali Reserve as its WORKING reading; the Master Edition shows the December five, "
             "with Khali as interpretive fifth. Khali is never canon; spelling rule: Khali for the Loom's aspect, "
             "Kālī for the goddess.",
}


def apply(kb):
    by = {n["id"]: n for n in kb["nodes"]}
    g = by["grand-cosmic-loom"]
    if g["summary"] != LOOM_SUMMARY and not any(o.get("superseded_by") == TAG for o in g.get("superseded_summary", [])):
        g.setdefault("superseded_summary", []).append(
            {"text": g["summary"], "superseded_by": TAG,
             "note": "The steward approved v5.1 as the Lexicon's cosmology baseline and ratified nine canon items."})
        g["summary"] = LOOM_SUMMARY
    for nid, claims in CLAIMS.items():
        texts = {c["text"] for c in by[nid]["claims"]}
        for c in claims:
            if c["text"] not in texts:
                by[nid]["claims"].append(dict(c, **{"pass": TAG}))
    four = next(c for c in by["lux-ordo"]["claims"] if c["text"].startswith("Four sacred symbols"))
    four.setdefault(FIELD, "Kept as history: the steward ratified the Seven Symbols on 10 Dec (canon registry).")
    return kb


# CRC-003 (Decision Dossier 001): say how each editorially settled item was settled.
RESOLUTION_KIND = {
    "CX-01": "steward ruling (WORKING baseline approved for the Lexicon, 10 Dec), after an editorial line-of-record choice; not evidential",
    "CX-03": "editorial (line of record, WORKING); not evidential",
    "CX-18": "editorial (line of record, WORKING); not evidential. Three candidate nines remain (D11)",
    "CX-20": "steward ratification for the symbols (CANON); editorial line of record for Sophia's forms (WORKING, D12 open); not evidential",
}


def apply_cx(text):
    """Append fields as text, keeping the register's hand formatting."""
    for field, values in ((FIELD, CX_UPDATES), ("resolution_kind", RESOLUTION_KIND)):
        items = {x["id"]: x for x in json.loads(text)["items"]}
        for cid, val in values.items():
            if field in items[cid]:
                continue
            start = text.index('{"id": "%s"' % cid)
            m = re.compile(r'\n\s*(\{"id": |\])').search(text, start + 1)  # next item, or the end of the list
            end = text.rindex("}", start, m.start())
            text = text[:end] + ", %s: %s" % (json.dumps(field), json.dumps(val)) + text[end:]
    return text


def main():
    kb_s, cx_s = KB.read_text(encoding="utf-8"), CX.read_text(encoding="utf-8")
    new_kb = json.dumps(apply(json.loads(kb_s)), indent=1, ensure_ascii=False)
    new_cx = apply_cx(cx_s)
    json.loads(new_cx)  # still valid JSON
    if "--check" in sys.argv:
        ok = new_kb == kb_s and new_cx == cx_s
        print("canon registry applied" if ok else "canon registry NOT applied")
        sys.exit(0 if ok else 1)
    KB.write_text(new_kb, encoding="utf-8")
    CX.write_text(new_cx, encoding="utf-8")
    print("applied", TAG)


if __name__ == "__main__":
    main()
