#!/usr/bin/env python3
"""Compare the federated Creature Atlas (checkpoint 004 baseline) with the KB.

Reads the archived upload research/uploads-2026-12-09/OMNIS_005_staging.zip in
memory (nothing is extracted), verifies the staging manifest's hashes, opens the
nested Inputs/OMNIS_checkpoint_004.zip, and writes kb/sources/federated_atlas.json.

    python3 mythos/tools/federated_atlas.py           # write
    python3 mythos/tools/federated_atlas.py --check   # exit 1 if stale

The output is a comparison, not an import: no record is copied into the KB and
no grade is changed. Checkpoint 005 is staging only; Ryan alone approves canon.
"""
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGING = ROOT / "research" / "uploads-2026-12-09" / "OMNIS_005_staging.zip"
OUT = ROOT / "kb" / "sources" / "federated_atlas.json"
SRC = ROOT / "kb" / "sources"


def load_staging():
    outer = zipfile.ZipFile(STAGING)
    manifest = json.loads(outer.read("manifest.json"))
    for name, digest in manifest["files"].items():
        if hashlib.sha256(outer.read(name)).hexdigest() != digest:
            raise SystemExit(f"staging manifest hash mismatch: {name}")
    inner = zipfile.ZipFile(io.BytesIO(outer.read("Inputs/OMNIS_checkpoint_004.zip")))
    cp = json.loads(inner.read("manifest.json"))
    records = json.loads(inner.read("records.json"))
    staging = {n: outer.read("Staging/" + n).decode("utf-8")
               for n in ("disagreement_register.csv", "duplicate_registry.csv", "approval_register.csv")}
    return manifest, cp, records, staging


def names(rec):
    payload = json.loads(rec["legacy_payload"]) if rec["legacy_payload"] else {}
    alt = payload.get("alternative_names") or []
    return [rec["name"]] + ([alt] if isinstance(alt, str) else list(alt))


def csv_rows(text):
    import csv
    return list(csv.DictReader(io.StringIO(text)))


def build():
    manifest, cp, records, staging = load_staging()
    by = {r["record_id"]: r for r in records}
    ns = Counter(r["namespace"] for r in records)

    audit = json.loads((SRC / "creature_audit_002.json").read_text(encoding="utf-8"))["records"]
    grade_mismatch = [a["omn_id"] for a in audit
                      if by.get(a["omn_id"], {}).get("independent_audit_v") != a["v_level"]
                      or by[a["omn_id"]]["name"] != a["name"]]
    audited = {a["omn_id"] for a in audit}
    omn = sorted(k for k in by if by[k]["namespace"] == "OMN")
    unaudited = [k for k in omn if k not in audited]

    at_kb = {r["id"]: r["name"] for r in json.loads((SRC / "at_cp002.json").read_text(encoding="utf-8"))["records"]}
    at_cp = sorted(k for k in by if by[k]["namespace"] == "AT")

    crypt = json.loads((SRC / "cryptid_crosswalk.json").read_text(encoding="utf-8"))["entries"]
    aliases = {"Wendigo": "Windigo"}
    cryptids = []
    for e in crypt:
        target = aliases.get(e["name"], e["name"]).lower()
        hit = [k for k in omn if any(target == n.lower() for n in names(by[k]))]
        cryptids.append({"name": e["name"], "atlas_id": hit[0] if hit else None,
                         "audit_v": (by[hit[0]]["independent_audit_v"] or None) if hit else None})

    return {
        "meta": {
            "built_by": "tools/federated_atlas.py",
            "source": "research/uploads-2026-12-09/OMNIS_005_staging.zip -> Inputs/OMNIS_checkpoint_004.zip",
            "staging_manifest": {k: manifest[k] for k in ("checkpoint", "status", "baseline", "canonical_changes", "approval")},
            "rule": "A comparison, not an import. No grade is changed here; checkpoint 005 is staging only.",
        },
        "checkpoint_004": {
            "records": len(records), "by_namespace": dict(sorted(ns.items())),
            "independent_audit_v": dict(sorted(Counter(r["independent_audit_v"] or "unaudited" for r in records).items())),
            "original_labels_OMN": dict(sorted(Counter(by[k]["original_verification_label"] for k in omn).items())),
        },
        "creature_audit_vs_kb": {
            "kb_audit_records": len(audit), "all_in_checkpoint_004": audited <= set(omn),
            "grade_or_name_mismatches": grade_mismatch,
            "unaudited_OMN": len(unaudited), "unaudited_OMN_ids": unaudited,
        },
        "checkpoint_lineage": {
            "checkpoint_001_entities": 193,
            "added_after_001": [k for k in omn if k > "OMN-00193"],
        },
        "at_branch": {
            "in_checkpoint_004": len(at_cp), "in_kb": len(at_kb),
            "kb_only": sorted(set(at_kb) - set(at_cp)),
            "checkpoint_only": sorted(set(at_cp) - set(at_kb)),
        },
        "an_branch": {"in_checkpoint_004": [f"{k} {by[k]['name']}" for k in sorted(by) if by[k]["namespace"] == "AN"],
                      "in_kb": 0},
        "staging_registers": {n: csv_rows(t) for n, t in staging.items()},
        "cryptid_codex_vs_atlas": {
            "entries": cryptids,
            "in_atlas": sum(c["atlas_id"] is not None for c in cryptids),
            "in_atlas_audited": sum(c["audit_v"] is not None for c in cryptids),
            "not_in_atlas": [c["name"] for c in cryptids if c["atlas_id"] is None],
        },
    }


def render():
    return json.dumps(build(), indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    new = render()
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == new
        print("federated atlas", "up to date" if ok else "STALE")
        sys.exit(0 if ok else 1)
    OUT.write_text(new, encoding="utf-8")
    d = json.loads(new)
    print(d["checkpoint_004"]["by_namespace"], "| mismatches:", d["creature_audit_vs_kb"]["grade_or_name_mismatches"],
          "| unaudited OMN:", d["creature_audit_vs_kb"]["unaudited_OMN"], "| AT kb_only:", d["at_branch"]["kb_only"],
          "| cryptids in atlas:", d["cryptid_codex_vs_atlas"]["in_atlas"], "audited:", d["cryptid_codex_vs_atlas"]["in_atlas_audited"])
