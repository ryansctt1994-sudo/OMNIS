"""suite_census must refuse every way a verbose log can claim more than was executed."""
from pathlib import Path
import tempfile
import unittest

from suite_census import census, defined_tests

ISO = "isolation unavailable: bubblewrap failed to start; refusing to run"
CGR = "containment unavailable: no cgroup; refusing to run"
A1, A2 = 'test_a.A.test_1', 'test_a.A.test_2'
SX, BY = 'test_containment.ScopeTests.test_x', 'test_isolation.BubblewrapTests.test_y'


def line(tid, outcome='ok'):
    name = tid.rsplit('.', 1)[1]
    return f"{name} ({tid}) ... " + (outcome if outcome == 'ok' else f"skipped '{outcome}'")


def log(*lines, ran=None, result=None):
    ran = sum(1 for l in lines if ' (' in l and not l.startswith(' ')) if ran is None else ran
    skipped = sum("skipped '" in l for l in lines)
    result = result or ('OK' + (f' (skipped={skipped})' if skipped else ''))
    return '\n'.join(lines + ('-' * 70, f'Ran {ran} tests in 1.000s', '', result, ''))


class CensusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.write('test_a.py', 'A', 'test_1', 'test_2')
        self.write('test_containment.py', 'ScopeTests', 'test_x')
        self.write('test_isolation.py', 'BubblewrapTests', 'test_y')

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, cls, *methods):
        body = ''.join(f'    def {m}(self): pass\n' for m in methods) or '    pass\n'
        (self.root / name).write_text(f'import unittest\nclass {cls}(unittest.TestCase):\n{body}')

    def check(self, text, no_skips=False, allow=('isolation', 'containment')):
        return census(text, no_skips, self.root, allow)

    def clean(self, x=None, y=None):
        return [line(A1), line(A2), line(SX, x or 'ok'), line(BY, y or 'ok')]

    def test_clean_run_passes(self):
        self.assertEqual(self.check(log(*self.clean())), ('PASS', [], []))

    def test_policy_skips_are_reported_not_hidden(self):
        verdict, findings, skips = self.check(log(*self.clean(x=CGR, y=ISO)))
        self.assertEqual((verdict, findings), ('PASS', []))
        self.assertEqual([t for t, _ in skips], [SX, BY])

    def test_any_skip_refused_when_none_allowed(self):
        verdict, findings, _ = self.check(log(*self.clean(x=CGR, y=ISO)), no_skips=True)
        self.assertEqual((verdict, len(findings)), ('FAIL', 2))

    def test_category_not_allowed_on_this_runner(self):
        # The default runner has systemd scopes: a containment skip there loses coverage silently.
        verdict, findings, _ = self.check(log(*self.clean(x=CGR, y=ISO)), allow=('isolation',))
        self.assertEqual(verdict, 'FAIL')
        self.assertEqual(findings, [f'skip not allowed by policy: {SX}: {CGR}'])

    def test_all_skipped_with_only_permitted_categories(self):
        # Every acceptance test skipped for a permitted reason: the policy accepts each skip, so
        # the census passes. The coverage loss is visible (reported skips) and is caught by the
        # reference host's --no-skips and by --allow on runners that have the capability.
        self.write('test_a.py', 'A')   # only acceptance tests defined
        text = log(line(SX, CGR), line(BY, ISO))
        self.assertEqual(self.check(text)[0], 'PASS')
        self.assertEqual(self.check(text, allow=('isolation',))[0], 'FAIL')
        self.assertEqual(self.check(text, no_skips=True)[0], 'FAIL')

    def test_all_skipped_ok_is_refused(self):
        # unittest itself exits 0 here.
        verdict, findings, _ = self.check(log(line(A1, 'fixture'), line(A2, 'fixture'), line(SX), line(BY)))
        self.assertEqual(verdict, 'FAIL')
        self.assertTrue(all('not allowed by policy' in f for f in findings))

    def test_skip_outside_acceptance_or_for_another_reason_is_refused(self):
        for lines in ([line(A1, CGR), line(A2), line(SX), line(BY)],
                      [line(A1), line(A2), line(SX, 'slow'), line(BY)]):
            with self.subTest(lines[0][:20]):
                self.assertEqual(self.check(log(*lines))[0], 'FAIL')

    def test_missing_test_compensated_by_a_repeat_is_refused(self):
        # Count matches (4 run, 4 defined); identities do not.
        verdict, findings, _ = self.check(log(line(A1), line(A1), line(SX), line(BY)))
        self.assertEqual(verdict, 'FAIL')
        self.assertIn(f'executed more than once: {A1} (2 times)', findings)
        self.assertIn(f'defined but not executed: {A2}', findings)

    def test_missing_test_compensated_by_an_undefined_one_is_refused(self):
        verdict, findings, _ = self.check(log(line(A1), line('test_a.A.test_9'), line(SX), line(BY)))
        self.assertEqual(verdict, 'FAIL')
        self.assertEqual(sorted(findings), [f'defined but not executed: {A2}',
                                            'executed but not defined in source: test_a.A.test_9'])

    def test_lost_or_extra_tests_are_refused(self):
        for lines in ([line(A1), line(SX), line(BY)], self.clean() + [line('test_a.A.test_3')]):
            with self.subTest(n=len(lines)):
                verdict, findings, _ = self.check(log(*lines))
                self.assertEqual(verdict, 'FAIL')
                self.assertIn('are defined in source', findings[-1])

    def test_shadowed_duplicate_is_refused(self):
        self.write('test_b.py', 'B', 'test_1', 'test_1')
        self.assertEqual(defined_tests(self.root), (5, ['test_b.B.test_1']))
        verdict, findings, _ = self.check(log(*self.clean(), line('test_b.B.test_1')))
        self.assertEqual(verdict, 'FAIL')
        self.assertIn('shadows', findings[0])

    def test_failed_or_unexpected_success_is_refused(self):
        for result in ('FAILED (failures=1)', 'FAILED (errors=1)', 'OK (unexpected successes=1)',
                       'OK (expected failures=1)', 'NO TESTS RAN'):
            with self.subTest(result):
                self.assertEqual(self.check(log(*self.clean(), result=result))[0], 'FAIL')

    def test_subtest_lines_and_worker_output_do_not_count_as_tests(self):
        lines = self.clean()
        lines[0] = line(A1).replace(' ... ok', ' ... WEAVER_LINE (a.b) x\nok')
        lines.insert(1, '  test_1 (test_a.A.test_1) (i=1) ... ok')
        lines.insert(1, 'printed (by.a.worker) at line start')
        self.assertEqual(self.check(log(*lines, ran=4))[0], 'PASS')

    def test_unreadable_logs_are_not_passes(self):
        good = log(*self.clean())
        cases = {'truncated': line(A1) + '\n',
                 'two runs': good + good,
                 'skip count mismatch': log(*self.clean(x=CGR), result='OK (skipped=2)'),
                 'unparsed skip': log(*self.clean(), "garbled ... skipped 'x'", ran=4, result='OK (skipped=1)'),
                 'unknown summary field': log(*self.clean(), result='OK (skipped=0, verified=4)'),
                 'malformed summary': log(*self.clean(), result='OK (skipped=1 extra)'),
                 'progress lines fewer than ran': log(*self.clean(), ran=5),
                 'empty': ''}
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual(self.check(text)[0], 'UNREADABLE')


if __name__ == '__main__':
    unittest.main()
