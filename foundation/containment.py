"""WEAVER 004C: optional aggregate resource containment through systemd user scopes.

Every worker runs inside its own transient systemd user scope, a cgroup v2 leaf with:
- TasksMax: process count for the whole tree, setsid descendants included;
- MemoryMax with MemorySwapMax=0: aggregate memory, no swap;
- CPUQuota: aggregate CPU.

A trusted gate runs first inside the scope, outside bubblewrap. It reads the effective
limits from the cgroup files the kernel enforces, reports them on a private pipe, and
execs the worker only if they match what was requested; otherwise it exits without
running anything. The host independently re-reads the same files before sending the
worker its first frame. Termination kills the whole scope, and cleanup is confirmed
by the cgroup directory disappearing.

Construction runs bounded over-limit probes in a scope and refuses unless every limit
is observed to hold. Nothing here needs privilege or changes host-wide settings: it
uses the user's own systemd manager and the controllers it delegates.
"""
from dataclasses import asdict, dataclass
import json
import os
import selectors
import shutil
import subprocess
import sys
import time

CONTAINMENT_MODES = ('none', 'required')
CGROUP_ROOT = '/sys/fs/cgroup'
SYSTEMD_RUN = ['systemd-run']
SYSTEMCTL = ['systemctl']
CPU_PERIOD_USEC = 100000  # systemd's CPUQuota period
GATE_REFUSED = 70
CLEANUP_SECONDS = 5.0
ANCHOR_SECONDS = 600  # upper bound on how long the gate holds an empty scope; stop() kills it sooner
REPORT_FIELDS = {'ok', 'cgroup', 'effective'}

# Trusted: runs in the scope before the worker.
# argv: fd tasks memory quota period hold_seconds root proc -- command
# Writes one report line; if verified, forks the worker and stays in the scope as its anchor so the
# cgroup (and its accounting) outlives the worker until the host has read usage and killed the scope.
# A second line carries the worker's exit status. The anchor leaves after hold_seconds at most.
GATE = '''
import json, os, signal, sys, time
fd = int(sys.argv[1])
tasks, memory, quota, period = map(int, sys.argv[2:6])
hold = float(sys.argv[6])
root, proc = sys.argv[7], sys.argv[8]
command = sys.argv[10:] if sys.argv[9] == "--" else []
expected = {"pids.max": tasks, "memory.max": memory, "memory.swap.max": 0, "cpu.max": [quota, period]}
report = {"ok": False, "cgroup": None, "effective": {}}
def number(word):
    return int(word) if word.isdigit() else word
try:
    unified = [line[3:] for line in open(proc).read().splitlines() if line.startswith("0::")]
    if len(unified) == 1 and unified[0].startswith("/"):
        report["cgroup"] = unified[0]
        directory = os.path.join(root, unified[0].lstrip("/"))
        for name in expected:
            try:
                words = open(os.path.join(directory, name)).read().split()
            except OSError:
                report["effective"][name] = None
                continue
            values = [number(w) for w in words]
            report["effective"][name] = values if name == "cpu.max" else (values[0] if len(values) == 1 else values)
        report["ok"] = bool(command) and report["effective"] == expected
except (OSError, ValueError):
    pass
os.write(fd, json.dumps(report, sort_keys=True).encode() + b"\\n")
if not report["ok"]:
    os.close(fd)
    os._exit(''' + str(GATE_REFUSED) + ''')
pid = os.fork()
if pid == 0:
    os.close(fd)
    os.execve(command[0], command, {})
for stream in (0, 1, 2):  # the worker owns the frame pipes; their EOF is the worker's
    os.close(stream)
_, status = os.waitpid(pid, 0)
code = os.waitstatus_to_exitcode(status)
os.write(fd, json.dumps({"exit": code}).encode() + b"\\n")
os.close(fd)
end = time.monotonic() + hold
while time.monotonic() < end:
    time.sleep(min(0.1, max(end - time.monotonic(), 0)))
os._exit(code if 0 <= code < 256 else 128 - code)
'''

# Trusted, bounded: run once in a scope at construction to observe each limit holding.
PROBE = '''
import json, subprocess, sys, time
tasks, memory, cpu_seconds = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
result = {}
children = []
attempted = tasks + 8
try:
    for _ in range(attempted):
        children.append(subprocess.Popen([sys.executable, "-I", "-S", "-c", "import time; time.sleep(10)"],
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
except OSError:
    pass
for child in children:
    child.kill(); child.wait()
result["tasks"] = {"attempted": attempted, "started": len(children) + 1}
size = min(2 * memory, memory + 64 * 1024 * 1024)
hog = subprocess.run([sys.executable, "-I", "-S", "-c", "import time; d = b'\\\\x01' * %d; time.sleep(0.2)" % size],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
result["memory"] = {"attempted_bytes": size, "exit": hog.returncode, "killed": hog.returncode != 0}
started, cpu = time.monotonic(), time.process_time()
while time.monotonic() - started < cpu_seconds:
    pass
result["cpu"] = {"seconds": cpu_seconds, "share": round((time.process_time() - cpu) / cpu_seconds, 3)}
print(json.dumps(result, sort_keys=True), flush=True)
'''


@dataclass(frozen=True)
class Resources:
    tasks: int = 32                     # processes and threads in the whole worker tree
    memory_bytes: int = 256 * 1024 ** 2  # aggregate, swap disallowed
    cpu_percent: int = 50               # of one CPU, aggregate

    def __post_init__(self):
        for value, low, high in ((self.tasks, 2, 4096), (self.memory_bytes, 16 * 1024 ** 2, 2 ** 40),
                                 (self.cpu_percent, 1, 400)):
            if type(value) is not int or not low <= value <= high:
                raise ValueError('invalid resource containment limit')


def expected(resources):
    return {'pids.max': resources.tasks, 'memory.max': resources.memory_bytes, 'memory.swap.max': 0,
            'cpu.max': [resources.cpu_percent * CPU_PERIOD_USEC // 100, CPU_PERIOD_USEC]}


def gate_arguments(resources, hold=ANCHOR_SECONDS):
    quota, period = expected(resources)['cpu.max']
    return [str(resources.tasks), str(resources.memory_bytes), str(quota), str(period), str(hold)]


def _unique(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate key')
    return dict(pairs)


def _safe_cgroup(path):
    return (type(path) is str and path.startswith('/') and '\0' not in path
            and not any(part in ('.', '..') for part in path.split('/')))


def check_report(data, resources):
    """The gate's report: exact fields, ok, an absolute cgroup path and exactly the requested limits."""
    try:
        report = json.loads(data.decode(), object_pairs_hook=_unique)
    except (ValueError, UnicodeDecodeError, RecursionError):
        raise RuntimeError('containment gate report missing or malformed; refusing to run') from None
    if (type(report) is not dict or set(report) != REPORT_FIELDS or report['ok'] is not True
            or not _safe_cgroup(report['cgroup']) or report['effective'] != expected(resources)):
        raise RuntimeError('containment limits not verified; refusing to run')
    return report


def read_effective(cgroup):
    """Host-side read of the same kernel control files the gate checked."""
    directory = os.path.join(CGROUP_ROOT, cgroup.lstrip('/'))
    effective = {}
    for name in ('pids.max', 'memory.max', 'memory.swap.max', 'cpu.max'):
        try:
            with open(os.path.join(directory, name)) as f:
                words = f.read().split()
        except OSError:
            effective[name] = None
            continue
        values = [int(w) if w.isdigit() else w for w in words]
        effective[name] = values if name == 'cpu.max' else (values[0] if len(values) == 1 else values)
    return effective


def _read_text(dfd, name):
    """Read one control file relative to an open cgroup directory descriptor."""
    fd = os.open(name, os.O_RDONLY, dir_fd=dfd)
    with os.fdopen(fd) as f:
        return f.read()


def read_usage(cgroup):
    """CPU accounting, peaks and memory events, read before the scope is killed.

    Every file is read relative to one open descriptor of the cgroup directory, and the scope
    identity (scope.inode) is that descriptor's inode. All values in a sample therefore come from
    the one directory object that was opened: if the path is replaced meanwhile, reads stay bound to
    the original (and fail once it is removed), and the identity differs from a sample of the
    replacement. Missing or unreadable files are omitted, never defaulted."""
    directory = os.path.join(CGROUP_ROOT, cgroup.lstrip('/'))
    try:
        dfd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return {}
    usage = {}
    try:
        try:
            for line in _read_text(dfd, 'cpu.stat').splitlines():
                key, _, value = line.partition(' ')
                if key in ('usage_usec', 'nr_throttled', 'throttled_usec') and value.strip().isdigit():
                    usage[key] = int(value)
        except OSError:
            pass
        for name in ('memory.peak', 'pids.peak', 'memory.current', 'pids.current'):
            try:
                value = _read_text(dfd, name).strip()
            except OSError:
                continue
            if value.isdigit():
                usage[name] = int(value)
        try:
            for line in _read_text(dfd, 'memory.events').splitlines():
                key, _, value = line.partition(' ')
                if key in ('oom', 'oom_kill', 'max') and value.strip().isdigit():
                    usage['memory.events.' + key] = int(value)
        except OSError:
            pass
        usage.update(read_diagnostics(dfd))
        usage['scope.inode'] = os.fstat(dfd).st_ino
    finally:
        os.close(dfd)
    return usage


DIAGNOSTIC_STAT = ('workingset_refault_file', 'workingset_refault_anon', 'pgmajfault', 'pgscan', 'pgsteal')


def read_diagnostics(dfd):
    """Cumulative reclaim and pressure counters, for diagnosing stalls. Observational only: never
    acceptance evidence, and a correlation with a stall would not by itself establish its cause."""
    out = {}
    try:
        for line in _read_text(dfd, 'memory.stat').splitlines():
            key, _, value = line.partition(' ')
            if key in DIAGNOSTIC_STAT and value.strip().isdigit():
                out['memory.stat.' + key] = int(value)
    except OSError:
        pass
    try:
        for line in _read_text(dfd, 'memory.pressure').splitlines():
            kind, _, rest = line.partition(' ')
            fields = dict(item.partition('=')[::2] for item in rest.split())
            if kind in ('some', 'full') and fields.get('total', '').isdigit():
                out[f'memory.pressure.{kind}_total_usec'] = int(fields['total'])
    except OSError:
        pass
    return out


def interpreter():
    return os.path.realpath(getattr(sys, '_base_executable', sys.executable))


class Contained:
    """One worker's scope: the process, its unit name and the gate's report pipe."""

    def __init__(self, process, unit, report_fd):
        self.process, self.unit, self.report_fd = process, unit, report_fd
        self.cgroup = None
        self.pending = b''  # bytes read past the report line

    def close_report(self):
        if self.report_fd is not None:
            os.close(self.report_fd)
            self.report_fd = None


class ScopeBackend:
    """Refuses at construction unless every limit is observed to hold in a real scope."""

    PROBE_CPU_SECONDS = 0.5

    def __init__(self, resources):
        if type(resources) is not Resources:
            raise TypeError('trusted Resources required')
        if not sys.platform.startswith('linux'):
            raise RuntimeError('containment unavailable: systemd user scopes require Linux; refusing to run')
        if shutil.which(SYSTEMD_RUN[0]) is None or shutil.which(SYSTEMCTL[0]) is None:
            raise RuntimeError('containment unavailable: systemd-run or systemctl not found; refusing to run')
        if not os.path.exists(os.path.join(CGROUP_ROOT, 'cgroup.controllers')):
            raise RuntimeError('containment unavailable: cgroup v2 unified hierarchy not mounted; refusing to run')
        self.expected = resources
        version = self._run([*SYSTEMD_RUN, '--version'])
        if version.returncode or not version.stdout.strip():
            raise RuntimeError('containment unavailable: systemd-run failed; refusing to run')
        self.provenance = {'mode': 'required', 'backend': 'systemd-user-scope',
                           'tool': version.stdout.decode(errors='replace').splitlines()[0].strip(),
                           'requested': asdict(resources), 'properties': self.properties(resources),
                           'cgroup_root': CGROUP_ROOT}
        self.provenance['preflight'] = self._preflight()

    @staticmethod
    def environment():
        """Only what systemd-run needs to reach the user manager; the gate clears it before exec."""
        runtime = os.environ.get('XDG_RUNTIME_DIR') or f'/run/user/{os.getuid()}'
        return {'XDG_RUNTIME_DIR': runtime,
                'DBUS_SESSION_BUS_ADDRESS': os.environ.get('DBUS_SESSION_BUS_ADDRESS') or f'unix:path={runtime}/bus'}

    def _run(self, command, timeout=30):
        try:
            return subprocess.run(command, capture_output=True, timeout=timeout, env=self.environment())
        except (OSError, subprocess.SubprocessError):
            return subprocess.CompletedProcess(command, 1, b'', b'')

    @staticmethod
    def properties(resources):
        # OOMPolicy=continue: an aggregate-memory OOM kill removes the offending process (the kernel's
        # choice) and the worker gets a structured outcome, instead of systemd stopping the scope.
        return [f'TasksMax={resources.tasks}', f'MemoryMax={resources.memory_bytes}', 'MemorySwapMax=0',
                f'CPUQuota={resources.cpu_percent}%', 'OOMPolicy=continue']

    def command(self, unit, report_fd, inner):
        """systemd-run scope -> trusted gate -> inner (the sandbox/launcher command)."""
        scope = [*SYSTEMD_RUN, '--user', '--scope', '--quiet', '--collect', f'--unit={unit}']
        for item in self.properties(self.expected):
            scope += ['-p', item]
        gate = [interpreter(), '-I', '-S', '-c', GATE, str(report_fd), *gate_arguments(self.expected),
                CGROUP_ROOT, '/proc/self/cgroup', '--']
        return [*scope, '--', *gate, *inner]

    def start(self, inner, **popen):
        unit = 'omnis-' + os.urandom(8).hex()
        read, write = os.pipe()
        try:
            process = subprocess.Popen(self.command(unit, write, inner), pass_fds=(write,),
                                       env=self.environment(), start_new_session=True, **popen)
        except BaseException:
            os.close(read)
            raise
        finally:
            os.close(write)
        return Contained(process, unit, read)

    def verify(self, contained, deadline):
        """Read the gate's report, then re-read the kernel's files ourselves; refuse on any mismatch."""
        data = b''
        with selectors.DefaultSelector() as selector:
            selector.register(contained.report_fd, selectors.EVENT_READ)
            while b'\n' not in data and len(data) <= 65536:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    raise RuntimeError('containment gate report timed out; refusing to run')
                chunk = os.read(contained.report_fd, 4096)
                if not chunk:
                    break
                data += chunk
        line, _, contained.pending = data.partition(b'\n')
        report = check_report(line, self.expected)
        contained.cgroup = report['cgroup']
        if read_effective(report['cgroup']) != expected(self.expected):
            raise RuntimeError('containment limits differ when read by the host; refusing to run')
        return {'unit': contained.unit, 'cgroup': report['cgroup'], 'effective': report['effective'],
                'baseline_usage': read_usage(contained.cgroup)}

    @staticmethod
    def _worker_exit(contained):
        """The gate's second line, if the worker has already exited; never blocks."""
        data = contained.pending
        if contained.report_fd is not None:
            os.set_blocking(contained.report_fd, False)
            try:
                while len(data) <= 65536:
                    chunk = os.read(contained.report_fd, 4096)
                    if not chunk:
                        break
                    data += chunk
            except BlockingIOError:
                pass
        try:
            value = json.loads(data.split(b'\n')[0], object_pairs_hook=_unique)
            return value['exit'] if type(value) is dict and set(value) == {'exit'} and type(value['exit']) is int else None
        except (ValueError, RecursionError):
            return None

    def stop(self, contained):
        """Read usage while the anchor holds the scope, kill it, confirm the cgroup is gone.

        Returns (usage, cleanup); usage includes the worker's own exit status when known."""
        usage = read_usage(contained.cgroup) if contained.cgroup else {}
        usage['worker_exit'] = self._worker_exit(contained)
        contained.close_report()
        kill = self._run([*SYSTEMCTL, '--user', 'kill', '--signal=SIGKILL', contained.unit + '.scope'], timeout=10)
        gone = False
        end = time.monotonic() + CLEANUP_SECONDS
        while time.monotonic() < end:
            if contained.cgroup:
                # The kernel's view: the scope's cgroup directory is removed once it is empty and collected.
                gone = not os.path.exists(os.path.join(CGROUP_ROOT, contained.cgroup.lstrip('/')))
            else:
                # No verified cgroup (the gate refused or never reported): ask the user manager.
                state = self._run([*SYSTEMCTL, '--user', 'show', '-p', 'ActiveState', '--value',
                                   contained.unit + '.scope'], timeout=5)
                gone = state.returncode == 0 and state.stdout.strip() in (b'inactive', b'failed', b'')
            if gone:
                break
            time.sleep(0.05)
        return usage, {'scope_killed': kill.returncode == 0, 'unit_gone': gone}

    @staticmethod
    def _drain(process, deadline):
        """Read the probe's stdout and stderr to EOF (the probe's exit); the anchor gate keeps running."""
        output = {process.stdout: b'', process.stderr: b''}
        with selectors.DefaultSelector() as selector:
            for stream in output:
                selector.register(stream, selectors.EVENT_READ)
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise RuntimeError('containment preflight timed out; refusing to run')
                for key, _ in selector.select(remaining):
                    chunk = os.read(key.fd, 65536)
                    if chunk and len(output[key.fileobj]) < 1024 * 1024:
                        output[key.fileobj] += chunk
                    elif not chunk:
                        selector.unregister(key.fileobj)
        return output[process.stdout], output[process.stderr]

    def _preflight(self):
        resources = self.expected
        contained = self.start([interpreter(), '-I', '-S', '-c', PROBE, str(resources.tasks),
                                str(resources.memory_bytes), str(self.PROBE_CPU_SECONDS)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               close_fds=True)
        out = err = b''
        try:
            record = self.verify(contained, time.monotonic() + 30)
            out, err = self._drain(contained.process, time.monotonic() + 60)
            # The probe has closed its output; give the gate a moment to report its exit status.
            self._wait_exit_line(contained, time.monotonic() + 5)
        finally:
            usage, cleanup = self.stop(contained)
            try:
                os.killpg(contained.process.pid, 9)
            except (ProcessLookupError, PermissionError):
                pass
            contained.process.wait()
            for stream in (contained.process.stdout, contained.process.stderr):
                if stream:
                    stream.close()
        exit_code = usage.get('worker_exit')
        try:
            lines = out.decode().strip().splitlines()
            if exit_code != 0 or len(lines) != 1:
                raise ValueError
            result = json.loads(lines[0], object_pairs_hook=_unique)
            tasks, memory, cpu = result['tasks'], result['memory'], result['cpu']
            held = {'tasks': tasks['started'] <= resources.tasks < tasks['attempted'],
                    'memory': memory['killed'] is True,
                    'cpu': cpu['share'] <= resources.cpu_percent / 100 * 1.5 + 0.05,
                    'accounting': type(usage.get('usage_usec')) is int and usage['usage_usec'] > 0,
                    'cleanup': cleanup['unit_gone'] is True}
        except (ValueError, KeyError, TypeError, RecursionError):
            detail = err.decode(errors='replace').strip().splitlines()[-1:] or ['no stderr']
            raise RuntimeError(f'containment preflight did not complete (exit {exit_code}: '
                               f'{detail[0][:200]}); refusing to run') from None
        failed = sorted(k for k, ok in held.items() if not ok)
        if failed:
            raise RuntimeError('containment preflight failed: ' + ', '.join(failed) + '; refusing to run')
        return dict(result, verified=record['effective'], cleanup=cleanup, usage=usage)

    @staticmethod
    def _wait_exit_line(contained, deadline):
        with selectors.DefaultSelector() as selector:
            selector.register(contained.report_fd, selectors.EVENT_READ)
            while b'\n' not in contained.pending:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    return
                chunk = os.read(contained.report_fd, 4096)
                if not chunk:
                    return
                contained.pending += chunk
