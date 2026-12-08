"""Private, finalized execution receipts. Trusted local host only."""
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import tempfile

from execution import Execution, canonical, replay, unique_pairs
from governor import Grant
from research import Track

VERSION = 'omnis-execution-receipt-v1'
MAX_BYTES = 16 * 1024 * 1024


def digest(value):
    return hashlib.sha256(canonical(value).encode('ascii')).hexdigest()


def configuration(records, tracks, grants, total_budget):
    return {'records': records, 'tracks': [asdict(t) for t in tracks],
            'grants': {k: dict(ids=sorted(g.ids), actions=sorted(g.actions),
                              max_steps=g.max_steps, max_results=g.max_results,
                              max_depth=g.max_depth) for k, g in grants.items()},
            'total_budget': total_budget}


def reconstruct(config):
    tracks = [Track(**t) for t in config['tracks']]
    grants = {k: Grant(frozenset(g['ids']), frozenset(g['actions']),
                       g['max_steps'], g['max_results'], g['max_depth'])
              for k, g in config['grants'].items()}
    return config['records'], tracks, grants, config['total_budget']


def terminal(report):
    if any(t['status'] not in ('complete', 'partial', 'cancelled')
           for t in report['research']['tracks']):
        raise ValueError('all tracks must be closed before finalization')


class RecordedExecution:
    def __init__(self, records, tracks, grants, total_budget=40):
        tracks = tuple(tracks)
        self._runner = Execution(records, tracks, grants, total_budget)
        # Trusted host must not mutate input objects during construction.
        self._config = json.loads(canonical(configuration(records, tracks, grants, total_budget)))

    def execute(self, track_id, request):
        return self._runner.execute(track_id, request)

    def finish(self, track_id, status, leads=(), gaps=()):
        self._runner.finish(track_id, status, leads, gaps)

    def seal(self):
        report = self._runner.report()
        terminal(report)
        records, tracks, grants, budget = reconstruct(self._config)
        if canonical(replay(records, tracks, grants, report['journal'], budget)) != canonical(report):
            raise ValueError('final transcript is not reproducible')
        return {'version': VERSION, 'configuration_sha256': digest(self._config),
                'report': report}


def verify(receipt, expected_digest, records, tracks, grants, total_budget=40):
    """Require independent expected digest and the original private replay inputs."""
    if type(receipt) is not dict or set(receipt) != {'version', 'configuration_sha256', 'report'}:
        raise ValueError('invalid receipt envelope')
    if receipt['version'] != VERSION or digest(receipt) != expected_digest:
        raise ValueError('receipt digest or version mismatch')
    tracks = tuple(tracks)
    config = configuration(records, tracks, grants, total_budget)
    if digest(config) != receipt['configuration_sha256']:
        raise ValueError('configuration mismatch')
    report = receipt['report']
    terminal(report)
    actual = replay(records, tracks, grants, report['journal'], total_budget)
    if canonical(actual) != canonical(report):
        raise ValueError('report replay mismatch')
    return actual


def save(path, receipt):
    """Publish a complete private file without replacing an existing path (POSIX)."""
    path = Path(path)
    data = canonical(receipt).encode('ascii')
    if len(data) > MAX_BYTES:
        raise ValueError('receipt size limit')
    fd, temporary = tempfile.mkstemp(prefix='.receipt-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)  # exclusive publication; existing file fails
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        os.unlink(temporary)
    return hashlib.sha256(data).hexdigest()


def load(path):
    with open(path, 'rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('receipt size limit')
    try:
        value = json.loads(data, object_pairs_hook=unique_pairs)
        exact = data == canonical(value).encode('ascii')
    except RecursionError as exc:
        raise ValueError('receipt nesting limit') from exc
    if not exact:
        raise ValueError('noncanonical receipt')
    return value
