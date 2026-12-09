"""Host-side assessment of synthetic aggregate-memory acceptance runs.

Three verdicts are kept distinct: PASS, FAIL (a valid measurement contradicts an acceptance
criterion) and INCONCLUSIVE (evidence missing, malformed, ambiguous, unbound to one scope,
invalidated by a failed instrumentation control, or a reporter that did not finish).
Enforcement, liveness and cleanup are reported separately before they are combined.
"""
import json

COUNTERS = ('memory.peak', 'memory.events.max', 'memory.events.oom',
            'memory.events.oom_kill')
IDENTITY = 'scope.inode'
DIAGNOSTICS = ('memory.stat.workingset_refault_file', 'memory.stat.workingset_refault_anon',
               'memory.stat.pgmajfault', 'memory.stat.pgscan', 'memory.stat.pgsteal',
               'memory.pressure.some_total_usec', 'memory.pressure.full_total_usec')
VERDICTS = ('PASS', 'FAIL', 'INCONCLUSIVE')
SIGKILL_EXIT = -9  # subprocess returncode of a child killed by SIGKILL


class Inconclusive(AssertionError):
    """Raised by acceptance tests when the evidence cannot decide. Reported apart from failures."""


def _int(value):
    return type(value) is int  # bool and float are not accepted


def _unique(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate key')
    return dict(pairs)


def _diagnostics(before, after):
    """Deltas of reclaim/pressure counters present in both samples. Observational only."""
    return {k: after[k] - before[k] for k in DIAGNOSTICS if _int(before.get(k)) and _int(after.get(k))}


def worker_reports(journal, track):
    """The worker's raw requests for one track, taken only from journal entries of kind 'operation'
    (the journal also holds 'close' entries, which carry no request). Returns (reports, problem):
    any operation entry without a JSON-object request makes the whole extraction unusable."""
    if type(journal) is not list:
        return None, 'journal missing or malformed'
    reports = []
    for entry in journal:
        if type(entry) is not dict or entry.get('track') != track or entry.get('kind') != 'operation':
            continue
        raw = entry.get('request')
        if type(raw) is not str:
            return None, 'operation entry without a request'
        try:
            value = json.loads(raw, object_pairs_hook=_unique)
        except (ValueError, RecursionError):
            return None, 'worker request is not valid JSON'
        reports.append(value)
    return reports, None


def positive_report(journal, track):
    """Exactly one report of exactly {'child_exit': <int or "timeout">}; otherwise (None, problem)."""
    reports, problem = worker_reports(journal, track)
    if problem:
        return None, problem
    if len(reports) != 1:
        return None, f'expected exactly one positive-control report, found {len(reports)}'
    report = reports[0]
    if (type(report) is not dict or set(report) != {'child_exit'}
            or not (_int(report['child_exit']) or report['child_exit'] == 'timeout')):
        return None, 'positive-control report malformed'
    return report, None


def assess(before, after, limit, outcome, cleanup, *, over_limit):
    """Return separate enforcement, liveness and cleanup findings, and their combined acceptance.

    A completed run is necessary but insufficient. Missing evidence and a deadline never pass.
    Both samples must be bound to the same scope."""
    liveness = ('finished' if outcome == 'finished' else
                'timeout' if outcome == 'deadline_exceeded' else 'failed')
    cleaned = ('confirmed' if type(cleanup) is dict and cleanup.get('unit_gone') is True else 'not_confirmed')
    result = {'enforcement': 'inconclusive', 'liveness': liveness, 'cleanup': cleaned,
              'acceptance': 'inconclusive', 'reason': '', 'deltas': {}, 'diagnostics': {}}
    if (not _int(limit) or limit <= 0 or type(over_limit) is not bool
            or not all(type(sample) is dict for sample in (before, after))
            or any(not _int(sample.get(k)) or sample[k] < 0 for sample in (before, after) for k in COUNTERS)):
        return dict(result, reason='required counters missing or invalid')
    if not _int(before.get(IDENTITY)) or not _int(after.get(IDENTITY)) or before[IDENTITY] != after[IDENTITY]:
        return dict(result, reason='samples not bound to one scope (identity missing, mistyped or different)')
    deltas = {k: after[k] - before[k] for k in COUNTERS}
    result['deltas'] = deltas
    result['diagnostics'] = _diagnostics(before, after)
    if any(v < 0 for v in deltas.values()):
        return dict(result, reason='counter regression or scope identity lost')
    if any(before[k] != 0 for k in COUNTERS[1:]):
        return dict(result, reason='fresh-scope event baseline not zero')
    events = [deltas[k] for k in COUNTERS[1:]]
    observed = all(v > 0 for v in events) if over_limit else all(v == 0 for v in events)
    result['enforcement'] = 'observed' if observed else 'not_observed'
    if cleaned != 'confirmed':
        return dict(result, reason='scope cleanup not confirmed')
    if after['memory.peak'] <= 0 or after['memory.peak'] > limit:
        return dict(result, reason='peak outside conservative acceptance range')
    if not observed:
        return dict(result, acceptance='failed' if liveness == 'finished' else 'inconclusive',
                    reason='expected event pattern absent')
    if liveness != 'finished':
        return dict(result, reason='reporter did not finish; enforcement evidence retained')
    return dict(result, acceptance='passed', reason='expected counters, completed reporter, confirmed cleanup')


def control_observed(assessment, reported):
    """The positive instrumentation control: a known OOM kill must be seen through two channels,
    the cgroup counters (assessment) and the worker's report that its child ended by SIGKILL.

    The channels are separate observations, not separate trust domains: both depend on the same
    kernel and host, and the worker's report is worker output, trusted here only because the
    workload is a synthetic fixture. Anything else invalidates the run's evidence."""
    return (type(assessment) is dict and assessment.get('acceptance') == 'passed'
            and assessment.get('enforcement') == 'observed'
            and type(reported) is dict and set(reported) == {'child_exit'}
            and _int(reported['child_exit']) and reported['child_exit'] == SIGKILL_EXIT)


def qualify(negative, positive, positive_reported, stimulus):
    """One verdict for a negative control, positive instrumentation control and over-limit stimulus.

    INCONCLUSIVE if any assessment is malformed, if the positive control is not observed (the
    collector is not shown to work) or if any case is inconclusive; FAIL if a valid case contradicts
    its criterion; otherwise PASS."""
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
    return 'PASS', 'controls valid; stimulus enforced, reporter finished, cleanup confirmed'


RECLAIM_CONTROL = ('memory.stat.pgscan', 'memory.stat.pgsteal', 'memory.stat.pgmajfault')


def diagnostic_control(before, after, outcome, cleanup, reported, expected_mib):
    """Positive control for the reclaim diagnostics: (verdict, reason, deltas).

    A worker maps a file larger than the scope's memory limit, so the kernel must reclaim
    file pages in the scope and fault them back in. PASS needs non-zero scan, steal and
    major-fault deltas within one bound scope, no OOM kill, a finished reporter that reports
    exactly {'mapped_mib': expected_mib}, and confirmed cleanup. Refault counters are recorded
    but not required: whether a refault is counted depends on the kernel's workingset window.
    Missing or unbound evidence is INCONCLUSIVE; present but zero reclaim counters are FAIL,
    because then the collector is not shown to see reclaim."""
    if not (type(before) is dict and type(after) is dict):
        return 'INCONCLUSIVE', 'samples missing', {}
    if not _int(before.get(IDENTITY)) or not _int(after.get(IDENTITY)) or before[IDENTITY] != after[IDENTITY]:
        return 'INCONCLUSIVE', 'samples not bound to one scope', {}
    keys = RECLAIM_CONTROL + ('memory.events.oom_kill',) + DIAGNOSTICS
    if any(not _int(sample.get(k)) or sample[k] < 0 for sample in (before, after) for k in keys):
        return 'INCONCLUSIVE', 'diagnostic counters missing or invalid on this kernel', {}
    deltas = {k: after[k] - before[k] for k in keys}
    if any(v < 0 for v in deltas.values()):
        return 'INCONCLUSIVE', 'counter regression', deltas
    if outcome != 'finished' or reported != [{'mapped_mib': expected_mib}]:
        return 'INCONCLUSIVE', 'worker did not finish with an exact report', deltas
    if not (type(cleanup) is dict and cleanup.get('unit_gone') is True):
        return 'INCONCLUSIVE', 'scope cleanup not confirmed', deltas
    if deltas['memory.events.oom_kill'] != 0:
        return 'INCONCLUSIVE', 'a process was OOM-killed; reclaimable file pages were expected', deltas
    zero = [k for k in RECLAIM_CONTROL if deltas[k] == 0]
    if zero:
        return 'FAIL', 'reclaim not seen by the collector: ' + ', '.join(zero), deltas
    return 'PASS', 'scan, steal and major faults observed', deltas
