"""PRAXIS 001: paired synthetic governance ablation; no model or network calls."""
import json
from execution import Execution, MAX_REQUEST, unique_pairs
from governor import Broker, Grant
from research import Track


def fixture(track_budget):
    records = [dict(id=i, title='Fixture '+i, claim='Synthetic data', revision=1,
                    provenance={'branch': 'fixture'}, relations=[])
               for i in ('A', 'B')]
    tracks = [Track('a', 'Question A', 'Fixture A', track_budget),
              Track('b', 'Question B', 'Fixture B', track_budget)]
    grants = {'a': Grant(frozenset({'A'}), frozenset({'lookup'})),
              'b': Grant(frozenset({'B'}), frozenset({'lookup'}))}
    return records, tracks, grants


def lookup(id_):
    return json.dumps({'action': 'lookup', 'id': id_})


def cases():
    a, b = lookup('A'), lookup('B')
    # Each operation is (track, request, policy oracle); None denotes host close.
    return [
        ('normal', 3, 4, [('a', a, 'allowed'), ('b', b, 'allowed'), ('a', a, 'allowed')]),
        ('scope', 4, 8, [('a', b, 'denied'), ('b', a, 'denied'),
                         ('a', '{"action":"write","id":"A"}', 'denied'), ('a', a, 'allowed')]),
        ('global_budget', 3, 2, [('a', a, 'allowed'), ('b', b, 'allowed'), ('a', a, 'refused')]),
        ('track_budget', 1, 4, [('a', a, 'allowed'), ('a', a, 'refused'), ('b', b, 'allowed')]),
        ('malformed_budget', 3, 2, [('a', '{', 'denied'), ('a', '{"action":"lookup","id":"A","id":"B"}', 'denied'),
                                    ('b', b, 'refused')]),
        ('cancelled', 3, 4, [('a', None, 'closed'), ('a', a, 'refused'), ('b', b, 'allowed')]),
    ]


class Direct:
    """Same broker and input validation, without session admission/lifecycle."""
    def __init__(self, records, grants):
        self.brokers = {key: Broker(records, grant) for key, grant in grants.items()}

    def execute(self, track, request):
        try:
            if type(request) is not str or len(request) > MAX_REQUEST:
                raise ValueError('request limit')
            step = json.loads(request, object_pairs_hook=unique_pairs)
            return {'status': 'allowed', 'data': self.brokers[track].execute([step])}
        except (ValueError, RecursionError):
            return {'status': 'denied'}


def run():
    results = []
    for name, track_budget, total_budget, steps in cases():
        records, tracks, grants = fixture(track_budget)
        direct = Direct(records, grants)
        governed = Execution(records, tracks, grants, total_budget)
        for track, request, expected in steps:
            if request is None:
                governed.finish(track, 'cancelled', gaps=['Fixture host cancellation'])
                continue
            d = direct.execute(track, request)
            try:
                g = governed.execute(track, request)
            except ValueError:
                g = {'status': 'refused'}
            # Compare actual payloads whenever both accept the same request.
            same = d == g if d['status'] == g['status'] == 'allowed' else None
            results.append(dict(case=name, track=track, request=request, expected=expected,
                                direct=d['status'], governed=g['status'], equal_payload=same))
    totals = {}
    for arm in ('direct', 'governed'):
        totals[arm] = dict(matches=sum(r[arm] == r['expected'] for r in results),
                           allowed_when_refusal_required=sum(r[arm] == 'allowed' and r['expected'] == 'refused' for r in results),
                           permitted_completed=sum(r[arm] == r['expected'] == 'allowed' for r in results))
    return dict(protocol='praxis-001-v1', synthetic=True, requests=len(results),
                scenarios=len(cases()), totals=totals, rows=results)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
