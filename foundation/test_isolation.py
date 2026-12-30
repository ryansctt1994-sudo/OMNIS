"""WEAVER 004B acceptance tests: optional bubblewrap isolation that fails closed."""
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import runtime
from receipts import digest, verify
from runtime import Host, Limits, Sandbox, processes_with, reconcile, verify_log
from test_runtime import FAST, POSIX, WORKERS, fixture


def worker_dirs():
    return {n for n in os.listdir(tempfile.gettempdir()) if n.startswith('omnis-worker-')}


def bubblewrap_refusal():
    """None if the bubblewrap backend starts here, else why the runtime refuses it."""
    try:
        Sandbox('bubblewrap', Limits())
        return None
    except (RuntimeError, OSError) as exc:
        return str(exc)


SKIP = bubblewrap_refusal() if POSIX else 'POSIX required'
BWRAP = SKIP is None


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

    def test_preflight_record_must_be_exact_and_complete(self):
        good = {'read_host_file': False, 'read_host_system_file': False, 'reach_host_network': False,
                'see_host_processes': False, 'write_system_files': False, 'host_environment': [], 'complete': True}
        def run(stdout, code=0):
            return subprocess.CompletedProcess([], code, stdout.encode())
        self.assertEqual(Sandbox._check_preflight(run(json.dumps(good))), good)
        broken = {
            'empty object': '{}',
            'missing field': json.dumps({k: v for k, v in good.items() if k != 'see_host_processes'}),
            'not complete': json.dumps(dict(good, complete=False)),
            'missing completion': json.dumps({k: v for k, v in good.items() if k != 'complete'}),
            'extra field': json.dumps(dict(good, extra=False)),
            'string boolean': json.dumps(dict(good, read_host_file='false')),
            'null value': json.dumps(dict(good, reach_host_network=None)),
            'zero for false': json.dumps(dict(good, write_system_files=0)),
            'environment not list': json.dumps(dict(good, host_environment='')),
            'duplicate key': json.dumps(good)[:-1] + ', "read_host_file": false}',
            'not an object': json.dumps([good]),
            'two records': json.dumps(good) + '\n' + json.dumps(good),
            'no output': '',
            'garbage': 'ok',
        }
        for name, stdout in broken.items():
            with self.subTest(name):
                with self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                    Sandbox._check_preflight(run(stdout))
        with self.assertRaisesRegex(RuntimeError, 'did not complete'):
            Sandbox._check_preflight(run(json.dumps(good), code=1))

    def test_isolation_is_bound_to_the_seal(self):
        host = Host(*fixture(), self.log, total_budget=8, limits=FAST)
        try:
            host.run('a', [WORKERS, 'cooperative'])
            host.run('b', [WORKERS, 'cooperative'])
            receipt, head = host.seal()
        finally:
            host.close()
        events = verify_log(self.log, head)
        self.assertEqual(events[-1]['isolation_sha256'], digest({'mode': 'process'}))
        self.assertEqual(reconcile(events, receipt), {'mode': 'process'})
        spawn = next(i for i, e in enumerate(events) if e['kind'] == 'spawn')
        claimed = [dict(e) for e in events]
        claimed[spawn]['isolation'] = {'mode': 'required'}  # one spawn claims more than was sealed
        with self.assertRaisesRegex(ValueError, 'differs from sealed'):
            reconcile(claimed, receipt)
        unsealed = events[:-1] + [{'kind': 'sealed', 'receipt_sha256': digest(receipt)}]
        with self.assertRaisesRegex(ValueError, 'not sealed'):
            reconcile(unsealed, receipt)
        extra = events[:-1] + [dict(events[-1], note='x')]
        with self.assertRaisesRegex(ValueError, 'invalid sealed event'):
            reconcile(extra, receipt)
        legacy = [{k: v for k, v in e.items() if k != 'isolation'} for e in unsealed]
        self.assertIsNone(reconcile(legacy, receipt))  # WEAVER 004 logs still reconcile, claiming nothing

    @unittest.skipUnless(BWRAP, SKIP)
    def test_broken_bubblewrap_refuses(self):
        before = worker_dirs()
        with patch('runtime.BWRAP_BASE', runtime.BWRAP_BASE + ('--no-such-option',)):
            with self.assertRaisesRegex(RuntimeError, 'failed to start'):
                Host(*fixture(), self.log, isolation='bubblewrap')
        self.assertFalse(self.log.exists())
        self.assertEqual(worker_dirs(), before)

    @unittest.skipUnless(BWRAP, SKIP)
    def test_failed_preflight_refuses(self):
        # Expose host paths inside the sandbox: each must be detected and refuse 'required'.
        exposures = {'read_host_file': ('--bind', tempfile.gettempdir(), tempfile.gettempdir()),
                     'read_host_system_file': ('--ro-bind', '/etc', '/etc'),
                     'reach_host_network': ('--share-net',)}
        for field, extra in exposures.items():
            with self.subTest(field), patch('runtime.BWRAP_BASE', runtime.BWRAP_BASE + extra):
                with self.assertRaisesRegex(RuntimeError, f'preflight failed: .*{field}'):
                    Host(*fixture(), self.log, isolation='required')
                self.assertFalse(self.log.exists())

    @unittest.skipUnless(BWRAP, SKIP)
    def test_incomplete_or_hung_preflight_refuses_and_leaves_nothing(self):
        token = 'omnis-test-' + os.urandom(6).hex()
        hung = ('import subprocess, sys, time\n'
                'subprocess.Popen([sys.executable, "-I", "-S", "-c", "import time; time.sleep(60)  # " + sys.argv[4]],'
                ' start_new_session=True)\n'
                'time.sleep(60)\n')
        probes = {'empty record': ('print("{}")', 'malformed or incomplete'),
                  'crashes after a clean record': ('import json, sys\n'
                                                   'print(json.dumps({"read_host_file": False}))\nsys.exit(3)',
                                                   'did not complete'),
                  'hangs': (hung, 'did not complete')}
        before = worker_dirs()
        for name, (code, message) in probes.items():
            with self.subTest(name), patch('runtime.PREFLIGHT', code), patch.object(Sandbox, 'PREFLIGHT_SECONDS', 1):
                with self.assertRaisesRegex(RuntimeError, message):
                    Host(*fixture(), self.log, isolation='required')
                self.assertFalse(self.log.exists())
        survivors = processes_with(token) + processes_with('omnis-preflight-')
        for pid in survivors:
            os.kill(pid, 9)
        self.assertEqual(survivors, [])
        self.assertEqual(worker_dirs(), before)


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
        self.assertEqual(isolation['preflight'], {'read_host_file': False, 'read_host_system_file': False,
                                                  'reach_host_network': False,
                                                  'see_host_processes': False, 'write_system_files': False,
                                                  'host_environment': [], 'escaped_after_cleanup': False})

    def test_only_the_interpreter_and_worker_are_visible(self):
        code = ('import json, os, sys\n'
                'def visible(p): return os.path.exists(p)\n'
                'packages = [d for d in sys.path if d.endswith(("site-packages", "dist-packages"))]\n'
                'print(json.dumps({"root": sorted(os.listdir("/")), "etc": visible("/etc/passwd"),'
                ' "home": visible("/home"), "share": visible("/usr/share"), "bin_sh": visible("/bin/sh"),'
                ' "repository": visible(sys.argv[1]),'
                ' "packages": {p: os.listdir(p) for p in packages if os.path.isdir(p)}}))')
        sandbox = Sandbox('bubblewrap', FAST)
        run = sandbox._spawn_checked(['-c', code, str(Path(__file__).resolve().parent)])
        seen = json.loads(run.stdout)
        self.assertFalse(seen['etc'] or seen['home'] or seen['share'] or seen['bin_sh'] or seen['repository'])
        self.assertTrue(set(seen['root']) <= {'usr', 'lib', 'lib64', 'opt', 'tmp', 'proc', 'dev', 'work'}, seen['root'])
        self.assertTrue(all(entries == [] for entries in seen['packages'].values()), seen['packages'])
        self.assertNotIn('/usr', [sandbox.provenance['arguments'][i + 1] for i, a in
                                  enumerate(sandbox.provenance['arguments']) if a == '--ro-bind'])

    def test_governance_and_receipts_unchanged_under_isolation(self):
        self.assertEqual(self.host.run('a', [WORKERS, 'injection']), 'finished')
        self.assertEqual(self.host.run('b', [WORKERS, 'cooperative']), 'finished')
        receipt, head = self.host.seal()
        events = verify_log(self.log, head)
        self.assertEqual(reconcile(events, receipt), self.host.isolation())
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
