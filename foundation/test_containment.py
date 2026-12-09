"""WEAVER 004C acceptance tests: aggregate resource containment that fails closed.

Three groups:
- PortableTests run everywhere. They cover validation, refusal when capabilities are
  missing, the trusted gate against a synthetic cgroup tree, report checks and
  log/seal binding.
- ScopeTests need a working systemd user scope with delegated cgroup v2 controllers.
- CombinedTests need that AND bubblewrap on the same host.

A skipped test is not a verified property; isolation_status.py reports skips.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import containment
from containment_oracle import Inconclusive, assess, diagnostic_control, positive_report, qualify, worker_reports
from containment import GATE, Resources, ScopeBackend, check_report
from receipts import digest, verify
from runtime import Host, Limits, boundary, processes_with, reconcile, verify_log
from test_runtime import FAST, POSIX, WORKERS, fixture

SMALL = Resources(tasks=8, memory_bytes=64 * 1024 ** 2, cpu_percent=20)
# Wider deadlines: scope creation and the enforcement probes take longer than a bare spawn.
SLOW = Limits(operation_seconds=4.0, track_seconds=8.0)


def refusal(**kwargs):
    """None if construction succeeds here, else why it is refused."""
    try:
        with tempfile.TemporaryDirectory() as d:
            Host(*fixture(), Path(d) / 'log', limits=SLOW, **kwargs).close()
        return None
    except (RuntimeError, OSError) as exc:
        return str(exc)


SCOPE_SKIP = refusal(containment='required', resources=SMALL) if POSIX else 'POSIX required'
SCOPES = SCOPE_SKIP is None
COMBINED_SKIP = (refusal(isolation='required', containment='required', resources=SMALL)
                 if POSIX else 'POSIX required')
COMBINED = COMBINED_SKIP is None


def fake_cgroup(root, path='/user.slice/omnis-test.scope', **files):
    """A synthetic cgroup v2 directory with the given control files."""
    directory = Path(root, path.lstrip('/'))
    directory.mkdir(parents=True)
    defaults = {'pids.max': '8', 'memory.max': str(64 * 1024 ** 2), 'memory.swap.max': '0',
                'cpu.max': '20000 100000'}
    defaults.update(files)
    for name, value in defaults.items():
        if value is not None:
            (directory / name).write_text(value + '\n')
    proc = Path(root, 'proc-self-cgroup')
    proc.write_text(f'0::{path}\n')
    return str(proc)


def run_gate(root, proc, resources, command):
    read, write = os.pipe()
    try:
        run = subprocess.run([sys.executable, '-I', '-S', '-c', GATE, str(write),
                              *containment.gate_arguments(resources, hold=0), root, proc, '--', *command],
                             pass_fds=(write,), capture_output=True, timeout=30, env={})
    finally:
        os.close(write)
    with os.fdopen(read, 'rb') as stream:
        report = stream.read()
    return run, report


@unittest.skipUnless(POSIX, 'POSIX process groups required')
class PortableTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / 'log'

    def tearDown(self):
        self.tmp.cleanup()

    def test_resources_are_validated(self):
        for bad in (dict(tasks=1), dict(tasks=True), dict(memory_bytes=1024), dict(cpu_percent=0),
                    dict(cpu_percent=1000), dict(memory_bytes=2.5)):
            with self.subTest(bad), self.assertRaises(ValueError):
                Resources(**bad)
        with self.assertRaises(TypeError):
            Host(*fixture(), self.log, containment='required', resources={'tasks': 8})
        self.assertFalse(self.log.exists())

    def test_unknown_containment_mode_rejected(self):
        with self.assertRaises(ValueError):
            Host(*fixture(), self.log, containment='best-effort')
        self.assertFalse(self.log.exists())

    def test_default_records_no_containment_and_keeps_004b_seal(self):
        host = Host(*fixture(), self.log, total_budget=8, limits=FAST)
        try:
            self.assertEqual(host.containment(), {'mode': 'none'})
            host.run('a', [WORKERS, 'cooperative'])
            host.run('b', [WORKERS, 'cooperative'])
            receipt, head = host.seal()
        finally:
            host.close()
        events = verify_log(self.log, head)
        self.assertEqual(set(events[-1]), {'kind', 'receipt_sha256', 'isolation_sha256'})
        self.assertNotIn('containment', events[0])
        self.assertEqual(boundary(events, receipt), {'isolation': {'mode': 'process'}, 'containment': None})

    def test_missing_systemd_refuses_without_fallback(self):
        with patch('containment.shutil.which', return_value=None):
            with self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                Host(*fixture(), self.log, containment='required', resources=SMALL)
        self.assertFalse(self.log.exists())

    def test_failed_scope_creation_refuses(self):
        # A host that looks capable (tools present, cgroup v2 mounted) but whose scope cannot start.
        Path(self.tmp.name, 'cgroup.controllers').write_text('pids memory cpu\n')
        with patch('containment.CGROUP_ROOT', self.tmp.name), patch('containment.SYSTEMD_RUN', ['false']), \
                patch('containment.shutil.which', return_value='/bin/true'):
            with self.assertRaisesRegex(RuntimeError, 'systemd-run failed; refusing to run'):
                ScopeBackend(SMALL)
            with self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                Host(*fixture(), self.log, containment='required', resources=SMALL)
        # systemd-run answers --version but the scope itself never reports: the preflight refuses.
        fake = Path(self.tmp.name, 'fake-systemd-run')
        fake.write_text('#!/bin/sh\n[ "$1" = --version ] && echo "systemd 255 (fake)" && exit 0\nexit 1\n')
        fake.chmod(0o700)
        with patch('containment.CGROUP_ROOT', self.tmp.name), patch('containment.SYSTEMD_RUN', [str(fake)]), \
                patch('containment.shutil.which', return_value='/bin/true'):
            with self.assertRaisesRegex(RuntimeError, 'containment (gate report|limits).*refusing to run'):
                ScopeBackend(SMALL)
        self.assertFalse(self.log.exists())

    def test_no_cgroup_v2_refuses(self):
        with patch('containment.CGROUP_ROOT', self.tmp.name), \
                patch('containment.shutil.which', return_value='/bin/true'):
            with self.assertRaisesRegex(RuntimeError, 'cgroup v2 .*refusing to run'):
                ScopeBackend(SMALL)

    def test_combined_requires_both(self):
        with patch('containment.shutil.which', return_value=None):
            with self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                Host(*fixture(), self.log, isolation='required', containment='required', resources=SMALL)
        with patch('runtime.shutil.which', return_value=None):
            with self.assertRaisesRegex(RuntimeError, 'bwrap not found; refusing to run'):
                Host(*fixture(), self.log, isolation='required', containment='required', resources=SMALL)
        self.assertFalse(self.log.exists())

    def test_gate_executes_only_after_verifying_effective_limits(self):
        proc = fake_cgroup(self.tmp.name)
        marker = Path(self.tmp.name, 'ran')
        command = [sys.executable, '-I', '-S', '-c', f'open({str(marker)!r}, "w").close()']
        run, report = run_gate(self.tmp.name, proc, SMALL, command)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(marker.exists())
        line, exit_line = report.split(b'\n')[:2]
        record = check_report(line, SMALL)
        self.assertEqual(json.loads(exit_line), {'exit': 0})
        self.assertEqual(record['cgroup'], '/user.slice/omnis-test.scope')
        self.assertEqual(record['effective'], {'pids.max': 8, 'memory.max': 64 * 1024 ** 2,
                                               'memory.swap.max': 0, 'cpu.max': [20000, 100000]})

    def test_gate_refuses_incorrect_or_missing_limits(self):
        cases = {
            'wrong pids.max': dict(**{'pids.max': '9'}),
            'unlimited pids': dict(**{'pids.max': 'max'}),
            'wrong memory.max': dict(**{'memory.max': 'max'}),
            'swap allowed': dict(**{'memory.swap.max': 'max'}),
            'wrong cpu quota': dict(**{'cpu.max': '40000 100000'}),
            'no cpu limit': dict(**{'cpu.max': 'max 100000'}),
            'pids controller unavailable': dict(**{'pids.max': None}),
            'memory controller unavailable': dict(**{'memory.max': None}),
            'swap accounting unavailable': dict(**{'memory.swap.max': None}),
            'cpu controller unavailable': dict(**{'cpu.max': None}),
        }
        for name, files in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as root:
                proc = fake_cgroup(root, **files)
                marker = Path(root, 'ran')
                run, report = run_gate(root, proc, SMALL, [sys.executable, '-I', '-S', '-c',
                                                           f'open({str(marker)!r}, "w").close()'])
                self.assertEqual(run.returncode, containment.GATE_REFUSED)
                self.assertFalse(marker.exists(), 'worker ran before limits were verified')
                with self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                    check_report(report.rstrip(b'\n'), SMALL)

    def test_gate_refuses_cgroup_v1_membership(self):
        proc = Path(self.tmp.name, 'proc-self-cgroup')
        proc.write_text('4:pids:/user.slice\n1:name=systemd:/user.slice\n')
        marker = Path(self.tmp.name, 'ran')
        run, report = run_gate(self.tmp.name, str(proc), SMALL,
                               [sys.executable, '-I', '-S', '-c', f'open({str(marker)!r}, "w").close()'])
        self.assertEqual(run.returncode, containment.GATE_REFUSED)
        self.assertFalse(marker.exists())

    def test_report_must_be_exact(self):
        good = {'ok': True, 'cgroup': '/a.scope', 'effective': {'pids.max': 8, 'memory.max': 64 * 1024 ** 2,
                                                                'memory.swap.max': 0, 'cpu.max': [20000, 100000]}}
        self.assertEqual(check_report(json.dumps(good).encode(), SMALL), good)
        broken = {'empty': b'', 'garbage': b'ok', 'not ok': json.dumps(dict(good, ok=False)).encode(),
                  'extra': json.dumps(dict(good, x=1)).encode(),
                  'mismatch': json.dumps(dict(good, effective=dict(good['effective'], **{'pids.max': 9}))).encode(),
                  'relative cgroup': json.dumps(dict(good, cgroup='a.scope')).encode(),
                  'traversal': json.dumps(dict(good, cgroup='/a/../../etc')).encode(),
                  'duplicate': json.dumps(good)[:-1].encode() + b', "ok": true}'}
        for name, data in broken.items():
            with self.subTest(name), self.assertRaisesRegex(RuntimeError, 'refusing to run'):
                check_report(data, SMALL)

    def test_containment_is_bound_to_the_seal(self):
        events, receipt = synthetic_contained_log()
        self.assertEqual(boundary(events, receipt)['containment'], CONTAINMENT)
        tampered = [dict(e) for e in events]
        tampered[0]['containment'] = dict(CONTAINMENT, requested={'tasks': 4096})
        with self.assertRaisesRegex(ValueError, 'containment differs from sealed'):
            reconcile(tampered, receipt)
        missing = [e for e in events if e['kind'] != 'contained']
        with self.assertRaisesRegex(ValueError, 'before containment was verified'):
            reconcile(missing, receipt)
        unsealed = events[:-1] + [{k: v for k, v in events[-1].items() if k != 'containment_sha256'}]
        with self.assertRaisesRegex(ValueError, 'containment recorded but not sealed'):
            reconcile(unsealed, receipt)


CONTAINMENT = {'mode': 'required', 'backend': 'systemd-user-scope', 'requested': {'tasks': 8}}


def synthetic_contained_log():
    """A real process-mode session whose log is rewritten into the 004C shape, for reconcile tests."""
    with tempfile.TemporaryDirectory() as d:
        host = Host(*fixture(), Path(d) / 'log', total_budget=8, limits=FAST)
        try:
            host.run('a', [WORKERS, 'cooperative'])
            host.run('b', [WORKERS, 'cooperative'])
            receipt, head = host.seal()
        finally:
            host.close()
        events = verify_log(Path(d) / 'log', head)
    shaped = []
    for event in events:
        if event['kind'] == 'spawn':
            shaped.append(dict(event, containment=CONTAINMENT))
            shaped.append({'kind': 'contained', 'track': event['track'], 'cgroup': '/x.scope', 'effective': {}})
        elif event['kind'] == 'sealed':
            shaped.append(dict(event, containment_sha256=digest(CONTAINMENT)))
        else:
            shaped.append(event)
    return shaped, receipt


def filesystem_of(path):
    """Filesystem type of the mount holding path, from /proc/self/mountinfo (diagnostic only)."""
    try:
        best, kind = '', None
        real = os.path.realpath(path)
        with open('/proc/self/mountinfo') as f:
            for line in f:
                fields = line.split()
                mount, fstype = fields[4], fields[fields.index('-') + 1]
                if (real == mount or real.startswith(mount.rstrip('/') + '/')) and len(mount) >= len(best):
                    best, kind = mount, fstype
        return kind
    except (OSError, ValueError, IndexError):
        return None


@unittest.skipUnless(SCOPES, SCOPE_SKIP or '')
class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / 'log'
        self.host = Host(*fixture(), self.log, total_budget=8, limits=SLOW, containment='required', resources=SMALL)

    def tearDown(self):
        self.host.close()
        self.tmp.cleanup()

    def request_of(self, track):
        return json.loads(next(e['request'] for e in self.host.report()['journal'] if e['track'] == track))

    def test_preflight_measured_enforcement_and_recorded_it(self):
        record = self.host.containment()
        self.assertEqual(record['mode'], 'required')
        self.assertEqual(record['backend'], 'systemd-user-scope')
        self.assertEqual(record['requested'], {'tasks': 8, 'memory_bytes': 64 * 1024 ** 2, 'cpu_percent': 20})
        probe = record['preflight']
        self.assertLessEqual(probe['tasks']['started'], 8)
        self.assertGreater(probe['tasks']['attempted'], 8)
        self.assertTrue(probe['memory']['killed'])
        self.assertLessEqual(probe['cpu']['share'], 0.2 * 1.5 + 0.05)
        self.assertTrue(probe['cleanup']['unit_gone'])

    def test_process_count_enforced_on_worker_tree(self):
        self.assertEqual(self.host.run('a', [WORKERS, 'spawn_many', '24']), 'finished')
        self.assertLessEqual(self.request_of('a')['started'], 8)

    def test_aggregate_memory_enforced_across_descendants(self):
        # Three cases, each in its own fresh scope, compared only within that scope (equal cgroup inode
        # in the baseline and final samples):
        #   negative control  - one 8 MiB child: no memory events expected;
        #   positive control  - one child asking for twice the limit: one OOM kill, seen both in the
        #                       counters and by the worker (child exit -9). If it is not seen, the
        #                       collector is not shown to work and the evidence is invalid;
        #   stimulus          - four 48 MiB children: each within its rlimit, together over the 64 MiB
        #                       aggregate, so the aggregate limit must act.
        # Missing, duplicated or malformed evidence and a reporter that does not finish are
        # INCONCLUSIVE (containment_oracle.Inconclusive), never PASS; a contradicted criterion is FAIL.
        # Reclaim/pressure deltas and wall time are recorded to diagnose stalls; they do not gate.
        limits = Limits(operation_seconds=20.0, track_seconds=30.0)
        cases = (('negative_control', 'a', ['aggregate_memory', '1', '8'], False),
                 ('positive_control', 'a', ['memory_hog', str(2 * SMALL.memory_bytes // 1024 ** 2)], True),
                 ('stimulus', 'b', ['aggregate_memory', '4', '48'], True))
        evidence = {}
        for name, track, argv, over_limit in cases:
            with tempfile.TemporaryDirectory() as d:
                log = Path(d) / 'log'
                host = Host(*fixture(), log, total_budget=8, containment='required', resources=SMALL, limits=limits)
                try:
                    started = time.monotonic()
                    status = host.run(track, [WORKERS, *argv])
                    seconds = round(time.monotonic() - started, 3)
                    journal = host.report()['journal']
                finally:
                    host.close()
                events = verify_log(log)
            starts = [e for e in events if e['kind'] == 'contained' and e['track'] == track]
            ends = [e for e in events if e['kind'] == 'outcome' and e['track'] == track]
            if len(starts) == 1 and len(ends) == 1:
                start, end = starts[0], ends[0]
                result = assess(start.get('baseline_usage'), end.get('usage'), SMALL.memory_bytes,
                                status, end.get('cleanup'), over_limit=over_limit)
            else:
                start, end = {}, {}
                result = {'acceptance': 'inconclusive', 'reason': 'evidence events missing or duplicated'}
            evidence[name] = dict(case=name, track=track, over_limit=over_limit, assessment=result,
                                  outcome=status, wall_seconds=seconds, reported=worker_reports(journal, track),
                                  baseline=start.get('baseline_usage'), final=end.get('usage'),
                                  cgroup=start.get('cgroup'), unit=start.get('unit'), cleanup=end.get('cleanup'))
            print('WEAVER_MEMORY_ACCEPTANCE ' + json.dumps(evidence[name], sort_keys=True), flush=True)
            if name == 'positive_control':
                control, problem = positive_report(journal, track)
        verdict, reason = qualify(evidence['negative_control']['assessment'], evidence['positive_control']['assessment'],
                                  control, evidence['stimulus']['assessment'])
        if problem:
            reason = f'{reason} ({problem})'
        print('WEAVER_MEMORY_VERDICT ' + json.dumps({'verdict': verdict, 'reason': reason}, sort_keys=True), flush=True)
        if verdict == 'INCONCLUSIVE':
            raise Inconclusive(reason)
        self.assertEqual(verdict, 'PASS', reason)

    def test_reclaim_diagnostics_positive_control(self):
        # The stall diagnostics (refaults, scans, major faults) read 0 in every run so far, the
        # stalled one included. This shows whether the collector can see reclaim at all: a worker
        # maps a file twice the scope's memory limit, so file pages must be scanned, stolen and
        # faulted back in. It gates only itself; the memory acceptance test does not depend on it.
        megabytes = 2 * SMALL.memory_bytes // 1024 ** 2
        limits = Limits(operation_seconds=20.0, track_seconds=30.0, file_bytes=megabytes * 1024 ** 2)
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / 'log'
            host = Host(*fixture(), log, total_budget=8, containment='required', resources=SMALL, limits=limits)
            try:
                status = host.run('a', [WORKERS, 'page_cache_churn', str(megabytes)])
                journal = host.report()['journal']
            finally:
                host.close()
            events = verify_log(log)
        starts = [e for e in events if e['kind'] == 'contained' and e['track'] == 'a']
        ends = [e for e in events if e['kind'] == 'outcome' and e['track'] == 'a']
        reported, problem = worker_reports(journal, 'a')
        if len(starts) != 1 or len(ends) != 1 or problem:
            verdict, reason, deltas = 'INCONCLUSIVE', problem or 'evidence events missing or duplicated', {}
        else:
            verdict, reason, deltas = diagnostic_control(starts[0].get('baseline_usage'), ends[0].get('usage'), status,
                                                         ends[0].get('cleanup'), reported, megabytes)
        print('WEAVER_DIAGNOSTIC_CONTROL ' + json.dumps({'verdict': verdict, 'reason': reason, 'outcome': status,
                                                          'deltas': deltas, 'reported': reported,
                                                          'workdir_filesystem': filesystem_of(tempfile.gettempdir())},
                                                         sort_keys=True), flush=True)
        if verdict == 'INCONCLUSIVE':
            raise Inconclusive(reason)
        self.assertEqual(verdict, 'PASS', reason)

    def test_cpu_quota_enforced(self):
        self.assertEqual(self.host.run('a', [WORKERS, 'spin', '1.0']), 'finished')
        self.assertLessEqual(self.request_of('a')['share'], 0.2 * 1.5 + 0.05)

    def test_descendants_including_setsid_are_removed_with_the_scope(self):
        token = 'omnis-test-' + os.urandom(6).hex()
        self.assertEqual(self.host.run('a', [WORKERS, 'forker_escape', token]), 'deadline_exceeded')
        survivors = processes_with(token)
        for pid in survivors:
            os.kill(pid, 9)
        self.assertEqual(survivors, [])
        outcome = next(e for e in verify_log(self.log) if e['kind'] == 'outcome')
        self.assertTrue(outcome['cleanup']['unit_gone'])

    def test_incorrect_effective_limits_refuse_the_worker(self):
        # The gate is told to expect a different limit than the scope sets: the worker must never start.
        wrong = containment.gate_arguments(Resources(tasks=9, memory_bytes=SMALL.memory_bytes,
                                                     cpu_percent=SMALL.cpu_percent))
        with patch('containment.gate_arguments', return_value=wrong):
            self.assertEqual(self.host.run('a', [WORKERS, 'cooperative']), 'worker_exited')
        self.assertEqual([e for e in self.host.report()['journal'] if e['track'] == 'a'][-1]['kind'], 'close')
        events = verify_log(self.log)
        self.assertNotIn('contained', [e['kind'] for e in events])

    def test_governance_receipts_and_provenance_preserved(self):
        self.assertEqual(self.host.run('a', [WORKERS, 'injection']), 'finished')
        self.assertEqual(self.host.run('b', [WORKERS, 'cooperative']), 'finished')
        receipt, head = self.host.seal()
        events = verify_log(self.log, head)
        found = boundary(events, receipt)
        self.assertEqual(found['containment'], self.host.containment())
        self.assertEqual(verify(receipt, digest(receipt), *fixture(), 8), receipt['report'])
        ops = [e['response']['status'] for e in receipt['report']['journal'] if e['kind'] == 'operation' and e['track'] == 'a']
        self.assertEqual(ops, ['allowed', 'denied', 'denied'])
        contained = [e for e in events if e['kind'] == 'contained']
        self.assertEqual(len(contained), 2)
        for event in contained:
            self.assertEqual(event['effective']['pids.max'], 8)
        for event in (e for e in events if e['kind'] == 'outcome'):
            # Workers here exit on their own; the gate's anchor keeps the scope until usage is read.
            self.assertTrue(event['cleanup']['unit_gone'])
            self.assertGreater(event['usage']['usage_usec'], 0)
            self.assertIn(event['usage']['worker_exit'], (0, None))  # None: still exiting when stopped


@unittest.skipUnless(COMBINED, COMBINED_SKIP or '')
class CombinedTests(unittest.TestCase):
    def test_combined_containment_on_one_host(self):
        with tempfile.TemporaryDirectory() as d:
            host = Host(*fixture(), Path(d) / 'log', total_budget=8, limits=SLOW,
                        isolation='required', containment='required', resources=SMALL)
            try:
                self.assertEqual(host.isolation()['mode'], 'required')
                self.assertEqual(host.containment()['mode'], 'required')
                self.assertEqual(host.run('a', [WORKERS, 'spawn_many', '24']), 'finished')
                self.assertEqual(host.run('b', [WORKERS, 'cooperative']), 'finished')
                started = json.loads(next(e['request'] for e in host.report()['journal'] if e['track'] == 'a'))['started']
                self.assertLessEqual(started, 8)
                receipt, head = host.seal()
                found = boundary(verify_log(Path(d) / 'log', head), receipt)
                self.assertEqual(found['isolation'], host.isolation())
                self.assertEqual(found['containment'], host.containment())
            finally:
                host.close()


if __name__ == '__main__': unittest.main()
