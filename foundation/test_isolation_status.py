"""B18: direct tests of the acceptance report's per-group arithmetic and exit status."""
import unittest

from isolation_status import exit_status, tally


class Case:
    def __init__(self, name):
        self._id = 'mod.Class.' + name

    def id(self):
        return self._id


class Sub:
    """A subtest observation: unittest reports it against its parent case."""
    def __init__(self, case):
        self.test_case = case

    def id(self):
        return self.test_case.id() + ' (sub)'


class Result:
    def __init__(self, run, failures=(), errors=(), skipped=(), inconclusive=(), expected=(), unexpected=()):
        self.testsRun = run
        self.failures, self.errors = list(failures), list(errors)
        self.skipped, self.inconclusive = list(skipped), list(inconclusive)
        self.expectedFailures, self.unexpectedSuccesses = list(expected), list(unexpected)


A, B, C, D = (Case(n) for n in 'abcd')
TRACE = 'Traceback\ncontainment_oracle.Inconclusive: stimulus: reporter did not finish'


class TallyTests(unittest.TestCase):
    def counts(self, result):
        g = tally(result)
        return g['tests'], g['executed'], g['passed'], g['failed'], g['inconclusive'], g['skipped'], g['gate']

    def test_all_pass(self):
        self.assertEqual(self.counts(Result(3)), (3, 3, 3, 0, 0, 0, 'PASS'))

    def test_skips_are_not_passes_or_executions(self):
        self.assertEqual(self.counts(Result(3, skipped=[(A, 'r'), (B, 'r')])), (3, 1, 1, 0, 0, 2, 'INCONCLUSIVE'))

    def test_all_skipped_is_inconclusive_not_pass(self):
        self.assertEqual(self.counts(Result(2, skipped=[(A, 'r'), (B, 'r')]))[-1], 'INCONCLUSIVE')

    def test_inconclusive_executed_case(self):
        # The 4eab47f shape: 63 run, one stimulus inconclusive.
        g = tally(Result(63, inconclusive=[(A, TRACE)]))
        self.assertEqual((g['executed'], g['passed'], g['inconclusive'], g['gate']), (63, 62, 1, 'INCONCLUSIVE'))
        self.assertEqual(g['inconclusive_cases'], [('Class.a', 'containment_oracle.Inconclusive: stimulus: reporter did not finish')])

    def test_subtest_observations_count_once_per_case(self):
        g = tally(Result(2, failures=[(Sub(A), 'x'), (Sub(A), 'y')], inconclusive=[(Sub(B), TRACE), (Sub(B), TRACE)]))
        self.assertEqual((g['passed'], g['failed'], g['inconclusive']), (0, 1, 1))

    def test_failure_dominates_inconclusive_in_the_same_case(self):
        g = tally(Result(1, failures=[(Sub(A), 'x')], inconclusive=[(Sub(A), TRACE)]))
        self.assertEqual((g['failed'], g['inconclusive'], g['gate'], g['inconclusive_cases']), (1, 0, 'FAIL', []))

    def test_errors_unexpected_successes_and_expected_failures(self):
        self.assertEqual(self.counts(Result(3, errors=[(A, 'e')], unexpected=[B])), (3, 3, 1, 2, 0, 0, 'FAIL'))
        self.assertEqual(self.counts(Result(2, expected=[(A, 'x')]))[-1], 'INCONCLUSIVE')

    def test_class_level_error_counts_as_failed_without_negative_passes(self):
        holder = Case('setUpClass')   # unittest records these under an id that is not a counted test
        g = tally(Result(0, errors=[(holder, 'e')]))
        self.assertEqual((g['passed'], g['failed'], g['gate']), (0, 1, 'FAIL'))

    def test_no_tests_is_inconclusive(self):
        self.assertEqual(self.counts(Result(0))[-1], 'INCONCLUSIVE')

    def test_skip_reasons_grouped(self):
        g = tally(Result(3, skipped=[(A, 'no bwrap'), (B, 'no bwrap'), (C, 'no cgroup')]))
        self.assertEqual(g['skip_reasons'], [('no bwrap', 2), ('no cgroup', 1)])


class ExitStatusTests(unittest.TestCase):
    def group(self, **counts):
        base = {'failed': 0, 'inconclusive': 0, 'gate': 'PASS'}
        return {**base, **counts}

    def test_clean(self):
        self.assertEqual(exit_status([self.group()], require=False), 0)
        self.assertEqual(exit_status([self.group()], require=True), 0)

    def test_failure_always_fails(self):
        self.assertEqual(exit_status([self.group(failed=1, gate='FAIL')], require=False), 1)

    def test_executed_inconclusive_fails_even_without_require(self):
        # CX-REPORT-GREEN-INCONCLUSIVE: at 4eab47f this case exited 0 and the job was green.
        self.assertEqual(exit_status([self.group(inconclusive=1, gate='INCONCLUSIVE')], require=False), 1)

    def test_skip_only_inconclusive_fails_only_with_require(self):
        g = self.group(gate='INCONCLUSIVE')
        self.assertEqual((exit_status([g], require=False), exit_status([g], require=True)), (0, 1))


if __name__ == '__main__':
    unittest.main()
