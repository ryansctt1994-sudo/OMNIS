"""Host-side assessment of one synthetic aggregate-memory acceptance run."""

COUNTERS = ('memory.peak', 'memory.events.max', 'memory.events.oom',
            'memory.events.oom_kill')


def assess(before, after, limit, outcome, cleanup, *, over_limit):
    """Return distinct enforcement evidence, reporter liveness and acceptance.

    A completed run is necessary but insufficient. Missing evidence and a
    deadline never pass. A fresh, verified scope is required by the caller.
    """
    liveness = ('finished' if outcome == 'finished' else
                'timeout' if outcome == 'deadline_exceeded' else 'failed')
    result = {'enforcement': 'inconclusive', 'liveness': liveness,
              'acceptance': 'inconclusive', 'reason': '', 'deltas': {}}
    if (type(limit) is not int or limit <= 0 or type(over_limit) is not bool
            or not all(type(sample) is dict for sample in (before, after))
            or any(type(sample.get(k)) is not int or sample[k] < 0
                   for sample in (before, after) for k in COUNTERS)):
        return dict(result, reason='required counters missing or invalid')
    deltas = {k: after[k] - before[k] for k in COUNTERS}
    result['deltas'] = deltas
    if any(v < 0 for v in deltas.values()):
        return dict(result, reason='counter regression or scope identity lost')
    if any(before[k] != 0 for k in COUNTERS[1:]):
        return dict(result, reason='fresh-scope event baseline not zero')
    if type(cleanup) is not dict or cleanup.get('unit_gone') is not True:
        return dict(result, reason='scope cleanup not confirmed')
    if after['memory.peak'] <= 0 or after['memory.peak'] > limit:
        return dict(result, reason='peak outside conservative acceptance range')
    events = [deltas[k] for k in COUNTERS[1:]]
    observed = all(v > 0 for v in events) if over_limit else all(v == 0 for v in events)
    if not observed:
        return dict(result, enforcement='not_observed',
                    acceptance='failed' if liveness == 'finished' else 'inconclusive',
                    reason='expected event pattern absent')
    result['enforcement'] = 'observed'
    if liveness != 'finished':
        return dict(result, reason='reporter did not finish; enforcement evidence retained')
    return dict(result, acceptance='passed', reason='expected counters and completed reporter')
