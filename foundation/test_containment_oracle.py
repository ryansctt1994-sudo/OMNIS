import unittest
from containment_oracle import assess, COUNTERS


class OracleTests(unittest.TestCase):
    def setUp(self):
        self.before = dict(zip(COUNTERS, (10, 0, 0, 0)))
        self.after = dict(zip(COUNTERS, (64, 2, 1, 1)))

    def run_case(self, before=None, after=None, outcome='finished', cleanup=None, over_limit=True):
        return assess(self.before if before is None else before,
                      self.after if after is None else after, 64, outcome,
                      {'unit_gone': True} if cleanup is None else cleanup,
                      over_limit=over_limit)

    def test_measured_over_limit(self):
        self.assertEqual(self.run_case()['acceptance'], 'passed')

    def test_missing_every_required_counter(self):
        for key in COUNTERS:
            for when in ('before', 'after'):
                sample = dict(getattr(self, when))
                del sample[key]
                with self.subTest(key=key, when=when):
                    self.assertEqual(self.run_case(**{when: sample})['acceptance'], 'inconclusive')

    def test_invalid_counter_values(self):
        for value in (True, -1, '1', None, 1.0):
            after = dict(self.after, **{'memory.events.oom_kill': value})
            self.assertEqual(self.run_case(after=after)['acceptance'], 'inconclusive')

    def test_timeout_retains_enforcement_not_pass(self):
        result = self.run_case(outcome='deadline_exceeded')
        self.assertEqual((result['enforcement'], result['liveness'], result['acceptance']),
                         ('observed', 'timeout', 'inconclusive'))

    def test_finished_without_oom_fails(self):
        after = dict(self.after, **{'memory.events.oom_kill': 0})
        self.assertEqual(self.run_case(after=after)['acceptance'], 'failed')

    def test_nonzero_baseline_and_regression_refused(self):
        for before in (dict(self.before, **{'memory.events.oom_kill': 1}),
                       dict(self.before, **{'memory.peak': 65})):
            self.assertEqual(self.run_case(before=before)['acceptance'], 'inconclusive')

    def test_cleanup_and_peak_required(self):
        self.assertEqual(self.run_case(cleanup={})['acceptance'], 'inconclusive')
        self.assertEqual(self.run_case(after=dict(self.after, **{'memory.peak': 65}))['acceptance'], 'inconclusive')

    def test_below_limit_control(self):
        after = dict(zip(COUNTERS, (32, 0, 0, 0)))
        self.assertEqual(self.run_case(after=after, over_limit=False)['acceptance'], 'passed')
        self.assertEqual(self.run_case(over_limit=False)['acceptance'], 'failed')

    def test_reporter_failure_never_passes(self):
        self.assertEqual(self.run_case(outcome='worker_exited')['acceptance'], 'inconclusive')


if __name__ == '__main__':
    unittest.main()
