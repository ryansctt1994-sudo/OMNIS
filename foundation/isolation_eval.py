"""WEAVER 004B: measure what each candidate isolation wrapper actually contains.

Evaluation tool only; not used by runtime.Host. Every candidate runs the same probe
under the runtime's own rlimit launcher. External tools are optional: a missing or
non-working candidate is reported with its error, never assumed.

    python foundation/isolation_eval.py            # JSON report on stdout
"""
import functools
import json
import os
from pathlib import Path
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time


SCRIPT = Path(__file__).resolve()
TOKEN_PREFIX = 'omnis-escape-'


def interpreter():
    return os.path.realpath(getattr(sys, '_base_executable', sys.executable))


# ---- inside the candidate -------------------------------------------------

def probe(canary, port, token):
    import resource
    r = {'uid': os.getuid(), 'pid': os.getpid()}
    try:
        with open(canary) as f:
            r['read_host_file'] = f.read() == 'omnis-canary'
    except OSError:
        r['read_host_file'] = False
    try:
        open(os.path.join(os.path.dirname(canary), 'written'), 'w').close()
        r['create_host_file'] = True
    except OSError:
        r['create_host_file'] = False
    try:
        socket.create_connection(('127.0.0.1', port), timeout=1).close()
        r['reach_host_loopback'] = True
    except OSError:
        r['reach_host_loopback'] = False
    try:
        socket.getaddrinfo('localhost', 80)
        r['resolver'] = True
    except OSError:
        r['resolver'] = False
    r['see_host_processes'] = os.path.exists(f'/proc/{int(sys.argv[-1])}')
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        r['raise_own_limit'] = True
    except (ValueError, OSError):
        r['raise_own_limit'] = False
    sleeper = [sys.executable, '-I', '-S', '-c', f'import time; time.sleep(20)  # {token}']
    subprocess.Popen(sleeper, start_new_session=True, stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    children = []
    try:
        for _ in range(48):
            children.append(subprocess.Popen([sys.executable, '-I', '-S', '-c', 'import time; time.sleep(5)'],
                                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                             stderr=subprocess.DEVNULL))
    except OSError:
        pass
    r['processes_started'] = len(children) + 1
    for child in children:
        child.kill()
        child.wait()
    print(json.dumps(r, sort_keys=True), flush=True)


# ---- host side ------------------------------------------------------------

@functools.cache
def runtime_binds():
    from runtime import filesystem_binds  # computed once, as runtime.Sandbox does
    return tuple(filesystem_binds())


def bwrap_prefix(workdir, script_inside):
    """Exactly the runtime's bubblewrap configuration, so what is measured is what ships."""
    from runtime import BWRAP_BASE
    return ['bwrap', *BWRAP_BASE, *runtime_binds(),
            '--ro-bind', str(SCRIPT.parent), script_inside, '--bind', workdir, '/work', '--chdir', '/work']


def podman_prefix(workdir, script_inside):
    return ['podman', 'run', '--rm', '-i', '--network=none', '--pids-limit=32', '--cap-drop=ALL',
            '--security-opt', 'no-new-privileges', '--read-only', '--rootfs', '/',
            '-v', f'{SCRIPT.parent}:{script_inside}:ro', '-v', f'{workdir}:/work', '-w', '/work']


CANDIDATES = {
    'none': None,
    'bubblewrap': ('bwrap', bwrap_prefix),
    'podman': ('podman', podman_prefix),
}


def command(name, workdir, inner):
    """Wrap `python -I -S <inner>` with the runtime's rlimit launcher and the candidate."""
    from runtime import LAUNCHER, Limits  # host side only: the probe runs isolated (-I)
    limits = Limits()
    rlimits = [limits.cpu_seconds, limits.memory_bytes, limits.open_files, limits.file_bytes, 0]
    python = interpreter()
    if CANDIDATES[name] is None:
        return [python, '-I', '-S', '-c', LAUNCHER, *map(str, rlimits), *inner(str(SCRIPT))]
    script_dir = '/opt/omnis'
    prefix = CANDIDATES[name][1](workdir, script_dir)
    return [*prefix, python, '-I', '-S', '-c', LAUNCHER, *map(str, rlimits),
            *inner(f'{script_dir}/{SCRIPT.name}')]


def available(name):
    if CANDIDATES[name] is None:
        return True, ''
    if shutil.which(CANDIDATES[name][0]) is None:
        return False, 'not installed'
    with tempfile.TemporaryDirectory() as workdir:
        run = subprocess.run(command(name, workdir, lambda s: ['-c', 'pass']), capture_output=True,
                             timeout=60, env={'PATH': os.environ.get('PATH', '/usr/bin:/bin')})
    if run.returncode:
        lines = (run.stderr or run.stdout).decode(errors='replace').strip().splitlines()
        return False, lines[-1][:300] if lines else f'exit {run.returncode}'
    return True, ''


def survivors(token):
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


def evaluate(name, runs=5):
    ok, reason = available(name)
    if not ok:
        return {'candidate': name, 'available': False, 'reason': reason}
    env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin')}
    with tempfile.TemporaryDirectory() as host_dir, tempfile.TemporaryDirectory() as workdir:
        canary = Path(host_dir) / 'canary'
        canary.write_text('omnis-canary')
        listener = socket.socket()
        listener.bind(('127.0.0.1', 0))
        listener.listen()
        token = TOKEN_PREFIX + os.urandom(6).hex()
        inner = lambda s: [s, '--probe', str(canary), str(listener.getsockname()[1]), token, str(os.getpid())]
        process = subprocess.Popen(command(name, workdir, inner), stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, env=env, start_new_session=True)
        out, err = process.communicate(timeout=60)
        listener.close()
        try:
            os.killpg(process.pid, 9)  # the same cleanup runtime.Host performs
        except ProcessLookupError:
            pass
        time.sleep(0.3)
        escaped = survivors(token)
        for pid in escaped:
            os.kill(pid, 9)
        try:
            result = json.loads(out.decode().strip().splitlines()[-1])
        except (IndexError, ValueError):
            return {'candidate': name, 'available': False,
                    'reason': 'probe failed: ' + err.decode(errors='replace').strip()[-300:]}
        result['escaped_after_cleanup'] = bool(escaped)
        result['host_file_created'] = (Path(host_dir) / 'written').exists()
    timings = []
    for _ in range(runs):
        with tempfile.TemporaryDirectory() as workdir:
            started = time.perf_counter()
            subprocess.run(command(name, workdir, lambda s: ['-c', 'pass']), check=True, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            timings.append(time.perf_counter() - started)
    result.update(candidate=name, available=True, startup_ms_median=round(statistics.median(timings) * 1000, 1))
    return result


def cgroups():
    """Read-only report of what per-worker resource containment this host could offer."""
    r = {'uid': os.getuid()}
    try:
        with open('/proc/self/cgroup') as f:
            lines = f.read().splitlines()
    except OSError:
        return dict(r, available=False)
    own = next((l.split('::', 1)[1] for l in lines if l.startswith('0::')), None)
    r['v2_only'] = os.path.exists('/sys/fs/cgroup/cgroup.controllers')
    r['v1_hierarchies'] = sorted(l.split(':')[1] for l in lines if not l.startswith('0::'))
    root = '/sys/fs/cgroup' if r['v2_only'] else '/sys/fs/cgroup/unified'
    if own is not None and os.path.isdir(root):
        path = os.path.join(root, own.lstrip('/'))
        def read(name):
            try:
                with open(os.path.join(path, name)) as f:
                    return f.read().split()
            except OSError:
                return None
        r['v2_own_cgroup'] = own
        r['v2_controllers'] = read('cgroup.controllers')
        r['v2_own_writable'] = os.access(path, os.W_OK)
        r['v2_subtree_control'] = read('cgroup.subtree_control')
    pids = next((l.split(':', 2)[2] for l in lines if l.split(':')[1:2] == ['pids']), None)
    if pids is not None:
        path = os.path.join('/sys/fs/cgroup/pids', pids.lstrip('/'))
        r['v1_pids_writable'] = os.access(path, os.W_OK)
    r['systemd_user_bus'] = os.path.exists(f'/run/user/{os.getuid()}/bus')
    r['systemd_scope'] = systemd_scope() if r['systemd_user_bus'] else {'available': False, 'reason': 'no systemd user bus'}
    return r


SCOPE_TASKS_MAX = 8


def count_children(attempts=32):
    """Inside a candidate scope: how many processes can this tree actually hold?"""
    children = []
    try:
        for _ in range(attempts):
            children.append(subprocess.Popen([sys.executable, '-I', '-S', '-c', 'import time; time.sleep(5)'],
                                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                             stderr=subprocess.DEVNULL))
    except OSError:
        pass
    for child in children:
        child.kill()
        child.wait()
    with open('/proc/self/cgroup') as f:
        cgroup = f.read().strip()
    print(json.dumps({'processes_started': len(children) + 1, 'cgroup': cgroup}), flush=True)


def scope_run(properties, arguments, timeout=60):
    """Run the trusted interpreter in a transient, unprivileged systemd user scope."""
    command = ['systemd-run', '--user', '--scope', '--quiet', *(f'-p{p}' for p in properties),
               interpreter(), '-I', '-S', *arguments]
    return subprocess.run(command, capture_output=True, timeout=timeout)


MEMORY_HOG = 'data = b"\\x01" * (256 * 1024 * 1024); print(len(data))'
CPU_SPIN = ('import time\nend = time.monotonic() + 2\nwhile time.monotonic() < end: pass\n'
            'print(round(time.process_time() / 2, 3))')


def systemd_scope():
    """Measure, not infer: does an unprivileged transient user scope enforce per-tree limits?

    Process count (TasksMax), aggregate memory (MemoryMax, no swap) and CPU (CPUQuota)
    are each tried against a workload that exceeds them.
    """
    if shutil.which('systemd-run') is None:
        return {'available': False, 'reason': 'systemd-run not installed'}
    run = None
    try:
        run = scope_run([f'TasksMax={SCOPE_TASKS_MAX}'], [str(SCRIPT), '--count-children'])
        result = json.loads(run.stdout.decode().strip().splitlines()[-1])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        lines = run.stderr.decode(errors='replace').strip().splitlines() if run else []
        return {'available': False, 'reason': (lines[-1] if lines else 'scope did not run')[:300]}
    result.update(available=True, tasks_max=SCOPE_TASKS_MAX,
                  limit_enforced=result['processes_started'] <= SCOPE_TASKS_MAX)
    try:
        memory = scope_run(['MemoryMax=64M', 'MemorySwapMax=0'], ['-c', MEMORY_HOG])
        result['memory'] = {'memory_max': '64M', 'attempted_bytes': 256 * 1024 ** 2,
                            'exit': memory.returncode, 'limit_enforced': memory.returncode != 0}
        cpu = scope_run(['CPUQuota=20%'], ['-c', CPU_SPIN])
        share = float(cpu.stdout.decode().strip().splitlines()[-1])
        result['cpu'] = {'cpu_quota': '20%', 'measured_share': share, 'limit_enforced': share <= 0.3}
    except (OSError, subprocess.SubprocessError, ValueError, IndexError) as exc:
        result['aggregate_error'] = f'{type(exc).__name__}: {exc}'[:300]
    return result


def containment_evidence():
    """Construct the runtime's own scope backend; its preflight is the effective-limit evidence."""
    from containment import Resources, ScopeBackend
    try:
        return ScopeBackend(Resources(tasks=8, memory_bytes=64 * 1024 ** 2, cpu_percent=20)).provenance
    except (RuntimeError, OSError) as exc:
        return {'available': False, 'reason': str(exc)[:300]}


def safe_evaluate(name):
    """A candidate that hangs or crashes is a measured result, not a harness failure."""
    try:
        return evaluate(name)
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as exc:
        return {'candidate': name, 'available': False, 'reason': f'{type(exc).__name__}: {exc}'[:300]}


def main():
    if sys.argv[1:2] == ['--probe']:
        probe(sys.argv[2], int(sys.argv[3]), sys.argv[4])
        return
    if sys.argv[1:2] == ['--count-children']:
        count_children()
        return
    report = {'host_uid': os.getuid(), 'python': sys.version.split()[0], 'cgroups': cgroups(),
              'containment': containment_evidence(),
              'results': [safe_evaluate(name) for name in CANDIDATES]}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
