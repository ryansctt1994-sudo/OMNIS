import os
import tempfile
import unittest
from unittest.mock import patch

import containment
from containment_oracle import COUNTERS, IDENTITY, assess, control_observed, qualify


class OracleTests(unittest.TestCase):
    def setUp(self):
        self.before = dict(zip(COUNTERS, (10, 0, 0, 0)), **{IDENTITY: 4242})
        self.after = dict(zip(COUNTERS, (64, 2, 1, 1)), **{IDENTITY: 4242})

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
        after = dict(zip(COUNTERS, (32, 0, 0, 0)), **{IDENTITY: 4242})
        self.assertEqual(self.run_case(after=after, over_limit=False)['acceptance'], 'passed')
        self.assertEqual(self.run_case(over_limit=False)['acceptance'], 'failed')

    def test_reporter_failure_never_passes(self):
        self.assertEqual(self.run_case(outcome='worker_exited')['acceptance'], 'inconclusive')

    def test_samples_must_be_bound_to_one_scope(self):
        for before, after in ((dict(self.before, **{IDENTITY: 1}), self.after),        # different scope
                              ({k: v for k, v in self.before.items() if k != IDENTITY}, self.after),  # missing
                              (self.before, {k: v for k, v in self.after.items() if k != IDENTITY}),
                              (dict(self.before, **{IDENTITY: '4242'}), dict(self.after, **{IDENTITY: '4242'}))):
            result = self.run_case(before=before, after=after)
            self.assertEqual(result['acceptance'], 'inconclusive')
            self.assertIn('bound to one scope', result['reason'])

    def test_diagnostics_are_reported_but_never_gate(self):
        before = dict(self.before, **{'memory.pressure.full_total_usec': 5, 'memory.stat.pgmajfault': 1})
        after = dict(self.after, **{'memory.pressure.full_total_usec': 9000005, 'memory.stat.pgmajfault': 4})
        result = self.run_case(before=before, after=after)
        self.assertEqual(result['acceptance'], 'passed')
        self.assertEqual(result['diagnostics'], {'memory.pressure.full_total_usec': 9000000, 'memory.stat.pgmajfault': 3})


class QualifyTests(unittest.TestCase):
    PASSED = {'acceptance': 'passed', 'enforcement': 'observed', 'reason': 'ok'}
    FAILED = {'acceptance': 'failed', 'enforcement': 'not_observed', 'reason': 'expected event pattern absent'}
    OPEN = {'acceptance': 'inconclusive', 'enforcement': 'observed', 'reason': 'reporter did not finish'}
    KILLED = {'child_exit': -9}

    def test_all_valid_passes(self):
        self.assertEqual(qualify(self.PASSED, self.PASSED, self.KILLED, self.PASSED)[0], 'PASS')

    def test_positive_control_must_be_seen_twice(self):
        # Counters without the worker's observation, or the reverse, invalidate the evidence.
        for positive, reported in ((self.PASSED, {'child_exit': 1}), (self.PASSED, {'child_exit': 'timeout'}),
                                   (self.PASSED, None), (self.FAILED, self.KILLED), (self.OPEN, self.KILLED)):
            verdict, reason = qualify(self.PASSED, positive, reported, self.PASSED)
            self.assertEqual(verdict, 'INCONCLUSIVE')
            self.assertIn('positive instrumentation control', reason)

    def test_invalid_control_outranks_a_failed_stimulus(self):
        # Without a working collector a "failure" is not a valid measurement either.
        self.assertEqual(qualify(self.PASSED, self.FAILED, self.KILLED, self.FAILED)[0], 'INCONCLUSIVE')

    def test_failure_and_inconclusive_are_distinct(self):
        self.assertEqual(qualify(self.FAILED, self.PASSED, self.KILLED, self.PASSED)[0], 'FAIL')
        self.assertEqual(qualify(self.PASSED, self.PASSED, self.KILLED, self.FAILED)[0], 'FAIL')
        self.assertEqual(qualify(self.PASSED, self.PASSED, self.KILLED, self.OPEN), ('INCONCLUSIVE', 'stimulus: reporter did not finish'))
        self.assertEqual(qualify(self.FAILED, self.PASSED, self.KILLED, self.OPEN)[0], 'FAIL')

    def test_malformed_assessments_are_inconclusive(self):
        for bad in (None, {}, {'acceptance': 'passed!'}, 'passed'):
            self.assertEqual(qualify(bad, self.PASSED, self.KILLED, self.PASSED)[0], 'INCONCLUSIVE')
            self.assertEqual(qualify(self.PASSED, self.PASSED, self.KILLED, bad)[0], 'INCONCLUSIVE')

    def test_control_observed_requires_sigkill(self):
        self.assertTrue(control_observed(self.PASSED, self.KILLED))
        self.assertFalse(control_observed(self.PASSED, {'child_exit': -15}))
        self.assertFalse(control_observed(self.PASSED, {'child_exit': True}))


class CollectorTests(unittest.TestCase):
    """read_usage against a synthetic cgroup directory: exact parsing, identity, nothing invented."""

    def write(self, root, files):
        scope = os.path.join(root, 'user.slice', 'omnis-test.scope')
        os.makedirs(scope)
        for name, text in files.items():
            with open(os.path.join(scope, name), 'w') as f:
                f.write(text)
        return '/user.slice/omnis-test.scope', scope

    def test_reads_counters_identity_and_diagnostics(self):
        with tempfile.TemporaryDirectory() as root, patch.object(containment, 'CGROUP_ROOT', root):
            cgroup, scope = self.write(root, {
                'memory.peak': '67108864\n', 'memory.events': 'low 0\nhigh 0\nmax 251\noom 10\noom_kill 4\noom_group_kill 0\n',
                'memory.stat': 'anon 1\nworkingset_refault_file 77\npgmajfault 12\npgscan 900\npgsteal 800\n',
                'memory.pressure': 'some avg10=1.00 avg60=0.10 avg300=0.00 total=123456\nfull avg10=0.50 avg60=0.05 avg300=0.00 total=6543\n',
                'cpu.stat': 'usage_usec 10\nuser_usec 5\n'})
            usage = containment.read_usage(cgroup)
            inode = os.stat(scope).st_ino
        self.assertEqual(usage[IDENTITY], inode)
        self.assertEqual((usage['memory.peak'], usage['memory.events.max'], usage['memory.events.oom'],
                          usage['memory.events.oom_kill']), (67108864, 251, 10, 4))
        self.assertEqual((usage['memory.stat.workingset_refault_file'], usage['memory.stat.pgmajfault'],
                          usage['memory.pressure.some_total_usec'], usage['memory.pressure.full_total_usec']),
                         (77, 12, 123456, 6543))
        self.assertNotIn('memory.stat.anon', usage)

    def test_missing_files_are_omitted_not_defaulted(self):
        with tempfile.TemporaryDirectory() as root, patch.object(containment, 'CGROUP_ROOT', root):
            cgroup, _ = self.write(root, {'memory.events': 'max x\noom -1\n', 'memory.pressure': 'some total=abc\n'})
            usage = containment.read_usage(cgroup)
        for key in COUNTERS:
            self.assertNotIn(key, usage)
        self.assertNotIn('memory.pressure.some_total_usec', usage)
        self.assertIn(IDENTITY, usage)  # the directory exists

    def test_vanished_scope_has_no_identity(self):
        with tempfile.TemporaryDirectory() as root, patch.object(containment, 'CGROUP_ROOT', root):
            self.assertEqual(containment.read_usage('/gone.scope'), {})

    def test_recreated_scope_gets_a_new_identity(self):
        with tempfile.TemporaryDirectory() as root, patch.object(containment, 'CGROUP_ROOT', root):
            cgroup, scope = self.write(root, {})
            keep = os.path.join(root, 'keep')  # hold the old inode so it cannot be reused at once
            os.rename(scope, keep)
            os.makedirs(scope)
            second = containment.read_usage(cgroup)[IDENTITY]
            self.assertNotEqual(os.stat(keep).st_ino, second)


if __name__ == '__main__':
    unittest.main()
