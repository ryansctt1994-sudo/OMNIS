import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from acceptance_gate import scope_availability, verdict


class AcceptanceGateTests(unittest.TestCase):
    def test_verdicts(self):
        for counts, expected in (((1, 0, 0), 'PASS'), ((1, 0, 1), 'INCONCLUSIVE'),
                                 ((0, 0, 0), 'INCONCLUSIVE'), ((0, 0, 2), 'INCONCLUSIVE'),
                                 ((1, 1, 1), 'FAIL'), ((0, 1, 0), 'FAIL')):
            with self.subTest(counts=counts):
                self.assertEqual(verdict(*counts), expected)

    def test_invalid_counts(self):
        for counts in ((True, 0, 0), (1, -1, 0), (1, 0, 0.0)):
            with self.assertRaises(ValueError):
                verdict(*counts)

    def test_non_linux(self):
        with patch('acceptance_gate.sys.platform', 'win32'):
            self.assertEqual(scope_availability()['state'], 'absent')

    def test_missing_tools(self):
        with patch('acceptance_gate.sys.platform', 'linux'), patch('acceptance_gate.shutil.which', return_value=None):
            self.assertEqual(scope_availability()['reason'], 'systemd_tools_missing')

    def test_missing_cgroup(self):
        with tempfile.TemporaryDirectory() as root, patch('acceptance_gate.sys.platform', 'linux'), \
                patch('acceptance_gate.shutil.which', return_value='/fake/tool'):
            self.assertEqual(scope_availability(root)['reason'], 'cgroup_v2_unavailable')

    def test_manager_states(self):
        with tempfile.TemporaryDirectory() as root, patch('acceptance_gate.sys.platform', 'linux'), \
                patch('acceptance_gate.shutil.which', return_value='/fake/tool'), \
                patch('acceptance_gate.os.getuid', return_value=1000, create=True), \
                patch('acceptance_gate.subprocess.run') as run:
            Path(root, 'cgroup.controllers').touch()
            for code, state in ((0, 'present'), (1, 'bus_unreachable')):
                run.return_value = subprocess.CompletedProcess([], code)
                self.assertEqual(scope_availability(root)['state'], state)
            self.assertEqual(run.call_args.args[0], ['systemctl', '--user', 'show-environment'])
            self.assertEqual(run.call_args.kwargs['stdout'], subprocess.DEVNULL)
            for exc in (OSError('unavailable'), subprocess.TimeoutExpired('systemctl', 5)):
                run.side_effect = exc
                self.assertEqual(scope_availability(root)['state'], 'unknown')



class AcceptanceResultTests(unittest.TestCase):
    """INCONCLUSIVE is decided by exception type, never by message text."""

    def outcome(self, body):
        import io
        from acceptance_gate import AcceptanceResult

        class Case(unittest.TestCase):
            def test(self):
                body(self)
        runner = unittest.TextTestRunner(stream=io.StringIO(), resultclass=AcceptanceResult)
        result = runner.run(unittest.defaultTestLoader.loadTestsFromTestCase(Case))
        return len(result.failures), len(result.inconclusive), result.wasSuccessful()

    def test_inconclusive_is_neither_failure_nor_pass(self):
        from containment_oracle import Inconclusive

        def body(case):
            raise Inconclusive('reporter did not finish')
        self.assertEqual(self.outcome(body), (0, 1, False))

    def test_inconclusive_inside_a_subtest(self):
        from containment_oracle import Inconclusive

        def body(case):
            with case.subTest(track='b'):
                raise Inconclusive('x')
        self.assertEqual(self.outcome(body), (0, 1, False))

    def test_spoofed_message_is_a_failure(self):
        def body(case):
            case.fail('looks fine\ncontainment_oracle.Inconclusive: not really')
        self.assertEqual(self.outcome(body), (1, 0, False))

    def test_ordinary_failure_and_pass(self):
        self.assertEqual(self.outcome(lambda case: case.assertEqual(1, 2)), (1, 0, False))
        self.assertEqual(self.outcome(lambda case: None), (0, 0, True))

if __name__ == '__main__':
    unittest.main()
