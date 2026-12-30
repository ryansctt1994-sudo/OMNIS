import json
import tempfile
import unittest
from pathlib import Path
from omnis import Ledger

def record(id, rev=1, edges=(), branch="genesis"):
    return {"id": id, "title": id, "revision": rev, "status": "provisional", "provenance": {"branch": branch}, "relations": [{"type": t, "target": target} for t,target in edges]}

class Tests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger(":memory:")
    def tearDown(self):
        self.ledger.close()
    def test_append_and_collision(self):
        r = record("G001")
        self.assertTrue(self.ledger.put(r))
        self.assertFalse(self.ledger.put(r))
        with self.assertRaises(ValueError):
            self.ledger.put(dict(r, title="changed"))
        self.ledger.put(record("G001", 2))
        self.assertEqual(len(self.ledger.history("G001")), 2)
    def test_dependency_propagation(self):
        for r in [record("G001"), record("H001", edges=[("depends_on","G001")]), record("H002", edges=[("derived_from","H001")]), record("H003", edges=[("related","G001")])]:
            self.ledger.put(r)
        self.ledger.put(record("G001", 2))
        self.assertEqual([r["affected"] for r in self.ledger.review_queue()], ["H001","H002"])
        self.assertEqual(self.ledger.get("H001")["status"], "provisional")
    def test_cycle(self):
        self.ledger.put(record("G001", edges=[("depends_on","G002")]))
        self.ledger.put(record("G002", edges=[("depends_on","G001")]))
        self.ledger.put(record("G001", 2, [("depends_on","G002")]))
        self.assertEqual(self.ledger.affected("G001"), ["G002"])
    def test_namespace_and_missing(self):
        self.ledger.put(record("H030"))
        self.ledger.put(record("AR:H030", edges=[("extends","H033")], branch="Aristotle"))
        self.assertEqual(len(self.ledger.current()), 2)
        self.assertEqual(self.ledger.unresolved()[0]["target"], "H033")
        with self.assertRaises(ValueError):
            self.ledger.put(record("H030",2,branch="Aristotle"))
    def test_ingest_atomic_and_syllabus(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"delta.json"
            p.write_text(json.dumps({"new_records":{"syllabus_candidates":[record("LS001")]},"external_proposals":[record("AR:H030",branch="Aristotle")]}))
            self.assertEqual(self.ledger.ingest(p),2)
            self.assertEqual(self.ledger.ingest(p),0)
            self.assertEqual(len(self.ledger.syllabus()),1)
            p.write_text(json.dumps([record("G001"),record("G002",2)]))
            with self.assertRaises(ValueError):
                self.ledger.ingest(p)
            self.assertIsNone(self.ledger.get("G001"))

if __name__ == "__main__":
    unittest.main()
