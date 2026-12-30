import unittest
from evidence import Stage, Assessment


def sample(**changes):
    return dict(dict(id='audit-1', namespace='demo', subject='X1', snapshot='S1', revision=None, auditor='reported reviewer', report='synthetic report', rubric='demo-v1', reported_grade='V5', claim_scope=None, locators=None, limitations='incomplete', evidence=None), **changes)


class Tests(unittest.TestCase):
    def setUp(self): self.s = Stage(':memory:')
    def tearDown(self): self.s.close()
    def test_replay(self):
        self.assertEqual(self.s.ingest([sample()], []), 1)
        self.assertEqual(self.s.ingest([sample()], []), 0)
    def test_collision_rollback(self):
        self.s.ingest([sample()], [])
        with self.assertRaises(ValueError): self.s.ingest([sample(id='new'), sample(reported_grade='V2')], [])
        self.assertEqual(len(self.s.export()), 1)
    def test_duplicate_batch(self):
        with self.assertRaises(ValueError): self.s.ingest([sample(),sample()], [])
        self.assertEqual(self.s.export(), [])
    def test_snapshots(self):
        self.s.ingest([sample(),sample(id='audit-2',snapshot='S2',reported_grade='V3')], [])
        self.assertEqual(len(self.s.export()), 2)
    def test_unknown_and_null(self):
        with self.assertRaises(ValueError): Assessment.model_validate(sample(unknown=True))
        self.assertIsNone(Assessment.model_validate(sample()).revision)
    def test_reported_v5_not_accepted(self):
        self.assertIsNone(Assessment.model_validate(sample()).requested_grade)
        with self.assertRaises(ValueError): Assessment.model_validate(sample(requested_grade='V5'))
    def test_v5_roots(self):
        r=sample(requested_grade='V5',revision=1,claim_scope='claim',locators=['p1'],evidence=[{'reference':'A','roots':['root']},{'reference':'B','roots':['root']}])
        with self.assertRaises(ValueError): Assessment.model_validate(r)
        r['evidence'][1]['roots']=['other']
        self.assertEqual(Assessment.model_validate(r).requested_grade,'V5')
    def test_correction_and_roundtrip(self):
        c=dict(id='c1',namespace='demo',subject='X1',snapshot='S1',report='synthetic report',target_scope=None,rationale=None,proposed_change=None,assessment_id=None)
        self.s.ingest([sample()],[c]); rows=self.s.export()
        self.assertEqual(rows[1][1]['disposition'],'pending')
        self.assertEqual(self.s.ingest([rows[0][1]],[rows[1][1]]),0)
        with self.assertRaises(ValueError): self.s.ingest([],[dict(c,disposition='resolved')])

if __name__=='__main__': unittest.main()
