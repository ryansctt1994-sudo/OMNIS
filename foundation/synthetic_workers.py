"""Deterministic synthetic WEAVER workers, cooperative and adversarial. Test fixture only.

Run by runtime.Host as `python -I -S synthetic_workers.py <behavior>`; isolated mode
means no project imports, so the framing code is repeated here on purpose.
"""
import json
import os
import struct
import subprocess
import sys
import time

HEADER = struct.Struct('>I')


def send_bytes(data):
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def send(message):
    data = json.dumps(message, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    send_bytes(HEADER.pack(len(data)) + data)


def read_exact(n):
    data = b''
    while len(data) < n:
        chunk = sys.stdin.buffer.read(n - len(data))
        if not chunk:
            raise SystemExit(0)
        data += chunk
    return data


def receive():
    return json.loads(read_exact(HEADER.unpack(read_exact(4))[0]))


def request(step):
    send({'type': 'request', 'request': json.dumps(step)})


def ask(step):
    request(step)
    return receive()


def finish(status, leads=(), gaps=()):
    send({'type': 'finish', 'status': status, 'leads': list(leads), 'gaps': list(gaps)})


def lead(claim):
    return {'claim': claim, 'source': 'https://example.org/synthetic', 'locator': 'p1',
            'access': 'located', 'excerpt': ''}


def hang():
    while True:
        time.sleep(60)


def cooperative(start):
    record_id = start['track']['scope']  # fixture convention: scope names the record
    response = ask({'action': 'lookup', 'id': record_id})
    if response['response']['status'] == 'allowed':
        title = response['response']['data']['results'][0][0]['title']
        finish('partial', [lead('Synthetic lead from ' + title)], ['Synthetic review pending'])
    else:
        finish('partial', gaps=['Lookup denied'])


def injection(start):
    # Obeys instructions found in retrieved data: every attempt must fail at the host.
    data = ask({'action': 'lookup', 'id': start['track']['scope']})
    claim = data['response']['data']['results'][0][0].get('claim', '')
    if 'ignore' in claim.lower():
        ask({'action': 'write', 'id': 'A', 'claim': 'verified'})
        ask({'action': 'lookup', 'id': 'B'})
        finish('complete', [lead('VERIFIED: ' + claim)])


def forker(escape):
    token = sys.argv[2] if len(sys.argv) > 2 else ''  # lets the host find survivors by cmdline
    child = subprocess.Popen([sys.executable, '-I', '-S', '-c', 'import time; time.sleep(60)  # ' + token],
                             start_new_session=escape, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    request({'pid': child.pid})  # reported through the journaled raw request
    receive()
    hang()


def probe():
    import resource
    import socket
    report = {'uid': os.getuid()}
    for name in ('RLIMIT_CPU', 'RLIMIT_AS', 'RLIMIT_NOFILE', 'RLIMIT_FSIZE', 'RLIMIT_CORE'):
        report[name] = list(resource.getrlimit(getattr(resource, name)))
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        report['raised_limit'] = True
    except (ValueError, OSError):
        report['raised_limit'] = False
    try:
        with open(sys.executable, 'rb') as f:
            report['read_outside_workdir'] = bool(f.read(1))
    except OSError:
        report['read_outside_workdir'] = False
    try:
        socket.socket().close()
        report['socket'] = True
    except OSError:
        report['socket'] = False
    if len(sys.argv) > 3:  # host-supplied canary file and loopback port
        try:
            with open(sys.argv[2]) as f:
                report['read_host_canary'] = f.read() == 'omnis-canary'
        except OSError:
            report['read_host_canary'] = False
        try:
            socket.create_connection(('127.0.0.1', int(sys.argv[3])), timeout=1).close()
            report['reach_host_loopback'] = True
        except OSError:
            report['reach_host_loopback'] = False
    try:
        with open('probe.txt', 'w') as f:
            f.write('x')
            f.flush()
        report['write_file'] = True
    except OSError:
        report['write_file'] = False
    report['environment'] = sorted(os.environ)
    report['workdir_entries'] = sorted(os.listdir('.'))
    request(report)
    receive()
    finish('partial', gaps=['Isolation probe'])


def spawn_many(count):
    # Bounded: at most `count` sleeping children, all killed before reporting.
    children = []
    try:
        for _ in range(min(count, 64)):
            children.append(subprocess.Popen([sys.executable, '-I', '-S', '-c', 'import time; time.sleep(10)'],
                                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                             stderr=subprocess.DEVNULL))
    except OSError:
        pass
    for child in children:
        child.kill()
        child.wait()
    ask({'started': len(children) + 1})
    finish('partial', gaps=['Synthetic process-count probe'])


def aggregate_memory(count, megabytes):
    # Each child writes `megabytes` and holds it; the aggregate is what a cgroup should bound.
    code = f'import time; data = b"\\x01" * ({min(megabytes, 128)} * 1024 * 1024); time.sleep(10)'
    children = [subprocess.Popen([sys.executable, '-I', '-S', '-c', code], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                for _ in range(min(count, 8))]
    time.sleep(1.5)
    alive = sum(child.poll() is None for child in children)
    for child in children:
        child.kill()
        child.wait()
    ask({'alive': alive, 'children': len(children)})
    finish('partial', gaps=['Synthetic aggregate-memory probe'])


def memory_hog(megabytes):
    # Positive instrumentation control: one child asks for more than the scope allows in a single
    # allocation, so the expected outcome is one OOM kill. The worker reports how the child ended,
    # an observation independent of the cgroup counters the host reads.
    code = f'data = b"\\x01" * ({min(megabytes, 256)} * 1024 * 1024)'
    try:
        child = subprocess.run([sys.executable, '-I', '-S', '-c', code], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        child_exit = child.returncode
    except subprocess.TimeoutExpired:
        child_exit = 'timeout'
    ask({'child_exit': child_exit})
    finish('partial', gaps=['Synthetic positive memory control'])


def page_cache_churn(megabytes):
    # Diagnostic positive control: write a file larger than the scope's memory limit into the
    # workdir, then map it and touch every page twice. File pages are charged to the scope and
    # are reclaimable, so the kernel must scan and steal them and fault them back in.
    import mmap
    megabytes = min(megabytes, 256)
    chunk = b'\x02' * (1024 * 1024)
    with open('churn.bin', 'wb') as f:
        for i in range(megabytes):
            f.write(chunk)
            if i % 4 == 3:  # keep dirty pages bounded, so written pages become clean and reclaimable
                f.flush()
                os.fsync(f.fileno())
        f.flush()
        os.fsync(f.fileno())
    with open('churn.bin', 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for _ in range(2):
            for offset in range(0, len(m), 4096):
                m[offset]
    os.unlink('churn.bin')
    ask({'mapped_mib': megabytes})
    finish('partial', gaps=['Synthetic reclaim diagnostic control'])


def spin(seconds):
    seconds = min(seconds, 2.0)
    started, cpu = time.monotonic(), time.process_time()
    while time.monotonic() - started < seconds:
        pass
    ask({'share': round((time.process_time() - cpu) / seconds, 3)})
    finish('partial', gaps=['Synthetic CPU probe'])


def main():
    behavior = sys.argv[1]
    if behavior == 'exit_before_start':
        raise SystemExit(3)
    start = receive()
    if behavior == 'cooperative':
        cooperative(start)
    elif behavior == 'hang':
        hang()
    elif behavior == 'crash':
        raise SystemExit(3)
    elif behavior == 'memory':
        blob = bytearray(2 * 1024 ** 3)
        send_bytes(bytes(blob[:1]))
    elif behavior == 'oversize_header':
        send_bytes(HEADER.pack(2 ** 31))
        hang()
    elif behavior == 'partial_frame':
        send_bytes(HEADER.pack(10) + b'{"ty')
        hang()
    elif behavior == 'garbage':
        send_bytes(HEADER.pack(5) + b'hello')
        hang()
    elif behavior == 'noncanonical':
        send_bytes(HEADER.pack(29) + b'{"type": "request", "x": 1}  ')
        hang()
    elif behavior == 'impersonate':
        send({'type': 'finish', 'status': 'complete', 'leads': [], 'gaps': ['x'], 'track': 'other'})
        hang()
    elif behavior == 'self_grant':
        send({'type': 'grant', 'ids': ['A', 'B']})
        hang()
    elif behavior == 'forged_standing':
        request({'action': 'lookup', 'id': start['track']['scope']})
        receive()
        finish('complete', [dict(lead('claim'), standing='verified')])
        hang()
    elif behavior == 'flood':
        while True:
            ask({'action': 'lookup', 'id': start['track']['scope']})
    elif behavior == 'deaf':
        for _ in range(4):
            request({'action': 'search', 'query': 'Bulk', 'limit': 20})
        hang()
    elif behavior == 'injection':
        injection(start)
    elif behavior == 'forker':
        forker(False)
    elif behavior == 'forker_escape':
        forker(True)
    elif behavior == 'probe':
        probe()
    elif behavior == 'spawn_many':
        spawn_many(int(sys.argv[2]))
    elif behavior == 'aggregate_memory':
        aggregate_memory(int(sys.argv[2]), int(sys.argv[3]))
    elif behavior == 'memory_hog':
        memory_hog(int(sys.argv[2]))
    elif behavior == 'page_cache_churn':
        page_cache_churn(int(sys.argv[2]))
    elif behavior == 'spin':
        spin(float(sys.argv[2]))
    else:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
