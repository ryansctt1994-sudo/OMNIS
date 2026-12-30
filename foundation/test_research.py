import unittest
from research import Lead, Session, Track


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.a = Track('a', 'First question', 'Primary literature', 2)
        self.b = Track('b', 'Second question', 'Counterexamples', 3)
        self.lead = Lead('Synthetic claim', 'https://example.org/paper', 'section 1', 'reported_inspected', 'Synthetic excerpt')

    def test_track_and_global_budgets(self):
        s = Session([self.a, self.b], 3)
        s.charge('a'); s.charge('a')
        with self.assertRaises(ValueError): s.charge('a')
        s.charge('b')
        with self.assertRaises(ValueError): s.charge('b')
        self.assertEqual(s.report()['operations'], 3)

    def test_duplicate_and_invalid_plans(self):
        for tracks in ([], [self.a, self.a], [self.a, Track('c', self.a.question, 'other')], [self.a]*6):
            with self.assertRaises(ValueError): Session(tracks)
        with self.assertRaises(ValueError): Track('x', 'q', 's', True)
        with self.assertRaises(ValueError): Session([self.a], 61)

    def test_partial_and_open_tracks_visible(self):
        s = Session([self.a, self.b]); s.charge('a')
        s.close('a', 'partial', [self.lead], ['Not independently verified'])
        r = s.report()
        self.assertEqual([t['status'] for t in r['tracks']], ['partial', 'open'])
        self.assertEqual(r['tracks'][0]['leads'][0]['standing'], 'unverified_lead')
        s.close('b', 'cancelled', gaps=['Budget deadline'])
        with self.assertRaises(ValueError): s.charge('b')
        with self.assertRaises(ValueError): s.close('a', 'complete', [self.lead])

    def test_handoff_requires_scope_and_accounting(self):
        s = Session([self.a])
        with self.assertRaises(ValueError): s.close('a', 'complete', [self.lead])
        with self.assertRaises(ValueError): s.close('a', 'partial')
        with self.assertRaises(ValueError): s.close('a', 'complete')
        s.charge('a'); s.close('a', 'complete', [self.lead])
        r = s.report(); r['tracks'][0]['leads'][0]['standing'] = 'verified'
        self.assertEqual(s.report()['tracks'][0]['leads'][0]['standing'], 'unverified_lead')

    def test_source_metadata_validation(self):
        for source in ('file:///tmp/a', 'https://user:pass@example.org', 'not a URL'):
            with self.assertRaises(ValueError): Lead('claim', source, 'p1', 'located')
        with self.assertRaises(ValueError): Lead('claim', 'https://example.org', 'p1', 'reported_inspected')
        with self.assertRaises(ValueError): Lead('claim', 'https://example.org', 'p1', 'located', 'text')

    def test_unknown_track_and_result_limits(self):
        s = Session([self.a]); s.charge('a')
        with self.assertRaises(ValueError): s.charge('missing')
        with self.assertRaises(ValueError): s.close('a', 'complete', [self.lead]*21)
        with self.assertRaises(ValueError): s.close('a', 'invented', [self.lead])
        self.assertEqual(s.report()['tracks'][0]['status'], 'open')


if __name__ == '__main__': unittest.main()
