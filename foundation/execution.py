"""Host-owned WEAVER-to-GUARDIAN bridge. No worker runtime or network access."""
from copy import deepcopy
from dataclasses import asdict
import json
from threading import Lock
from governor import Broker, Denied, Grant
from research import Lead, Session

MAX_REQUEST = 4096  # Unicode characters, not transport bytes
MAX_SNAPSHOT = 1_000_000  # serialized characters of trusted records


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


class Execution:
    def __init__(self, records, tracks, grants, total_budget=40):
        tracks = tuple(tracks)
        self._session = Session(tracks, total_budget)
        if set(grants) != {t.id for t in tracks} or any(type(g) is not Grant for g in grants.values()):
            raise ValueError('trusted grant required for each track')
        if type(records) not in (list, tuple) or len(records) > 1000:
            raise ValueError('snapshot record limit')
        encoded = canonical(records)
        if len(encoded) > MAX_SNAPSHOT:
            raise ValueError('snapshot size limit')
        snapshot = json.loads(encoded)
        self._brokers = {t.id: Broker(snapshot, grants[t.id]) for t in tracks}
        self._lock = Lock()
        self._journal = []

    def execute(self, track_id, request):
        """Host supplies track identity, not an identity claimed by a worker."""
        with self._lock:
            self._session.charge(track_id)
            raw = request if type(request) is str and len(request) <= MAX_REQUEST else None
            try:
                if raw is None:
                    raise ValueError('request limit')
                step = json.loads(raw, object_pairs_hook=unique_pairs)
                # Exactly one GUARDIAN action for each charged operation.
                result = self._brokers[track_id].execute([step])
                response = {'status': 'allowed', 'data': result}
            except (Denied, ValueError, RecursionError):
                response = {'status': 'denied'}
            self._journal.append({'kind': 'operation', 'track': track_id,
                                  'request': raw, 'response': response})
            return deepcopy(response)

    def finish(self, track_id, status, leads=(), gaps=()):
        with self._lock:
            leads, gaps = tuple(leads), tuple(gaps)
            self._session.close(track_id, status, leads, gaps)
            self._journal.append({'kind': 'close', 'track': track_id, 'status': status,
                                  'leads': [asdict(x) for x in leads], 'gaps': list(gaps)})

    def report(self):
        with self._lock:
            return {'research': self._session.report(), 'journal': deepcopy(self._journal)}


def replay(records, tracks, grants, journal, total_budget=40):
    """Replay a bounded, trusted-host transcript against the same snapshot/policy."""
    if type(journal) is not list or len(journal) > 65:
        raise ValueError('invalid transcript size')
    runner = Execution(records, tracks, grants, total_budget)
    for event in journal:
        if event['kind'] == 'operation':
            runner.execute(event['track'], event['request'])
        elif event['kind'] == 'close':
            runner.finish(event['track'], event['status'],
                          [Lead(**x) for x in event['leads']], event['gaps'])
        else:
            raise ValueError('invalid transcript event')
        if canonical(runner._journal[-1]) != canonical(event):
            raise ValueError('transcript mismatch')
    return runner.report()
