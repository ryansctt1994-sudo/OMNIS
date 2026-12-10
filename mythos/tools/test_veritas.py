import unittest
from veritas import validate

class VeritasTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            dict(id="cartograph:EXP5-D001", lane="tradition", sources=["cartograph:EXP5-S001"], canonical=False),
            dict(id="cartograph:EXP5-D002", lane="tradition", sources=["cartograph:EXP5-S002"], canonical=False)]
        self.sources = {"cartograph:EXP5-S001", "cartograph:EXP5-S002"}
        self.edge = dict(a=self.records[0]["id"], b=self.records[1]["id"],
                         kind="contradiction", lane="interpretation", note="Different accounts of self", sources=sorted(self.sources))

    def check(self):
        return validate(self.records, self.sources, [self.edge])

    def test_positive(self):
        self.assertEqual(self.check(), [])

    def test_duplicate(self):
        self.records.append(self.records[0].copy())
        self.assertTrue(self.check())

    def test_missing_source(self):
        self.records[0]["sources"] = ["missing"]
        self.assertTrue(self.check())

    def test_canonical(self):
        self.records[0]["canonical"] = True
        self.assertTrue(self.check())

    def test_dangling_edge(self):
        self.edge["b"] = "missing"
        self.assertTrue(self.check())

    def test_influence_without_source(self):
        self.edge.update(kind="documented_influence", sources=[])
        self.assertTrue(self.check())

    def test_resemblance_promotion(self):
        self.edge.update(kind="structural_resemblance", lane="evidence")
        self.assertTrue(self.check())

    def test_speculative_promotion(self):
        self.edge.update(kind="speculative_association", lane="tradition")
        self.assertTrue(self.check())

    def test_evidence_without_source(self):
        self.records[0].update(lane="evidence", sources=[])
        self.assertTrue(self.check())

    def test_malformed_inputs(self):
        for records, sources, edges in [
            (None, {}, []), ([None], {}, []), ([], {}, [None]),
            ([], {}, [{"a": []}]), ([], [[]], []),
            ([dict(id="x:y", lane=[], canonical=False)], {}, []),
        ]:
            with self.subTest(records=records, sources=sources, edges=edges):
                self.assertTrue(validate(records, sources, edges))

    def test_reversed_symmetric_duplicate(self):
        for kind in ("contradiction", "structural_resemblance", "shared_terminology",
                     "philosophical_compatibility", "speculative_association"):
            with self.subTest(kind=kind):
                edge = dict(self.edge, kind=kind, lane="speculation" if kind == "speculative_association" else "interpretation")
                reverse = dict(edge, a=edge["b"], b=edge["a"])
                self.assertIn("duplicate typed edge", validate(self.records, self.sources, [edge, reverse]))

    def test_directed_influence_not_collapsed(self):
        edge = dict(self.edge, kind="documented_influence")
        reverse = dict(edge, a=edge["b"], b=edge["a"])
        self.assertEqual(validate(self.records, self.sources, [edge, reverse]), [])

    def test_duplicate_source_identifiers(self):
        self.assertIn("duplicate source identifier", validate(self.records, sorted(self.sources) * 2, [self.edge]))

    def test_duplicate_record_citation(self):
        self.records[0]["sources"] *= 2
        self.assertIn("duplicate record source: " + self.records[0]["id"], self.check())

    def test_duplicate_edge_citation(self):
        self.edge["sources"] *= 2
        self.assertIn("duplicate edge source", self.check())

    def test_evidence_edge_without_source(self):
        self.edge.update(lane="evidence", sources=[])
        self.assertIn("evidence edge requires source", self.check())

    def test_invalid_namespace(self):
        for key in ("x:y:z", " x:y", "x: y", "x:", "x"):
            with self.subTest(key=key):
                self.assertTrue(validate([dict(id=key, lane="tradition", canonical=False)], {}, []))
                self.assertIn("invalid namespaced source identifier", validate([], [key], []))

if __name__ == "__main__":
    unittest.main()
