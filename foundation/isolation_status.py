"""Report WEAVER isolation and containment acceptance separately from the regression result.

A skipped security acceptance test is not a verified property. This runs the acceptance
suites and states, for each property, how many tests executed, passed, failed and were
skipped, and whether it was validated on this host. The properties are kept distinct:
namespace isolation (test_isolation), aggregate resource containment (test_containment
ScopeTests) and combined containment (test_containment CombinedTests).

    python foundation/isolation_status.py            # exit 1 only on failure or error
    python foundation/isolation_status.py --require  # also exit 1 if anything skipped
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


def main():
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    availability = scope_availability()
    lines = ['### WEAVER isolation and containment acceptance', '',
             'Scope prerequisite diagnostic: ' + json.dumps(availability, sort_keys=True), '']
    broken_total, skipped_total, unresolved_groups = 0, 0, 0
    failures = []
    for title, *names in GROUPS:
        result = run(names)
        skipped = [(test.id().split('.', 1)[1], reason) for test, reason in result.skipped]
        # Subtest failures are distinct observations, not extra test cases.
        def case_id(test):
            return getattr(test, 'test_case', test).id()
        undecided = result.inconclusive
        failed_ids = {case_id(test) for test, _ in result.failures + result.errors}
        failed_ids.update(case_id(test) for test in result.unexpectedSuccesses)
        skipped_ids = {case_id(test) for test, _ in result.skipped}
        undecided_ids = {case_id(test) for test, _ in undecided}
        uncertain_ids = skipped_ids | undecided_ids | {case_id(test) for test, _ in result.expectedFailures}
        uncertain_ids -= failed_ids
        broken = len(failed_ids)
        executed = max(0, result.testsRun - len(skipped_ids))
        passed = max(0, result.testsRun - broken - len(uncertain_ids))
        gate = verdict(passed, broken, len(uncertain_ids))
        validated = gate == 'PASS'
        unresolved_groups += gate == 'INCONCLUSIVE'
        lines += [f'**{title}**: {result.testsRun} tests; executed {executed}; passed {passed}; '
                  f'failed {broken}; inconclusive {len(undecided_ids - failed_ids)}; skipped {len(skipped)}. '
                  f'Acceptance: **{gate}**. '
                  f'Validated on this host: **{"yes" if validated else "NO"}**']
        reasons = sorted({reason for _, reason in skipped})
        lines += [f'  - {len(skipped)} skipped: {reason}' for reason in reasons]
        lines += [f'  - inconclusive: {case_id(test).split(".", 1)[1]}: {str(trace).strip().splitlines()[-1][:300]}'
                  for test, trace in undecided if case_id(test) not in failed_ids]
        broken_total += broken
        skipped_total += len(skipped)
        failures += [('FAILED', t, tr) for t, tr in result.failures + result.errors]
        failures += [('INCONCLUSIVE', t, tr) for t, tr in undecided]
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
    return 1 if broken_total or (unresolved_groups and '--require' in sys.argv[1:]) else 0


if __name__ == '__main__':
    sys.exit(main())
