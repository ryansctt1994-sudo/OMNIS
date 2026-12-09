"""suite_census must refuse every way a verbose log can claim more than was executed."""
from pathlib import Path
import tempfile
import unittest

from suite_census import census, defined_tests

SCOPE = "test_x (test_containment.ScopeTests.test_x) ... skipped 'containment unavailable: no cgroup; refusing to run'"
BWRAP = "test_y (test_isolation.BubblewrapTests.test_y) ... skipped 'isolation unavailable: bubblewrap failed to start; refusing to run'"


def log(*lines, ran=2, result='OK'):
    return '\n'.join(lines + ('-' * 70, f'Ran {ran} tests in 1.000s', '', result, ''))


class CensusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / 'test_a.py').write_text(
            'import unittest\nclass A(unittest.TestCase):\n    def test_1(self): pass\n    def test_2(self): pass\n')

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, text, no_skips=False):
        return census(text, no_skips, self.root)

    def test_clean_run_passes(self):
        verdict, findings, skips = self.check(log('test_1 (test_a.A.test_1) ... ok', 'test_2 (test_a.A.test_2) ... ok'))
        self.assertEqual((verdict, findings, skips), ('PASS', [], []))

    def test_policy_skips_are_reported_not_hidden(self):
        verdict, findings, skips = self.check(log(SCOPE, BWRAP, result='OK (skipped=2)'))
        self.assertEqual(verdict, 'PASS')
        self.assertEqual([t for t, _ in skips], ['test_containment.ScopeTests.test_x', 'test_isolation.BubblewrapTests.test_y'])

    def test_any_skip_refused_when_none_allowed(self):
        verdict, findings, _ = self.check(log(SCOPE, BWRAP, result='OK (skipped=2)'), no_skips=True)
        self.assertEqual(verdict, 'FAIL')
        self.assertEqual(len(findings), 2)

    def test_all_skipped_ok_is_refused(self):
        # unittest itself exits 0 here.
        skipped = "test_1 (test_a.A.test_1) ... skipped 'fixture'"
        verdict, findings, _ = self.check(log(skipped, skipped.replace('1', '2'), result='OK (skipped=2)'))
        self.assertEqual(verdict, 'FAIL')
        self.assertTrue(all('not allowed by policy' in f for f in findings))

    def test_skip_outside_acceptance_or_for_another_reason_is_refused(self):
        wrong_test = "t (test_chronicle.C.t) ... skipped 'containment unavailable: x; refusing to run'"
        wrong_reason = "t (test_containment.ScopeTests.t) ... skipped 'slow'"
        for line in (wrong_test, wrong_reason):
            with self.subTest(line):
                self.assertEqual(self.check(log(line, result='OK (skipped=1)'))[0], 'FAIL')

    def test_lost_or_extra_tests_are_refused(self):
        for ran in (1, 3, 0):
            with self.subTest(ran=ran):
                verdict, findings, _ = self.check(log(ran=ran))
                self.assertEqual(verdict, 'FAIL')
                self.assertIn('are defined in source', findings[-1])

    def test_shadowed_duplicate_is_refused(self):
        (self.root / 'test_b.py').write_text(
            'import unittest\nclass B(unittest.TestCase):\n    def test_1(self): pass\n    def test_1(self): pass\n')
        self.assertEqual(defined_tests(self.root), (3, ['test_b.B.test_1']))
        verdict, findings, _ = self.check(log(ran=3))
        self.assertEqual(verdict, 'FAIL')
        self.assertIn('shadows', findings[0])

    def test_failed_or_unexpected_success_is_refused(self):
        for result in ('FAILED (failures=1)', 'FAILED (errors=1)', 'OK (unexpected successes=1)',
                       'OK (expected failures=1)', 'NO TESTS RAN'):
            with self.subTest(result):
                self.assertEqual(self.check(log(result=result))[0], 'FAIL')

    def test_unreadable_logs_are_not_passes(self):
        cases = {'truncated': 'test_1 (test_a.A.test_1) ... ok\n',
                 'two runs': log() + log(),
                 'skip count mismatch': log(SCOPE, result='OK (skipped=2)'),
                 'unparsed skip': log("garbled ... skipped 'x'", result='OK (skipped=1)')}
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual(self.check(text)[0], 'UNREADABLE')


if __name__ == '__main__':
    unittest.main()
