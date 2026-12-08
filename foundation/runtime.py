"""WEAVER 004: host-run worker processes over a bounded frame protocol (POSIX only).

One OS process per track. The host owns the GUARDIAN bridge (RecordedExecution),
binds track identity at spawn, bounds every frame, enforces wall-clock deadlines,
kills the worker's process group, and appends each journal entry to a durable
hash-chained log before answering. A process boundary with resource limits is
NOT a sandbox: workers can read files and open sockets. See WEAVER_004.md.
"""
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import selectors
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time

from execution import canonical
from receipts import RecordedExecution, digest
from research import Lead
from strict_json import load_exact

HEADER = struct.Struct('>I')
MAX_INBOUND = 16384          # bytes in one worker frame; requests are <= 4096 characters
MAX_LOG_BYTES = 16 * 1024 * 1024
OUTCOMES = ('finished', 'deadline_exceeded', 'protocol_violation', 'worker_exited', 'budget_exhausted')
LEAD_FIELDS = {'claim', 'source', 'locator', 'access', 'excerpt'}

# Trusted launcher: lowers soft and hard limits, then replaces itself with the worker.
LAUNCHER = '''
import os, resource, sys
limits = zip(("RLIMIT_CPU", "RLIMIT_AS", "RLIMIT_NOFILE", "RLIMIT_FSIZE", "RLIMIT_CORE"), map(int, sys.argv[1:6]))
for name, value in limits:
    kind = getattr(resource, name)
    hard = resource.getrlimit(kind)[1]
    value = value if hard == resource.RLIM_INFINITY else min(value, hard)
    resource.setrlimit(kind, (value, value))
os.execv(sys.executable, [sys.executable, "-I", "-S", *sys.argv[6:]])
'''


def worker_text(value):
    """The one accepted worker encoding: compact, sorted, finite, no duplicate keys."""
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


@dataclass(frozen=True)
class Limits:
    operation_seconds: float = 2.0    # wall clock for each exchange with the worker
    track_seconds: float = 10.0       # wall clock for a whole track
    cpu_seconds: int = 5
    memory_bytes: int = 512 * 1024 ** 2
    open_files: int = 32
    file_bytes: int = 0

    def __post_init__(self):
        for value in (self.operation_seconds, self.track_seconds):
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 < value <= 3600:
                raise ValueError('invalid deadline')
        for value, low in ((self.cpu_seconds, 1), (self.memory_bytes, 64 * 1024 ** 2),
                           (self.open_files, 8), (self.file_bytes, 0)):
            if type(value) is not int or not low <= value <= 2 ** 40:
                raise ValueError('invalid resource limit')


class Failure(Exception):
    def __init__(self, outcome, detail):
        super().__init__(outcome, detail)
        self.outcome, self.detail = outcome, detail


class Channel:
    """Length-prefixed frames over the worker's pipes; nothing is read past one frame."""

    def __init__(self, process):
        self._in, self._out = process.stdin.fileno(), process.stdout.fileno()
        os.set_blocking(self._in, False)
        os.set_blocking(self._out, False)
        self._buffer = bytearray()

    @staticmethod
    def _wait(fd, event, deadline, what):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise Failure('deadline_exceeded', what)
        with selectors.DefaultSelector() as selector:
            selector.register(fd, event)
            selector.select(remaining)

    def send(self, message, deadline):
        data = worker_text(message).encode()
        view = memoryview(HEADER.pack(len(data)) + data)
        while view:
            self._wait(self._in, selectors.EVENT_WRITE, deadline, 'worker not reading')
            try:
                view = view[os.write(self._in, view):]
            except BlockingIOError:
                continue
            except (BrokenPipeError, ConnectionResetError):
                raise Failure('worker_exited', 'input closed') from None

    def receive(self, deadline):
        while True:
            need = 4 if len(self._buffer) < 4 else 4 + HEADER.unpack_from(self._buffer)[0]
            if need > 4 + MAX_INBOUND:
                raise Failure('protocol_violation', 'frame too large')
            if len(self._buffer) == need and need > 4:
                body = bytes(self._buffer[4:])
                self._buffer.clear()
                try:
                    return load_exact(body.decode('utf-8'), worker_text, 'invalid frame')
                except (UnicodeDecodeError, ValueError):
                    raise Failure('protocol_violation', 'invalid frame') from None
            if need == 4 and len(self._buffer) == 4:  # zero-length frame
                raise Failure('protocol_violation', 'invalid frame')
            self._wait(self._out, selectors.EVENT_READ, deadline, 'no complete frame')
            try:
                chunk = os.read(self._out, need - len(self._buffer))
            except BlockingIOError:
                continue
            if not chunk:
                raise Failure('worker_exited', 'output closed')
            self._buffer += chunk


class OperationLog:
    """Append-only, fsynced, hash-chained JSON lines; every line is exact canonical text."""

    def __init__(self, path):
        path = Path(path)
        self._fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND | os.O_CLOEXEC, 0o600)
        self._seq, self._head, self._size = 0, '0' * 64, 0
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    @property
    def head(self):
        return self._head

    def append(self, event):
        self._seq += 1
        entry = {'seq': self._seq, 'previous': self._head, 'event': event}
        entry['hash'] = digest(entry)
        line = (canonical(entry) + '\n').encode('ascii')
        if self._size + len(line) > MAX_LOG_BYTES:
            raise ValueError('operation log size limit')
        os.write(self._fd, line)
        os.fsync(self._fd)
        self._size += len(line)
        self._head = entry['hash']
        return self._head

    def close(self):
        os.close(self._fd)


def verify_log(path, expected_head=None):
    """Return the events of an intact log; truncation is detectable only with a trusted head."""
    with open(path, 'rb') as stream:
        data = stream.read(MAX_LOG_BYTES + 1)
    if len(data) > MAX_LOG_BYTES or (data and not data.endswith(b'\n')):
        raise ValueError('operation log integrity failure')
    previous, events = '0' * 64, []
    for seq, raw in enumerate(data.splitlines(), 1):
        try:
            entry = load_exact(raw.decode('ascii'), canonical, 'operation log integrity failure')
        except UnicodeDecodeError:
            raise ValueError('operation log integrity failure') from None
        if set(entry) != {'seq', 'previous', 'event', 'hash'} or entry['seq'] != seq or entry['previous'] != previous:
            raise ValueError('operation log integrity failure')
        body = {k: entry[k] for k in ('seq', 'previous', 'event')}
        if digest(body) != entry['hash']:
            raise ValueError('operation log integrity failure')
        previous = entry['hash']
        events.append(entry['event'])
    if expected_head is not None and previous != expected_head:
        raise ValueError('operation log head mismatch')
    return events


def reconcile(events, receipt):
    """The durable log and the sealed receipt must record the same journal and digest."""
    entries = [e['entry'] for e in events if e.get('kind') == 'journal']
    sealed = [e for e in events if e.get('kind') == 'sealed']
    if canonical(entries) != canonical(receipt['report']['journal']):
        raise ValueError('log and receipt journals differ')
    if len(sealed) != 1 or sealed[0]['receipt_sha256'] != digest(receipt) or events[-1] is not sealed[0]:
        raise ValueError('log does not end with this receipt')


def _leads(values):
    if type(values) is not list or len(values) > 20:
        raise ValueError('invalid leads')
    leads = []
    for value in values:
        if type(value) is not dict or set(value) != LEAD_FIELDS:
            raise ValueError('invalid lead fields')
        leads.append(Lead(**value))
    return leads


class Host:
    """Trusted host: one worker process per track, run sequentially."""

    def __init__(self, records, tracks, grants, log_path, total_budget=40, limits=Limits()):
        if os.name != 'posix' or not hasattr(os, 'killpg'):
            raise RuntimeError('WEAVER 004 runtime requires POSIX process groups')
        if type(limits) is not Limits:
            raise TypeError('trusted Limits required')
        tracks = tuple(tracks)
        self._run = RecordedExecution(records, tracks, grants, total_budget)
        self._tracks = {t.id: t for t in tracks}
        self._limits = limits
        self._outcomes = {}
        self._logged = 0
        self._log = OperationLog(log_path)

    def _sync(self):
        """Durably log every new journal entry; called before any reply to a worker."""
        journal = self._run._runner.report()['journal']
        for entry in journal[self._logged:]:
            self._log.append({'kind': 'journal', 'entry': entry})
        self._logged = len(journal)

    def run(self, track_id, worker):
        if track_id not in self._tracks or track_id in self._outcomes:
            raise ValueError('unknown or already run track')
        if type(worker) not in (list, tuple) or not worker or any(type(a) is not str for a in worker):
            raise ValueError('worker command must be a list of strings')
        track, limits = self._tracks[track_id], self._limits
        track_deadline = time.monotonic() + limits.track_seconds
        def deadline():
            return min(time.monotonic() + limits.operation_seconds, track_deadline)
        self._log.append({'kind': 'spawn', 'track': track_id, 'limits': asdict(limits),
                          'worker': [Path(worker[0]).name, *worker[1:]]})
        workdir = tempfile.mkdtemp(prefix='omnis-worker-')
        rlimits = [limits.cpu_seconds, limits.memory_bytes, limits.open_files, limits.file_bytes, 0]
        process = subprocess.Popen(
            [sys.executable, '-I', '-S', '-c', LAUNCHER, *map(str, rlimits), *worker],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            cwd=workdir, env={}, close_fds=True, start_new_session=True)
        outcome, detail = 'finished', ''
        try:
            channel = Channel(process)
            channel.send({'type': 'start', 'track': asdict(track)}, deadline())
            while True:
                message = channel.receive(deadline())
                kind = message.get('type')
                if kind == 'request' and set(message) == {'type', 'request'}:
                    try:
                        response = self._run.execute(track_id, message['request'])
                    except ValueError:
                        raise Failure('budget_exhausted', 'operation refused') from None
                    self._sync()
                    channel.send({'type': 'response', 'response': response}, deadline())
                elif kind == 'finish' and set(message) == {'type', 'status', 'leads', 'gaps'}:
                    try:
                        gaps = message['gaps']
                        if type(gaps) is not list:
                            raise ValueError('invalid gaps')
                        self._run.finish(track_id, message['status'], _leads(message['leads']), gaps)
                    except (TypeError, ValueError):
                        raise Failure('protocol_violation', 'invalid finish') from None
                    self._sync()
                    break
                else:
                    raise Failure('protocol_violation', 'unexpected message')
        except Failure as failure:
            outcome, detail = failure.outcome, failure.detail
        finally:
            self._stop(process)
            shutil.rmtree(workdir, ignore_errors=True)
        if outcome != 'finished':
            self._run.finish(track_id, 'cancelled', gaps=['worker outcome: ' + outcome])
            self._sync()
        self._log.append({'kind': 'outcome', 'track': track_id, 'outcome': outcome, 'detail': detail,
                          'exit_status': process.returncode})
        self._outcomes[track_id] = outcome
        return outcome

    @staticmethod
    def _stop(process):
        # The unreaped leader keeps the group id valid, so kill the group before waiting.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        process.stdin.close()
        process.stdout.close()

    def outcomes(self):
        return dict(self._outcomes)

    def report(self):
        return self._run._runner.report()

    def seal(self):
        """Seal once every track has run; the log ends with the receipt digest."""
        if set(self._outcomes) != set(self._tracks):
            raise ValueError('every track must run before sealing')
        receipt = self._run.seal()
        self._log.append({'kind': 'sealed', 'receipt_sha256': digest(receipt)})
        return receipt, self._log.head

    def close(self):
        self._log.close()
