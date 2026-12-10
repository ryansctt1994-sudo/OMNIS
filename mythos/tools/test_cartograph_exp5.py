import json
import unittest
from pathlib import Path
from veritas import validate

class Expedition005Tests(unittest.TestCase):
    def test_staged_index(self):
        path = Path(__file__).resolve().parents[1] / "kb/sources/cartograph_exp5_index.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(validate(data["records"], data["sources"], data["edges"]), [])
        self.assertEqual(len(data["records"]), 10)
        self.assertEqual(len(set(data["sources"])), 10)
        self.assertEqual(sum(r["lane"] == "tradition" for r in data["records"]), 7)
        self.assertTrue(all(r["canonical"] is False for r in data["records"]))

    def test_source_register_crosswalk(self):
        root = Path(__file__).resolve().parents[1] / "kb/sources"
        index = json.loads((root / "cartograph_exp5_index.json").read_text(encoding="utf-8"))
        sources = json.loads((root / "cartograph_exp5_sources.json").read_text(encoding="utf-8"))
        ids = ["cartograph:" + s["id"] for s in sources]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(index["sources"]))
        self.assertEqual(validate(index["records"], set(ids), index["edges"]), [])

class NativeCorpusTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]
    native = root / "research/cartograph/expedition-005"
    staged = root / "kb/sources"

    def test_native_manifest(self):
        import hashlib
        manifest = json.loads((self.native / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "noncanonical first tranche")
        expected = {"MASTER_REPORT.md", "CONTRADICTION_UPDATES.md", "MODEL_COMPARISON.csv",
                    "HYPOTHESES.md", "SOURCE_REGISTER.json", "DISCOVERY_REGISTER.json"}
        self.assertEqual(set(manifest["files"]), expected)
        for name, digest in manifest["files"].items():
            with self.subTest(member=name):
                self.assertEqual(hashlib.sha256((self.native / name).read_bytes()).hexdigest(), digest)

    def test_native_discovery_projection(self):
        native = json.loads((self.native / "DISCOVERY_REGISTER.json").read_text(encoding="utf-8"))
        projected = json.loads((self.staged / "cartograph_exp5_index.json").read_text(encoding="utf-8"))
        expected = [dict(id="cartograph:" + r["id"], title=r["title"], lane=r["lane"].lower(),
                         sources=["cartograph:" + r["source_id"]], canonical=False) for r in native]
        self.assertEqual(projected["records"], expected)
        self.assertEqual(json.loads((self.native / "SOURCE_REGISTER.json").read_text(encoding="utf-8")),
                         json.loads((self.staged / "cartograph_exp5_sources.json").read_text(encoding="utf-8")))

    def test_native_contradiction_projection(self):
        expected = {}
        for line in (self.native / "CONTRADICTION_UPDATES.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("- EXP5-C"):
                identifier, body = line[2:].split(": ", 1)
                self.assertNotIn("cartograph:" + identifier, expected)
                expected["cartograph:" + identifier] = body
        exhibits = json.loads((self.staged / "cartograph_exp5_museum_candidates.json").read_text(encoding="utf-8"))["exhibits"]
        self.assertEqual(len(expected), 5)
        self.assertEqual(len(exhibits), len(expected))
        self.assertEqual({e["id"]: e["original"] for e in exhibits}, expected)
        self.assertTrue(all(e["lane"] == "interpretation" and e["canonical"] is False for e in exhibits))

class ObservatoryPayloadTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]

    def test_generated_payload_current(self):
        from build_cartograph import render
        self.assertEqual((self.root / "observatory/cartograph.js").read_bytes(),
                         render(self.root).encode("utf-8"))

    def test_native_tampering_rejected(self):
        import shutil
        import tempfile
        from build_cartograph import payload
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(self.root / "research/cartograph/expedition-005",
                            root / "research/cartograph/expedition-005")
            shutil.copytree(self.root / "kb/sources", root / "kb/sources")
            native = root / "research/cartograph/expedition-005/MASTER_REPORT.md"
            native.write_bytes(native.read_bytes() + b"tampered")
            with self.assertRaisesRegex(ValueError, "native checksum mismatch"):
                payload(root)

    def test_rewritten_manifest_rejected(self):
        import hashlib
        import shutil
        import tempfile
        from build_cartograph import payload
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            native = root / "research/cartograph/expedition-005"
            shutil.copytree(self.root / "research/cartograph/expedition-005", native)
            shutil.copytree(self.root / "kb/sources", root / "kb/sources")
            report = native / "MASTER_REPORT.md"
            report.write_bytes(report.read_bytes() + b"tampered")
            manifest = native / "MANIFEST.json"
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["files"][report.name] = hashlib.sha256(report.read_bytes()).hexdigest()
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "native manifest checksum mismatch"):
                payload(root)

    def test_unresolved_relationship_rejected(self):
        import shutil
        import tempfile
        from build_cartograph import payload
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(self.root / "research/cartograph/expedition-005",
                            root / "research/cartograph/expedition-005")
            shutil.copytree(self.root / "kb/sources", root / "kb/sources")
            index = root / "kb/sources/cartograph_exp5_index.json"
            data = json.loads(index.read_text(encoding="utf-8"))
            data["edges"][0]["b"] = "cartograph:missing"
            index.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid edge endpoints"):
                payload(root)

class SourceDependencyTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]

    def test_dependency_report_current(self):
        from source_dependencies import render
        self.assertEqual((self.root / "kb/sources/cartograph_exp5_dependencies.json").read_bytes(),
                         render(self.root).encode("utf-8"))

    def test_shared_work_not_independent(self):
        from build_cartograph import payload
        from source_dependencies import audit, WORKS
        report = audit(payload(self.root))
        self.assertEqual(report["citation_count"], 10)
        self.assertEqual(report["recorded_work_count"], 9)
        self.assertEqual(report["work_groups"][WORKS["EXP5-S005"]], ["EXP5-S005", "EXP5-S006"])
        self.assertEqual(set(report["source_review"].values()), {"unassessed"})
        self.assertTrue(all(e["independence_status"] == "unassessed" for e in report["relationships"]))

    def test_distinct_hosts_not_corroboration(self):
        from build_cartograph import payload
        from source_dependencies import audit
        data = payload(self.root)
        data["edges"][0]["sources"] = ["cartograph:EXP5-S005", "cartograph:EXP5-S006"]
        report = audit(data)
        self.assertTrue(report["relationships"][0]["shares_recorded_work"])
        self.assertFalse(report["relationships"][1]["shares_recorded_work"])
        self.assertEqual(report["relationships"][1]["independence_status"], "unassessed")

    def test_unknown_work_mapping_rejected(self):
        from build_cartograph import payload
        from source_dependencies import audit
        data = payload(self.root)
        data["sources"][0]["id"] = "EXP5-S999"
        with self.assertRaisesRegex(ValueError, "updated work mapping"):
            audit(data)

    def test_bad_relationship_reference_rejected(self):
        from build_cartograph import payload
        from source_dependencies import audit
        data = payload(self.root)
        data["edges"][0]["sources"] = ["other:EXP5-S005"]
        with self.assertRaisesRegex(ValueError, "unresolved source dependency"):
            audit(data)

if __name__ == "__main__":
    unittest.main()
