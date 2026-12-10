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

if __name__ == "__main__":
    unittest.main()
