"""OMNIS 004-A: bounded, read-only research query broker. No model or network calls."""
from collections import deque
from dataclasses import dataclass
import hashlib
import json

POLICY = 'read-only-v1'
ACTIONS = frozenset({'lookup', 'search', 'walk'})
EDGES = frozenset({'depends_on', 'derived_from', 'related', 'extends', 'symbolic', 'analogy', 'compares', 'proposed_application', 'proposed_test_of', 'proposed_application_of', 'proposed_method_for'})


@dataclass(frozen=True)
class Grant:
    # Trusted host constructs this; never deserialize it from a model request.
    ids: frozenset
    actions: frozenset = ACTIONS
    max_steps: int = 4
    max_results: int = 20
    max_depth: int = 3

    def __post_init__(self):
        if not isinstance(self.ids, frozenset) or not all(isinstance(i, str) for i in self.ids):
            raise ValueError('explicit immutable ID allowlist required')
        if not isinstance(self.actions, frozenset) or not self.actions <= ACTIONS:
            raise ValueError('invalid actions')
        for n, maximum in ((self.max_steps, 8), (self.max_results, 100), (self.max_depth, 5)):
            if type(n) is not int or not 1 <= n <= maximum:
                raise ValueError('invalid grant budget')


class Denied(ValueError):
    pass


class Broker:
    def __init__(self, records, grant):
        if not isinstance(grant, Grant):
            raise TypeError('trusted Grant required')
        self._grant = grant
        self._nodes = {}
        self._edges = {}
        self._audit = []
        for r in records:
            if r['id'] not in grant.ids:
                continue
            i = r['id']
            if i in self._nodes:
                raise ValueError('duplicate snapshot ID')
            # Explicit projection: no raw payloads, credentials or arbitrary extra fields.
            self._nodes[i] = {k: r[k] for k in ('id', 'title', 'revision', 'claim', 'standing', 'status') if k in r}
            self._nodes[i]['branch'] = r['provenance']['branch']
            self._edges[i] = [(e['target'], e['type']) for e in r.get('relations', []) if e['target'] in grant.ids and e['type'] in EDGES]
        # Freeze a JSON data snapshot, not references to the original records.
        self._nodes = json.loads(json.dumps(self._nodes, allow_nan=False))

    def _validate(self, steps):
        g = self._grant
        if not isinstance(steps, list) or not 1 <= len(steps) <= g.max_steps:
            raise Denied('step budget or malformed plan')
        total = 0
        for s in steps:
            if not isinstance(s, dict) or not isinstance(s.get('action'), str) or s['action'] not in g.actions:
                raise Denied('unapproved action')
            a = s['action']
            keys = {'action', 'id'} if a == 'lookup' else {'action', 'query', 'limit'} if a == 'search' else {'action', 'id', 'depth', 'limit', 'types'}
            if set(s) != keys:
                raise Denied('unexpected or missing arguments')
            if a != 'search' and (not isinstance(s['id'], str) or s['id'] not in self._nodes):
                raise Denied('unavailable record')
            if a == 'search' and (not isinstance(s['query'], str) or not 1 <= len(s['query'].strip()) <= 200):
                raise Denied('invalid query')
            limit = 1 if a == 'lookup' else s['limit']
            if type(limit) is not int or not 1 <= limit <= g.max_results:
                raise Denied('invalid result limit')
            total += limit
            if a == 'walk':
                if type(s['depth']) is not int or not 1 <= s['depth'] <= g.max_depth:
                    raise Denied('invalid depth')
                if not isinstance(s['types'], list) or not s['types'] or any(not isinstance(t, str) or t not in EDGES for t in s['types']):
                    raise Denied('invalid edge types')
        if total > g.max_results:
            raise Denied('aggregate result budget exceeded')

    def _run(self, s):
        if s['action'] == 'lookup':
            return [self._nodes[s['id']]]
        if s['action'] == 'search':
            q = s['query'].strip().casefold()
            return [r for _, r in sorted(self._nodes.items()) if q in (r['title'] + ' ' + str(r.get('claim', ''))).casefold()][:s['limit']]
        root = s['id']
        queue, seen, rows = deque([(root, 0, [])]), {root}, []
        while queue and len(rows) < s['limit']:
            node, depth, path = queue.popleft()
            if depth:
                rows.append({'record': self._nodes[node], 'path': path})
            if depth < s['depth']:
                for target, kind in sorted(self._edges[node]):
                    if kind in s['types'] and target in self._nodes and target not in seen:
                        seen.add(target)
                        queue.append((target, depth + 1, path + [{'source': node, 'target': target, 'type': kind}]))
        return rows

    def execute(self, plan):
        # The transport must impose its own request byte limit before JSON parsing.
        try:
            self._validate(plan)
        except Denied as exc:
            self._audit.append({'policy': POLICY, 'decision': 'denied', 'reason': str(exc)})
            raise
        outputs = [self._run(step) for step in plan]
        digest = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self._audit.append({'policy': POLICY, 'decision': 'allowed', 'plan_sha256': digest, 'steps': len(plan), 'results': sum(map(len, outputs))})
        return json.loads(json.dumps({'policy': POLICY, 'results': outputs}))

    def audit(self):
        return json.loads(json.dumps(self._audit))
