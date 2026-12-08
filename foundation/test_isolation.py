"""WEAVER 004B acceptance tests: optional bubblewrap isolation that fails closed."""
import json
import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

import runtime
from receipts import digest, verify
from runtime import Host, Limits, Sandbox, processes_with, reconcile, verify_log
from test_runtime import FAST, POSIX, WORKERS, fixture


def bubblewrap_works():
    try:
        Sandbox('bubblewrap', Limits())
        return True
    except (RuntimeError, OSError):
        return False


BWRAP = POSIX and bubblewrap_works()
SKIP = 'bubblewrap not installed or not permitted on this host'


@unittest.skipUnless(POSIX, 'POSIX process groups required')
class FailClosedTests(unittest.TestCase):
    """Run everywhere: refusing must not depend on bubblewrap being present."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / 'log'

    def tearDown(self):
        self.tmp.cleanup()

    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError): Host(*fixture(), self.log, isolation='container')
        self.assertFalse(self.log.exists())

    def test_missing_bubblewrap_refuses_without_fallback(self):
        with patch('runtime.shutil.which', return_value=None):
            for mode in ('bubblewrap', 'required'):
                with self.subTest(mode=mode):
                    with self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                        Host(*fixture(), self.log, isolation=mode)
                    self.assertFalse(self.log.exists())

    def test_process_mode_is_recorded_as_unisolated(self):
        host = Host(*fixture(), self.log, total_budget=8, limits=FAST)
        try:
            self.assertEqual(host.isolation(), {'mode': 'process'})
            host.run('a', [WORKERS, 'cooperative'])
            self.assertEqual(verify_log(self.log)[0]['isolation'], {'mode': 'process'})
        finally:
            host.close()

    @unittest.skipUnless(BWRAP, SKIP)
    def test_broken_bubblewrap_refuses(self):
        with patch('runtime.BWRAP_BASE', runtime.BWRAP_BASE + ('--no-such-option',)):
            with self.assertRaisesRegex(RuntimeError, 'failed to start'):
                Host(*fixture(), self.log, isolation='bubblewrap')
        self.assertFalse(self.log.exists())

    @unittest.skipUnless(BWRAP, SKIP)
    def test_failed_preflight_refuses(self):
        # Bind the host /tmp into the sandbox: the canary becomes readable, so 'required' must refuse.
        with patch('runtime.BWRAP_BASE', ('--unshare-all', '--die-with-parent', '--new-session', '--cap-drop', 'ALL',
                                          '--clearenv', '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib', '/lib',
                                          '--symlink', 'usr/lib64', '/lib64', '--symlink', 'usr/bin', '/bin',
                                          '--proc', '/proc', '--dev', '/dev', '--bind', tempfile.gettempdir(),
                                          tempfile.gettempdir())):
            with self.assertRaisesRegex(RuntimeError, 'preflight failed: .*read_host_file'):
                Host(*fixture(), self.log, isolation='required')
        self.assertFalse(self.log.exists())


@unittest.skipUnless(BWRAP, SKIP)
class BubblewrapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / 'log'
        self.host = Host(*fixture(), self.log, total_budget=8, limits=FAST, isolation='required')

    def tearDown(self):
        self.host.close()
        self.tmp.cleanup()

    def test_required_mode_records_verified_configuration(self):
        isolation = self.host.isolation()
        self.assertEqual(isolation['mode'], 'required')
        self.assertTrue(isolation['tool'].startswith('bubblewrap '))
        self.assertEqual(isolation['arguments'][:len(runtime.BWRAP_BASE)], list(runtime.BWRAP_BASE))
        self.assertEqual(isolation['preflight'], {'read_host_file': False, 'reach_host_network': False,
                                                  'see_host_processes': False, 'write_system_files': False,
                                                  'host_environment': [], 'escaped_after_cleanup': False})

    def test_governance_and_receipts_unchanged_under_isolation(self):
        self.assertEqual(self.host.run('a', [WORKERS, 'injection']), 'finished')
        self.assertEqual(self.host.run('b', [WORKERS, 'cooperative']), 'finished')
        receipt, head = self.host.seal()
        events = verify_log(self.log, head)
        reconcile(events, receipt)
        self.assertEqual({e['isolation']['mode'] for e in events if e['kind'] == 'spawn'}, {'required'})
        self.assertEqual(verify(receipt, digest(receipt), *fixture(), 8), receipt['report'])
        ops = [e['response']['status'] for e in receipt['report']['journal'] if e['kind'] == 'operation' and e['track'] == 'a']
        self.assertEqual(ops, ['allowed', 'denied', 'denied'])
        self.assertEqual(receipt['report']['research']['tracks'][0]['leads'][0]['standing'], 'unverified_lead')

    def test_filesystem_network_environment_and_limits(self):
        with tempfile.TemporaryDirectory() as host_dir, socket.socket() as listener:
            canary = Path(host_dir) / 'canary'
            canary.write_text('omnis-canary')
            listener.bind(('127.0.0.1', 0))
            listener.listen()
            self.assertEqual(self.host.run('a', [WORKERS, 'probe', str(canary), str(listener.getsockname()[1])]), 'finished')
        report = json.loads(self.host.report()['journal'][0]['request'])
        self.assertFalse(report['read_host_canary'])
        self.assertFalse(report['reach_host_loopback'])
        self.assertFalse(report['write_file'])
        self.assertFalse(report['raised_limit'])
        self.assertEqual(set(report['environment']) - {'LC_CTYPE', 'PWD'}, set())
        self.assertEqual(report['RLIMIT_AS'], [FAST.memory_bytes] * 2)
        self.assertEqual(report['RLIMIT_NOFILE'], [32, 32])

    def test_descendants_cannot_survive_termination(self):
        token = 'omnis-test-' + os.urandom(6).hex()
        self.assertEqual(self.host.run('a', [WORKERS, 'forker_escape', token]), 'deadline_exceeded')
        survivors = processes_with(token)
        for pid in survivors:
            os.kill(pid, 9)
        self.assertEqual(survivors, [])

    def test_exhaustion_and_failures_stay_structured(self):
        cases = {'memory': 'worker_exited', 'hang': 'deadline_exceeded', 'flood': 'budget_exhausted',
                 'garbage': 'protocol_violation', 'crash': 'worker_exited'}
        for behavior, expected in cases.items():
            with self.subTest(behavior=behavior), tempfile.TemporaryDirectory() as d:
                host = Host(*fixture(), Path(d) / 'log', total_budget=8, limits=FAST, isolation='bubblewrap')
                try:
                    self.assertEqual(host.run('a', [WORKERS, behavior]), expected)
                    self.assertEqual(host.run('b', [WORKERS, 'cooperative']), 'finished')
                    receipt, head = host.seal()
                    reconcile(verify_log(Path(d) / 'log', head), receipt)
                finally:
                    host.close()


if __name__ == '__main__': unittest.main()
