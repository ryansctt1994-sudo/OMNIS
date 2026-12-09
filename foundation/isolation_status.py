"""Report WEAVER isolation and containment acceptance separately from the regression result.

A skipped security acceptance test is not a verified property. This runs the acceptance
suites and states, for each property, how many tests executed, passed, failed and were
skipped, and whether it was validated on this host. The properties are kept distinct:
namespace isolation (test_isolation), aggregate resource containment (test_containment
ScopeTests) and combined containment (test_containment CombinedTests).

    python foundation/isolation_status.py            # exit 1 on failure, error, or an executed test inconclusive
    python foundation/isolation_status.py --require  # also exit 1 if any group is not validated (skips)
"""
import json
import os
from pathlib import Path
import sys
import unittest

from acceptance_gate import AcceptanceResult, scope_availability, verdict


GROUPS = (
    ('Namespace isolation (bubblewrap)', 'test_isolation'),
    ('Aggregate resource containment (systemd scope)', 'test_acceptance_gate', 'test_containment_oracle', 'test_containment.PortableTests', 'test_containment.ScopeTests'),
    ('Combined containment (bubblewrap + scope, one host)', 'test_containment.CombinedTests'),
)


def run(names):
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
    with open(os.devnull, 'w') as sink:
        return unittest.TextTestRunner(stream=sink, verbosity=0, resultclass=AcceptanceResult).run(suite)


def case_id(test):
    """Subtest failures are distinct observations, not extra test cases."""
    return getattr(test, 'test_case', test).id()


def tally(result):
    """Per-group arithmetic from an AcceptanceResult (or any object with its attributes).

    A test case counts once: failed if any of its observations failed or errored (or it
    unexpectedly succeeded); otherwise uncertain if it was skipped, inconclusive or an expected
    failure; otherwise passed. Executed = run minus skipped.
    """
    failed_ids = {case_id(t) for t, _ in result.failures + result.errors}
    failed_ids.update(case_id(t) for t in result.unexpectedSuccesses)
    skipped_ids = {case_id(t) for t, _ in result.skipped}
    undecided_ids = {case_id(t) for t, _ in result.inconclusive} - failed_ids
    uncertain = (skipped_ids | undecided_ids | {case_id(t) for t, _ in result.expectedFailures}) - failed_ids
    # Clamped, as before: a class- or module-level error is recorded under an id that is not a
    # counted test, so failed ids can exceed the cases actually run. It still counts as failed.
    passed = max(0, result.testsRun - len(failed_ids) - len(uncertain))
    reasons = {}
    for _, reason in result.skipped:
        reasons[reason] = reasons.get(reason, 0) + 1
    cases = []
    for test, trace in result.inconclusive:
        if case_id(test) in undecided_ids:
            cases.append((case_id(test).split('.', 1)[1], str(trace).strip().splitlines()[-1][:300]))
    return {'tests': result.testsRun, 'executed': max(0, result.testsRun - len(skipped_ids)), 'passed': passed,
            'failed': len(failed_ids), 'inconclusive': len(undecided_ids), 'skipped': len(skipped_ids),
            'gate': verdict(passed, len(failed_ids), len(uncertain)),
            'skip_reasons': sorted(reasons.items()), 'inconclusive_cases': cases}


def exit_status(groups, require):
    """1 on any failure, or any EXECUTED test that was inconclusive; with require, also 1 on any
    group not validated (skips included). An inconclusive executed test is never a green step:
    the regression suite already fails on it, and the report must not be greener than the suite."""
    if any(g['failed'] or g['inconclusive'] for g in groups):
        return 1
    if require and any(g['gate'] != 'PASS' for g in groups):
        return 1
    return 0


def main():
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    availability = scope_availability()
    lines = ['### WEAVER isolation and containment acceptance', '',
             'Scope prerequisite diagnostic: ' + json.dumps(availability, sort_keys=True), '']
    groups = []
    failures = []
    for title, *names in GROUPS:
        result = run(names)
        group = tally(result)
        groups.append(group)
        gate = group['gate']
        lines += [f'**{title}**: {group["tests"]} tests; executed {group["executed"]}; passed {group["passed"]}; '
                  f'failed {group["failed"]}; inconclusive {group["inconclusive"]}; skipped {group["skipped"]}. '
                  f'Acceptance: **{gate}**. '
                  f'Validated on this host: **{"yes" if gate == "PASS" else "NO"}**']
        lines += [f'  - {n} skipped: {reason}' for reason, n in group['skip_reasons']]
        lines += [f'  - inconclusive: {test}: {why}' for test, why in group['inconclusive_cases']]
        failures += [('FAILED', t, tr) for t, tr in result.failures + result.errors]
        failures += [('INCONCLUSIVE', t, tr) for t, tr in result.inconclusive]
    skipped_total = sum(g['skipped'] for g in groups)
    if skipped_total:
        lines.append('')
        lines.append('Skipped acceptance tests are not verified security properties.')
    text = '\n'.join(lines)
    print(text)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a') as f:
            f.write(text + '\n')
    if skipped_total and os.environ.get('GITHUB_ACTIONS'):
        print(f'::warning title=Containment not fully validated::{skipped_total} acceptance tests skipped '
              'on this host; the regression result does not demonstrate the skipped properties.')
    for label, test, trace in failures:
        print(f'\n{label} {test.id()}\n{trace}', file=sys.stderr)
    return exit_status(groups, '--require' in sys.argv[1:])


if __name__ == '__main__':
    sys.exit(main())
