import os
import tempfile
import unittest
from unittest.mock import patch

import containment
from containment_oracle import (COUNTERS, DIAGNOSTICS, IDENTITY, RECLAIM_CONTROL, assess, control_observed,
                                diagnostic_control, positive_report, qualify, worker_reports)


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

    def test_identity_must_be_a_plain_integer(self):
        for value in (True, 4242.0, '4242', None):
            before, after = dict(self.before, **{IDENTITY: value}), dict(self.after, **{IDENTITY: value})
            self.assertEqual(self.run_case(before=before, after=after)['acceptance'], 'inconclusive')

    def test_enforcement_liveness_and_cleanup_are_reported_separately(self):
        result = self.run_case(cleanup={'unit_gone': False}, outcome='deadline_exceeded')
        self.assertEqual((result['enforcement'], result['liveness'], result['cleanup'], result['acceptance']),
                         ('observed', 'timeout', 'not_confirmed', 'inconclusive'))
        result = self.run_case()
        self.assertEqual((result['enforcement'], result['liveness'], result['cleanup'], result['acceptance']),
                         ('observed', 'finished', 'confirmed', 'passed'))
        # Unconfirmed cleanup is never a pass, even with enforcement observed and a finished reporter.
        self.assertEqual(self.run_case(cleanup={'unit_gone': 1})['acceptance'], 'inconclusive')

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

    def test_control_observed_requires_exact_integer_sigkill(self):
        self.assertTrue(control_observed(self.PASSED, self.KILLED))
        for reported in ({'child_exit': -15}, {'child_exit': True}, {'child_exit': -9.0}, {'child_exit': '-9'},
                         {'child_exit': -9, 'extra': 1}, {}, None, [-9]):
            with self.subTest(reported=reported):
                self.assertFalse(control_observed(self.PASSED, reported))


class JournalTests(unittest.TestCase):
    """Worker-report extraction over mixed journal entry kinds (the CI KeyError of dce37ab)."""

    def op(self, track, request):
        return {'kind': 'operation', 'track': track, 'request': request, 'response': {'status': 'denied'}}

    def close(self, track):
        return {'kind': 'close', 'track': track, 'status': 'partial'}

    def test_only_operation_entries_of_the_track(self):
        journal = [self.op('a', '{"child_exit": -9}'), self.close('a'), self.op('b', '{"alive": 1}'), self.close('b')]
        self.assertEqual(worker_reports(journal, 'a'), ([{'child_exit': -9}], None))
        self.assertEqual(positive_report(journal, 'a'), ({'child_exit': -9}, None))
        self.assertEqual(worker_reports([self.close('a')], 'a'), ([], None))

    def test_missing_duplicate_and_malformed_reports_are_unusable(self):
        cases = {
            'none': [self.close('a')],
            'duplicate': [self.op('a', '{"child_exit": -9}'), self.op('a', '{"child_exit": -9}')],
            'no request': [{'kind': 'operation', 'track': 'a'}],
            'request not a string': [self.op('a', {'child_exit': -9})],
            'not json': [self.op('a', 'child_exit=-9')],
            'duplicate key': [self.op('a', '{"child_exit": 1, "child_exit": -9}')],
            'extra field': [self.op('a', '{"child_exit": -9, "note": "x"}')],
            'float exit': [self.op('a', '{"child_exit": -9.0}')],
            'bool exit': [self.op('a', '{"child_exit": true}')],
            'list': [self.op('a', '[-9]')],
        }
        for name, journal in cases.items():
            with self.subTest(name):
                report, problem = positive_report(journal, 'a')
                self.assertIsNone(report)
                self.assertTrue(problem)
        self.assertEqual(worker_reports(None, 'a'), (None, 'journal missing or malformed'))

    def test_timeout_report_is_well_formed_but_not_observed(self):
        report, problem = positive_report([self.op('a', '{"child_exit": "timeout"}')], 'a')
        self.assertEqual((report, problem), ({'child_exit': 'timeout'}, None))
        self.assertFalse(control_observed(QualifyTests.PASSED, report))

    def test_real_process_mode_journal(self):
        # The real journal schema from a host run (process mode; no cgroup needed). Without a cgroup
        # the 128 MiB child is not OOM-killed, so the control is well formed but NOT observed.
        import tempfile as tf
        from pathlib import Path
        from runtime import Host, Limits
        from test_runtime import WORKERS, fixture
        with tf.TemporaryDirectory() as d:
            host = Host(*fixture(), Path(d) / 'log', total_budget=8, limits=Limits(operation_seconds=20.0, track_seconds=30.0))
            try:
                self.assertEqual(host.run('a', [WORKERS, 'memory_hog', '128']), 'finished')
                journal = host.report()['journal']
            finally:
                host.close()
        self.assertEqual(sorted({e['kind'] for e in journal}), ['close', 'operation'])
        report, problem = positive_report(journal, 'a')
        self.assertIsNone(problem)
        self.assertEqual(report, {'child_exit': 0})
        self.assertFalse(control_observed(QualifyTests.PASSED, report))


class DiagnosticControlTests(unittest.TestCase):
    """The reclaim diagnostics get their own positive control (WEAVER_ORACLE_003 §6.2)."""

    KEYS = RECLAIM_CONTROL + ('memory.events.oom_kill',) + DIAGNOSTICS
    DONE = {'scope_killed': True, 'unit_gone': True}
    REPORT = [{'mapped_mib': 128}]

    def sample(self, value, **override):
        return {IDENTITY: 7, **{k: value for k in self.KEYS}, 'memory.events.oom_kill': 0, **override}

    def judge(self, before=None, after=None, outcome='finished', cleanup=DONE, reported=REPORT):
        before = self.sample(0) if before is None else before
        after = self.sample(5) if after is None else after
        return diagnostic_control(before, after, outcome, cleanup, reported, 128)

    def test_pass_needs_scan_steal_and_major_faults(self):
        verdict, reason, deltas = self.judge()
        self.assertEqual(verdict, 'PASS', reason)
        self.assertEqual(deltas['memory.stat.pgscan'], 5)

    def test_refaults_recorded_but_not_required(self):
        after = self.sample(5, **{'memory.stat.workingset_refault_file': 0, 'memory.stat.workingset_refault_anon': 0})
        self.assertEqual(self.judge(after=after)[0], 'PASS')

    def test_zero_reclaim_counter_is_fail(self):
        for key in RECLAIM_CONTROL:
            with self.subTest(key):
                verdict, reason, _ = self.judge(after=self.sample(5, **{key: 0}))
                self.assertEqual(verdict, 'FAIL')
                self.assertIn(key, reason)

    def test_missing_unbound_or_unfinished_is_inconclusive(self):
        missing = self.sample(5)
        del missing['memory.stat.pgmajfault']
        cases = {
            'missing counter': dict(after=missing),
            'bool counter': dict(after=self.sample(5, **{'memory.stat.pgscan': True})),
            'other scope': dict(after=self.sample(5, **{IDENTITY: 8})),
            'bool identity': dict(after=self.sample(5, **{IDENTITY: True})),
            'regression': dict(before=self.sample(9)),
            'no sample': dict(after=[]),
            'deadline': dict(outcome='deadline_exceeded'),
            'no report': dict(reported=[]),
            'wrong report': dict(reported=[{'mapped_mib': 64}]),
            'extra report field': dict(reported=[{'mapped_mib': 128, 'ok': True}]),
            'cleanup not confirmed': dict(cleanup={'scope_killed': True, 'unit_gone': False}),
            'oom kill': dict(after=self.sample(5, **{'memory.events.oom_kill': 1})),
        }
        for name, kwargs in cases.items():
            with self.subTest(name):
                self.assertEqual(self.judge(**kwargs)[0], 'INCONCLUSIVE')

    def test_worker_reports_exactly_in_process_mode(self):
        # Portable: the worker writes, maps and reports without a cgroup (no reclaim expected here).
        import tempfile as tf
        from pathlib import Path
        from runtime import Host, Limits
        from test_runtime import WORKERS, fixture
        with tf.TemporaryDirectory() as d:
            host = Host(*fixture(), Path(d) / 'log', total_budget=8,
                        limits=Limits(operation_seconds=20.0, track_seconds=30.0, file_bytes=8 * 1024 ** 2))
            try:
                self.assertEqual(host.run('a', [WORKERS, 'page_cache_churn', '4']), 'finished')
                journal = host.report()['journal']
            finally:
                host.close()
        self.assertEqual(worker_reports(journal, 'a'), ([{'mapped_mib': 4}], None))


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

    def test_reads_stay_bound_to_the_opened_scope_when_the_path_is_replaced(self):
        # Scope replacement control: after the directory is opened, the path is swapped for another
        # directory with different counters. Every value and the identity must come from the opened one.
        with tempfile.TemporaryDirectory() as root, patch.object(containment, 'CGROUP_ROOT', root):
            cgroup, scope = self.write(root, {'memory.peak': '100\n', 'memory.events': 'max 1\noom 1\noom_kill 1\n'})
            original = os.stat(scope).st_ino
            real, swapped = containment._read_text, []

            def swap_then_read(dfd, name):
                if not swapped:
                    os.rename(scope, os.path.join(root, 'old'))
                    os.makedirs(scope)
                    for n, text in (('memory.peak', '999\n'), ('memory.events', 'max 9\noom 9\noom_kill 9\n')):
                        with open(os.path.join(scope, n), 'w') as f:
                            f.write(text)
                    swapped.append(os.stat(scope).st_ino)
                return real(dfd, name)
            with patch.object(containment, '_read_text', swap_then_read):
                usage = containment.read_usage(cgroup)
            replacement = containment.read_usage(cgroup)
        self.assertEqual((usage['memory.peak'], usage['memory.events.oom_kill'], usage[IDENTITY]), (100, 1, original))
        self.assertEqual((replacement['memory.peak'], replacement[IDENTITY]), (999, swapped[0]))
        self.assertNotEqual(usage[IDENTITY], replacement[IDENTITY])  # assess would refuse to pair them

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
