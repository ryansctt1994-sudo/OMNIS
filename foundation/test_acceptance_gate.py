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


if __name__ == '__main__':
    unittest.main()
