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

if __name__ == "__main__":
    unittest.main()
