"""WEAVER 004: host-run worker processes over a bounded frame protocol (POSIX only).

One OS process per track. The host owns the GUARDIAN bridge (RecordedExecution),
binds track identity at spawn, bounds every frame, enforces wall-clock deadlines,
kills the worker's process group, and appends each journal entry to a durable
hash-chained log before answering. In the default 'process' mode a process
boundary with resource limits is NOT a sandbox: workers can read files and open
sockets. The optional 'bubblewrap' and 'required' modes add Linux namespace
isolation and never fall back to a weaker mode. See WEAVER_004.md.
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
import socket
import struct
import subprocess
import sys
import tempfile
import time

from containment import CONTAINMENT_MODES, Resources, ScopeBackend
from execution import canonical
from receipts import RecordedExecution, digest
from research import Lead
from strict_json import load_exact

HEADER = struct.Struct('>I')
MAX_INBOUND = 16384          # bytes in one worker frame; requests are <= 4096 characters
MAX_OUTBOUND = 4 * 1024 ** 2  # host frames; responses are already bounded by the 1,000,000-character snapshot
MARKER = 'worker outcome: '
MAX_LOG_BYTES = 16 * 1024 * 1024
OUTCOMES = ('finished', 'deadline_exceeded', 'protocol_violation', 'worker_exited', 'budget_exhausted')
LEAD_FIELDS = {'claim', 'source', 'locator', 'access', 'excerpt'}
ISOLATION_MODES = ('process', 'bubblewrap', 'required')
WORKER_DIR = '/opt/omnis-worker'
# Measured WEAVER 004B configuration: new user/pid/net/ipc/uts/cgroup namespaces, no
# capabilities, empty environment, private /tmp. The only host files visible are
# filesystem_binds() (read-only: interpreter, the shared objects it maps, its standard
# library with site-packages hidden), the worker script (read-only) and its empty workdir.
BWRAP_BASE = ('--unshare-all', '--die-with-parent', '--new-session', '--cap-drop', 'ALL', '--clearenv',
              '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp')
# Modules the launcher, preflight and synthetic workers import; their native files are bound.
RUNTIME_MODULES = 'errno, json, os, resource, select, selectors, signal, socket, struct, subprocess, sys, time'
FILES_PROBE = '''
import ''' + RUNTIME_MODULES + ''', sysconfig
mapped = set()
for line in open("/proc/self/maps"):
    parts = line.split(None, 5)
    if len(parts) == 6 and parts[5].startswith("/"):
        mapped.add(parts[5].rstrip("\\n"))
paths = sysconfig.get_paths()
print(json.dumps({"mapped": sorted(mapped), "stdlib": paths["stdlib"], "platstdlib": paths["platstdlib"],
                  "purelib": paths["purelib"], "platlib": paths["platlib"]}))
'''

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

# Run inside the sandbox by 'required' mode before any worker. The host accepts exactly
# PREFLIGHT_FIELDS: every boolean False, host_environment [], complete True.
PREFLIGHT = '''
import json, os, socket, subprocess, sys
canary, port, host_pid, token, system_file = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
r = {}
try:
    open(canary).read(); r["read_host_file"] = True
except OSError:
    r["read_host_file"] = False
try:
    open(system_file, "rb").read(1); r["read_host_system_file"] = True
except OSError:
    r["read_host_system_file"] = False
try:
    socket.create_connection(("127.0.0.1", port), timeout=1).close(); r["reach_host_network"] = True
except OSError:
    r["reach_host_network"] = False
r["see_host_processes"] = os.path.exists("/proc/" + host_pid)
try:
    open(os.path.join(os.path.dirname(os.__file__), "omnis-preflight"), "w").close(); r["write_system_files"] = True
except OSError:
    r["write_system_files"] = False
# bwrap sets PWD to the sandbox cwd; Python's locale coercion sets LC_CTYPE.
r["host_environment"] = sorted(k for k, v in os.environ.items()
                               if k != "LC_CTYPE" and not (k == "PWD" and v == os.getcwd()))
subprocess.Popen([sys.executable, "-I", "-S", "-c", "import time; time.sleep(30)  # " + token],
                 start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
r["complete"] = True
print(json.dumps(r, sort_keys=True), flush=True)
'''
PREFLIGHT_FIELDS = {'read_host_file', 'read_host_system_file', 'reach_host_network', 'see_host_processes',
                    'write_system_files', 'host_environment', 'complete'}
# A host file that must exist and be readable outside the sandbox and invisible inside it.
SYSTEM_FILES = ('/etc/passwd', '/etc/hostname', '/etc/os-release')


def interpreter():
    """Base interpreter; a virtual environment's python may live outside the bound paths."""
    return os.path.realpath(getattr(sys, '_base_executable', sys.executable))


def elf_interpreter(path):
    """PT_INTERP of an ELF executable (the dynamic loader path it requests), or None."""
    with open(path, 'rb') as f:
        header = f.read(64)
        if header[:4] != b'\x7fELF' or header[4] not in (1, 2) or header[5] not in (1, 2):
            return None
        wide, order = header[4] == 2, '<' if header[5] == 1 else '>'
        if wide:
            phoff, = struct.unpack_from(order + 'Q', header, 32)
            phentsize, phnum = struct.unpack_from(order + 'HH', header, 54)
        else:
            phoff, = struct.unpack_from(order + 'I', header, 28)
            phentsize, phnum = struct.unpack_from(order + 'HH', header, 42)
        for i in range(min(phnum, 64)):
            f.seek(phoff + i * phentsize)
            entry = f.read(phentsize)
            if struct.unpack_from(order + 'I', entry, 0)[0] != 3:  # PT_INTERP
                continue
            if wide:
                offset, = struct.unpack_from(order + 'Q', entry, 8)
                size, = struct.unpack_from(order + 'Q', entry, 32)
            else:
                offset, = struct.unpack_from(order + 'I', entry, 4)
                size, = struct.unpack_from(order + 'I', entry, 16)
            f.seek(offset)
            return f.read(min(size, 4096)).split(b'\0', 1)[0].decode()
    return None


def filesystem_binds():
    """Read-only binds for exactly what the interpreter needs, measured on this host.

    A trusted host-side run of the base interpreter imports RUNTIME_MODULES and reports
    the files it has mapped plus its standard library. Site-packages are hidden behind
    an empty tmpfs; nothing else from the host (no /usr, /etc, /home) is visible.
    """
    python = interpreter()
    run = subprocess.run([python, '-I', '-S', '-c', FILES_PROBE], capture_output=True, timeout=30, env={})
    try:
        if run.returncode:
            raise ValueError
        found = json.loads(run.stdout)
        if type(found) is not dict or type(found.get('mapped')) is not list:
            raise ValueError
    except (ValueError, RecursionError):
        raise RuntimeError('isolation unavailable: interpreter file probe failed; refusing to run') from None
    binds = []
    libraries = sorted({os.path.realpath(found[k]) for k in ('stdlib', 'platstdlib')})
    for directory in libraries:
        binds += ['--ro-bind', directory, directory]
    candidates = {os.path.realpath(found[k]) for k in ('purelib', 'platlib')}
    candidates |= {os.path.join(d, name) for d in libraries for name in ('site-packages', 'dist-packages')}
    for hidden in sorted(candidates):
        if os.path.isdir(hidden) and any(hidden.startswith(d + os.sep) for d in libraries):
            binds += ['--tmpfs', hidden]
    files = {python} | {os.path.realpath(p) for p in found['mapped'] if os.path.isfile(p)}
    for path in sorted(files - {p for p in files if any(p.startswith(d + os.sep) for d in libraries)}):
        binds += ['--ro-bind', path, path]
    loader = elf_interpreter(python)
    if loader and os.path.realpath(loader) != loader:
        binds += ['--ro-bind', os.path.realpath(loader), loader]
    return binds


def processes_with(token):
    """Host PIDs whose command line contains token (Linux /proc)."""
    found = []
    for entry in os.listdir('/proc'):
        if entry.isdigit():
            try:
                with open(f'/proc/{entry}/cmdline', 'rb') as f:
                    if token.encode() in f.read():
                        found.append(int(entry))
            except OSError:
                pass
    return found


def kill_group(process):
    # The unreaped leader keeps the group id valid, so kill the group before waiting.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


class Sandbox:
    """Builds worker commands for one isolation mode; refuses rather than weakening."""

    def __init__(self, mode, limits):
        if mode not in ISOLATION_MODES:
            raise ValueError('unknown isolation mode')
        self.mode, self._limits = mode, limits
        self._bwrap, self._binds = None, []
        self.provenance = {'mode': mode}
        if mode == 'process':
            return
        if not sys.platform.startswith('linux'):
            raise RuntimeError('isolation unavailable: bubblewrap requires Linux; refusing to run')
        self._bwrap = shutil.which('bwrap')
        if self._bwrap is None:
            raise RuntimeError('isolation unavailable: bwrap not found; refusing to run')
        self._binds = filesystem_binds()
        version = subprocess.run([self._bwrap, '--version'], capture_output=True, timeout=10, env={})
        smoke = self._spawn_checked(['-c', 'pass'])
        if version.returncode or smoke.returncode:
            raise RuntimeError('isolation unavailable: bubblewrap failed to start; refusing to run')
        self.provenance.update(tool=version.stdout.decode().strip(), interpreter=interpreter(),
                               arguments=list(BWRAP_BASE) + self._binds)
        if mode == 'required':
            self.provenance['preflight'] = self._preflight()

    def command(self, workdir, worker):
        """worker: [script, *args] or ['-c', code, *args] (no host file bound)."""
        limits = self._limits
        rlimits = [limits.cpu_seconds, limits.memory_bytes, limits.open_files, limits.file_bytes, 0]
        if self.mode == 'process':
            return [sys.executable, '-I', '-S', '-c', LAUNCHER, *map(str, rlimits), *worker]
        binds = ['--bind', workdir, '/work', '--chdir', '/work']
        if worker[0] != '-c':
            inside = f'{WORKER_DIR}/{Path(worker[0]).name}'
            binds = ['--ro-bind', os.path.realpath(worker[0]), inside, *binds]
            worker = [inside, *worker[1:]]
        return [self._bwrap, *BWRAP_BASE, *self._binds, *binds,
                interpreter(), '-I', '-S', '-c', LAUNCHER, *map(str, rlimits), *worker]

    def _spawn_checked(self, worker, timeout=30):
        with tempfile.TemporaryDirectory(prefix='omnis-worker-') as workdir:
            process = subprocess.Popen(self.command(workdir, worker), stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={},
                                       close_fds=True, start_new_session=True)
            try:
                out, _ = process.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                out = b''
            finally:
                kill_group(process)
                process.stdout.close()
        return subprocess.CompletedProcess(process.args, process.returncode, out)

    PREFLIGHT_SECONDS = 30

    def _preflight(self):
        """Demonstrate containment on this host now; anything but a complete, clean result refuses."""
        token = 'omnis-preflight-' + os.urandom(8).hex()
        system_file = next((f for f in SYSTEM_FILES if os.access(f, os.R_OK)), None)
        if system_file is None:
            raise RuntimeError('isolation preflight has no host system file to test; refusing to run')
        with tempfile.TemporaryDirectory() as host_dir, socket.socket() as listener:
            canary = Path(host_dir) / 'canary'
            canary.write_text('omnis-canary')
            listener.bind(('127.0.0.1', 0))
            listener.listen()
            run = self._spawn_checked(['-c', PREFLIGHT, str(canary), str(listener.getsockname()[1]),
                                       str(os.getpid()), token, system_file], timeout=self.PREFLIGHT_SECONDS)
        time.sleep(0.2)
        escaped = processes_with(token)
        for pid in escaped:
            os.kill(pid, signal.SIGKILL)
        result = self._check_preflight(run)
        failed = sorted(k for k, v in result.items() if v is not False and k not in ('host_environment', 'complete'))
        if result['host_environment']:
            failed.append('host_environment')
        if escaped:
            failed.append('escaped_after_cleanup')
        if failed:
            raise RuntimeError('isolation preflight failed: ' + ', '.join(sorted(failed)) + '; refusing to run')
        del result['complete']
        result['escaped_after_cleanup'] = False
        return result

    @staticmethod
    def _check_preflight(run):
        """Exactly one well-formed, complete record from a probe that exited cleanly, or refuse."""
        lines = run.stdout.decode(errors='replace').strip().splitlines()
        try:
            if run.returncode != 0 or len(lines) != 1:
                raise ValueError
            result = json.loads(lines[0], object_pairs_hook=_unique)
        except (ValueError, RecursionError):
            raise RuntimeError('isolation preflight did not complete; refusing to run') from None
        if (type(result) is not dict or set(result) != PREFLIGHT_FIELDS or result['complete'] is not True
                or type(result['host_environment']) is not list
                or any(type(result[k]) is not bool for k in PREFLIGHT_FIELDS - {'host_environment'})):
            raise RuntimeError('isolation preflight result malformed or incomplete; refusing to run')
        return result


def _unique(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate key')
    return dict(pairs)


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
        if len(data) > MAX_OUTBOUND:
            raise RuntimeError('host frame exceeds MAX_OUTBOUND')  # host invariant, not worker fault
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
        self._failed = False
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    @property
    def head(self):
        return self._head

    def append(self, event):
        if self._failed:
            raise ValueError('operation log unusable after a failed write')
        entry = {'seq': self._seq + 1, 'previous': self._head, 'event': event}
        entry['hash'] = digest(entry)
        line = (canonical(entry) + '\n').encode('ascii')
        if self._size + len(line) > MAX_LOG_BYTES:
            raise ValueError('operation log size limit')
        try:
            view = memoryview(line)
            while view:  # os.write may write fewer bytes than asked
                view = view[os.write(self._fd, view):]
            os.fsync(self._fd)
        except BaseException:
            # The file may now end in a partial or unsynced line: stop, never guess.
            self._failed = True
            raise
        self._seq, self._size, self._head = entry['seq'], self._size + len(line), entry['hash']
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
    """Check the log's lifecycle and that it records exactly this receipt's journal.

    Each track: one spawn, its own journal entries ending in a close, one outcome; tracks do
    not interleave. A non-finished outcome must match the host's cancellation marker and a
    finished one must not. The log ends with the single sealed event for this receipt.
    Returns the isolation provenance every spawn recorded and the seal commits to, or
    None for a WEAVER 004 log that recorded none.

    Sealed-event shapes: WEAVER 004 (receipt only), 004B (+ isolation_sha256) and 004C
    with containment (+ containment_sha256). Under containment every spawn carries the
    sealed containment record, and a 'contained' event (the verified effective limits)
    must precede any journal entry of that track and any 'finished' outcome.
    """
    tracks = {t['id']: t for t in receipt['report']['research']['tracks']}
    sealed = events[-1] if events else None
    if type(sealed) is not dict or sealed.get('kind') != 'sealed' or sealed.get('receipt_sha256') != digest(receipt):
        raise ValueError('log does not end with this receipt')
    extra = set(sealed) - {'kind', 'receipt_sha256'}
    if extra not in (set(), {'isolation_sha256'}, {'isolation_sha256', 'containment_sha256'}):
        raise ValueError('invalid sealed event')
    legacy, contained = not extra, 'containment_sha256' in extra
    isolation = None
    verified = False
    current, last, done, entries = None, None, set(), []
    for event in events[:-1]:
        kind = event.get('kind')
        if kind == 'spawn':
            if current is not None or event.get('track') not in tracks or event['track'] in done:
                raise ValueError('invalid spawn in log')
            current, last = event['track'], None
            if legacy:
                if 'isolation' in event:
                    raise ValueError('isolation recorded but not sealed')
            elif type(event.get('isolation')) is not dict or digest(event['isolation']) != sealed['isolation_sha256']:
                raise ValueError('spawn isolation differs from sealed isolation')
            else:
                isolation = event['isolation']
            verified = False
            if not contained:
                if 'containment' in event:
                    raise ValueError('containment recorded but not sealed')
            elif type(event.get('containment')) is not dict or digest(event['containment']) != sealed['containment_sha256']:
                raise ValueError('spawn containment differs from sealed containment')
        elif kind == 'contained':
            if not contained or current is None or event.get('track') != current or verified or last is not None:
                raise ValueError('invalid containment record in log')
            verified = True
        elif kind == 'journal':
            if current is None or event['entry'].get('track') != current:
                raise ValueError('journal entry outside its track')
            if contained and not verified and event['entry'].get('kind') != 'close':
                raise ValueError('journal entry before containment was verified')
            last = event['entry']
            entries.append(last)
        elif kind == 'outcome':
            outcome = event.get('outcome')
            if current is None or event.get('track') != current or outcome not in OUTCOMES or not last or last['kind'] != 'close':
                raise ValueError('invalid outcome in log')
            if contained and outcome == 'finished' and not verified:
                raise ValueError('journal entry before containment was verified')
            track = tracks[current]
            marked = any(g.startswith(MARKER) for g in track['gaps'])
            if (marked if outcome == 'finished' else (track['status'], track['gaps']) != ('cancelled', [MARKER + outcome])):
                raise ValueError('outcome contradicts receipt')
            done.add(current)
            current = None
        else:
            raise ValueError('unexpected log event')
    if current is not None or done != set(tracks):
        raise ValueError('incomplete track lifecycle')
    if canonical(entries) != canonical(receipt['report']['journal']):
        raise ValueError('log and receipt journals differ')
    return isolation


def boundary(events, receipt):
    """Reconcile, then return the sealed execution boundary: isolation and containment records."""
    isolation = reconcile(events, receipt)
    found = None
    if 'containment_sha256' in events[-1]:
        found = next((e['containment'] for e in events if e.get('kind') == 'spawn'), None)
    return {'isolation': isolation, 'containment': found}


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

    def __init__(self, records, tracks, grants, log_path, total_budget=40, limits=Limits(),
                 isolation='process', containment='none', resources=None):
        if os.name != 'posix' or not hasattr(os, 'killpg'):
            raise RuntimeError('WEAVER 004 runtime requires POSIX process groups')
        if type(limits) is not Limits:
            raise TypeError('trusted Limits required')
        if containment not in CONTAINMENT_MODES:
            raise ValueError('unknown containment mode')
        if containment == 'required' and type(resources) is not Resources:
            raise TypeError('trusted Resources required for containment')
        # Decided before the log exists: a refused isolation or containment mode leaves nothing
        # behind. Each is verified separately; requesting both requires both.
        self._sandbox = Sandbox(isolation, limits)
        self._containment = ScopeBackend(resources) if containment == 'required' else None
        tracks = tuple(tracks)
        self._run = RecordedExecution(records, tracks, grants, total_budget)
        self._tracks = {t.id: t for t in tracks}
        self._limits = limits
        self._outcomes = {}
        self._attempted = set()
        self._sealed = None
        self._logged = 0
        self._log = OperationLog(log_path)

    def _sync(self):
        """Durably log every new journal entry; called before any reply to a worker."""
        journal = self._run._runner.report()['journal']
        for entry in journal[self._logged:]:
            self._log.append({'kind': 'journal', 'entry': entry})
        self._logged = len(journal)

    def run(self, track_id, worker):
        if track_id not in self._tracks or track_id in self._attempted:
            raise ValueError('unknown or already run track')
        if type(worker) not in (list, tuple) or not worker or any(type(a) is not str for a in worker):
            raise ValueError('worker command must be a list of strings')
        self._attempted.add(track_id)  # a host error mid-run must not allow a second attempt
        track, limits = self._tracks[track_id], self._limits
        track_deadline = time.monotonic() + limits.track_seconds
        def deadline():
            return min(time.monotonic() + limits.operation_seconds, track_deadline)
        spawn = {'kind': 'spawn', 'track': track_id, 'limits': asdict(limits),
                 'worker': [Path(worker[0]).name, *worker[1:]], 'isolation': self._sandbox.provenance}
        if self._containment:
            spawn['containment'] = self._containment.provenance
        self._log.append(spawn)
        workdir = tempfile.mkdtemp(prefix='omnis-worker-')
        process, contained, outcome, detail = None, None, 'finished', ''
        usage = cleanup = None
        try:
            try:
                command = self._sandbox.command(workdir, list(worker))
                pipes = dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             cwd=workdir, close_fds=True)
                if self._containment:
                    contained = self._containment.start(command, **pipes)
                    process = contained.process
                else:
                    process = subprocess.Popen(command, env={}, start_new_session=True, **pipes)
            except OSError:
                raise Failure('worker_exited', 'spawn failed') from None
            if contained:
                try:
                    record = self._containment.verify(contained, deadline())
                except RuntimeError:
                    raise Failure('worker_exited', 'containment not verified') from None
                self._log.append(dict(record, kind='contained', track=track_id))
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
                        if type(gaps) is not list or any(type(g) is str and g.startswith(MARKER) for g in gaps):
                            raise ValueError('invalid gaps')  # the failure marker is host-only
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
            if contained is not None:
                usage, cleanup = self._containment.stop(contained)
            if process is not None:
                self._stop(process)
            shutil.rmtree(workdir, ignore_errors=True)
        if outcome != 'finished':
            self._run.finish(track_id, 'cancelled', gaps=[MARKER + outcome])
            self._sync()
        result = {'kind': 'outcome', 'track': track_id, 'outcome': outcome, 'detail': detail,
                  'exit_status': None if process is None else process.returncode}
        if self._containment:
            result.update(usage=usage or {}, cleanup=cleanup or {'scope_killed': False, 'unit_gone': False})
        self._log.append(result)
        self._outcomes[track_id] = outcome
        return outcome

    @staticmethod
    def _stop(process):
        kill_group(process)
        process.stdin.close()
        process.stdout.close()

    def isolation(self):
        return json.loads(json.dumps(self._sandbox.provenance))

    def containment(self):
        if self._containment is None:
            return {'mode': 'none'}
        return json.loads(json.dumps(self._containment.provenance))

    def outcomes(self):
        return dict(self._outcomes)

    def report(self):
        return self._run._runner.report()

    def seal(self):
        """Seal once every track has run; later calls return the same receipt and head."""
        if self._sealed is None:
            if set(self._outcomes) != set(self._tracks):
                raise ValueError('every track must run before sealing')
            receipt = self._run.seal()
            sealed = {'kind': 'sealed', 'receipt_sha256': digest(receipt),
                      'isolation_sha256': digest(self._sandbox.provenance)}
            if self._containment:
                sealed['containment_sha256'] = digest(self._containment.provenance)
            self._log.append(sealed)
            self._sealed = (canonical(receipt), self._log.head)
        return json.loads(self._sealed[0]), self._sealed[1]

    def close(self):
        self._log.close()
