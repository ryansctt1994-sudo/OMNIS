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

if __name__ == "__main__":
    unittest.main()
