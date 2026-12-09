"""Host-side assessment of synthetic aggregate-memory acceptance runs.

Three verdicts are kept distinct: PASS, FAIL (a valid measurement contradicts an acceptance
criterion) and INCONCLUSIVE (evidence missing, malformed, ambiguous, unbound to one scope,
invalidated by a failed instrumentation control, or a reporter that did not finish).
"""

COUNTERS = ('memory.peak', 'memory.events.max', 'memory.events.oom',
            'memory.events.oom_kill')
IDENTITY = 'scope.inode'
DIAGNOSTICS = ('memory.stat.workingset_refault_file', 'memory.stat.workingset_refault_anon',
               'memory.stat.pgmajfault', 'memory.stat.pgscan', 'memory.stat.pgsteal',
               'memory.pressure.some_total_usec', 'memory.pressure.full_total_usec')
VERDICTS = ('PASS', 'FAIL', 'INCONCLUSIVE')


class Inconclusive(AssertionError):
    """Raised by acceptance tests when the evidence cannot decide. Reported apart from failures."""


def _diagnostics(before, after):
    """Deltas of reclaim/pressure counters present in both samples. Informational only."""
    return {k: after[k] - before[k] for k in DIAGNOSTICS
            if type(before.get(k)) is int and type(after.get(k)) is int}


def assess(before, after, limit, outcome, cleanup, *, over_limit):
    """Return distinct enforcement evidence, reporter liveness and acceptance.

    A completed run is necessary but insufficient. Missing evidence and a
    deadline never pass. Both samples must be bound to the same scope.
    """
    liveness = ('finished' if outcome == 'finished' else
                'timeout' if outcome == 'deadline_exceeded' else 'failed')
    result = {'enforcement': 'inconclusive', 'liveness': liveness,
              'acceptance': 'inconclusive', 'reason': '', 'deltas': {}, 'diagnostics': {}}
    if (type(limit) is not int or limit <= 0 or type(over_limit) is not bool
            or not all(type(sample) is dict for sample in (before, after))
            or any(type(sample.get(k)) is not int or sample[k] < 0
                   for sample in (before, after) for k in COUNTERS)):
        return dict(result, reason='required counters missing or invalid')
    if type(before.get(IDENTITY)) is not int or before[IDENTITY] != after.get(IDENTITY):
        return dict(result, reason='samples not bound to one scope (identity missing or different)')
    deltas = {k: after[k] - before[k] for k in COUNTERS}
    result['deltas'] = deltas
    result['diagnostics'] = _diagnostics(before, after)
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


def control_observed(assessment, reported):
    """The positive instrumentation control: a known OOM kill must be seen through two independent
    channels, the cgroup counters (assessment) and the worker's own report that its child died by
    SIGKILL (reported, the child's return code). Anything else invalidates the run's evidence."""
    return (type(assessment) is dict and assessment.get('acceptance') == 'passed'
            and assessment.get('enforcement') == 'observed'
            and type(reported) is dict and reported.get('child_exit') == -9)


def qualify(negative, positive, positive_reported, stimulus):
    """One verdict for a negative control, positive instrumentation control and over-limit stimulus.

    INCONCLUSIVE if the positive control is not observed (the collector is not shown to work), or if
    any case is inconclusive; FAIL if a valid case contradicts its criterion; otherwise PASS."""
    cases = {'negative_control': negative, 'stimulus': stimulus}
    if any(type(c) is not dict or c.get('acceptance') not in ('passed', 'failed', 'inconclusive')
           for c in (negative, positive, stimulus)):
        return 'INCONCLUSIVE', 'malformed assessment'
    if not control_observed(positive, positive_reported):
        return 'INCONCLUSIVE', 'positive instrumentation control not observed; evidence invalid'
    failed = sorted(k for k, c in cases.items() if c['acceptance'] == 'failed')
    if failed:
        return 'FAIL', 'criterion contradicted: ' + ', '.join(failed)
    unresolved = sorted(k for k, c in cases.items() if c['acceptance'] == 'inconclusive')
    if unresolved:
        return 'INCONCLUSIVE', '; '.join(f"{k}: {cases[k]['reason']}" for k in unresolved)
    return 'PASS', 'controls valid; stimulus enforced and reporter finished'
