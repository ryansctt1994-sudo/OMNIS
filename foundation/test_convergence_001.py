"""PRAXIS-CONVERGENCE-001: adapted Weaver OS false-green controls."""
from pathlib import Path
import tempfile
import unittest

from suite_census import census


class FalseGreenInheritanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'test_fixture.py').write_text(
            'class Fixture:\n    def test_one(self): pass\n')
        (self.root / 'test_isolation.py').write_text(
            'class BubblewrapTests:\n    def test_two(self): pass\n')

    def check(self, summary, skip=False):
        outcome = "skipped 'isolation unavailable: fixture; refusing to run'" if skip else 'ok'
        log = '\n'.join([
            'test_one (test_fixture.Fixture.test_one) ... ok',
            'test_two (test_isolation.BubblewrapTests.test_two) ... ' + outcome,
            '-' * 70, 'Ran 2 tests in 0.001s', '', summary, '',
        ])
        return census(log, root=self.root)

    def test_clean_positive_control(self):
        self.assertEqual(self.check('OK'), ('PASS', [], []))

    def test_permitted_skip_positive_control(self):
        verdict, findings, skips = self.check('OK (skipped=1)', skip=True)
        self.assertEqual((verdict, findings, len(skips)), ('PASS', [], 1))

    def test_honest_failed_summary(self):
        self.assertEqual(self.check('FAILED (failures=1)')[0], 'FAIL')

    def test_ok_cannot_report_failures(self):
        verdict, findings, _ = self.check('OK (failures=1)')
        self.assertEqual(verdict, 'FAIL')
        self.assertIn('failures: 1', findings)

    def test_ok_cannot_report_errors(self):
        verdict, findings, _ = self.check('OK (errors=1)')
        self.assertEqual(verdict, 'FAIL')
        self.assertIn('errors: 1', findings)

    def test_permitted_skip_does_not_hide_failure(self):
        verdict, findings, skips = self.check('OK (skipped=1, failures=1)', skip=True)
        self.assertEqual(verdict, 'FAIL')
        self.assertIn('failures: 1', findings)
        self.assertEqual(len(skips), 1)

    def test_numeric_type_substitutions_are_unreadable(self):
        for bad in ('False', 'True', '0.0', '"0"'):
            with self.subTest(bad=bad):
                self.assertEqual(self.check(f'OK (errors={bad})')[0], 'UNREADABLE')

    def test_duplicate_summary_field_is_unreadable(self):
        self.assertEqual(self.check('OK (errors=1, errors=0)')[0], 'UNREADABLE')


if __name__ == '__main__':
    unittest.main()
