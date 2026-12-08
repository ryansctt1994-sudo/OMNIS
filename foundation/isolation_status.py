"""Report WEAVER isolation and containment acceptance separately from the regression result.

A skipped security acceptance test is not a verified property. This runs the acceptance
suites and states, for each property, how many tests executed, passed, failed and were
skipped, and whether it was validated on this host. The properties are kept distinct:
namespace isolation (test_isolation), aggregate resource containment (test_containment
ScopeTests) and combined containment (test_containment CombinedTests).

    python foundation/isolation_status.py            # exit 1 only on failure or error
    python foundation/isolation_status.py --require  # also exit 1 if anything skipped
"""
import os
from pathlib import Path
import sys
import unittest


GROUPS = (
    ('Namespace isolation (bubblewrap)', 'test_isolation'),
    ('Aggregate resource containment (systemd scope)', 'test_containment_oracle', 'test_containment.PortableTests', 'test_containment.ScopeTests'),
    ('Combined containment (bubblewrap + scope, one host)', 'test_containment.CombinedTests'),
)


def run(names):
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
    with open(os.devnull, 'w') as sink:
        return unittest.TextTestRunner(stream=sink, verbosity=0).run(suite)


def main():
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    lines, broken_total, skipped_total = ['### WEAVER isolation and containment acceptance', ''], 0, 0
    failures = []
    for title, *names in GROUPS:
        result = run(names)
        skipped = [(test.id().split('.', 1)[1], reason) for test, reason in result.skipped]
        broken = len(result.failures) + len(result.errors)
        executed = result.testsRun - len(skipped)
        validated = not skipped and not broken
        lines += [f'**{title}**: {result.testsRun} tests; executed {executed}; passed {executed - broken}; '
                  f'failed {broken}; skipped {len(skipped)}. Validated on this host: **{"yes" if validated else "NO"}**']
        reasons = sorted({reason for _, reason in skipped})
        lines += [f'  - {len(skipped)} skipped: {reason}' for reason in reasons]
        broken_total += broken
        skipped_total += len(skipped)
        failures += result.failures + result.errors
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
    for test, trace in failures:
        print(f'\nFAILED {test.id()}\n{trace}', file=sys.stderr)
    return 1 if broken_total or (skipped_total and '--require' in sys.argv[1:]) else 0


if __name__ == '__main__':
    sys.exit(main())
