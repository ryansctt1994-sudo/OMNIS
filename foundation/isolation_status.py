"""Report WEAVER isolation acceptance separately from the regression result.

A skipped security acceptance test is not a verified property. This runs test_isolation
and states plainly how many isolation tests executed, passed and were skipped, and
whether isolation was validated on this host.

    python foundation/isolation_status.py            # exit 1 only on failure or error
    python foundation/isolation_status.py --require  # also exit 1 if anything skipped
"""
import os
from pathlib import Path
import sys
import unittest


def main():
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    suite = unittest.defaultTestLoader.loadTestsFromName('test_isolation')
    result = unittest.TextTestRunner(stream=open(os.devnull, 'w'), verbosity=0).run(suite)
    skipped = [(test.id().split('.', 1)[1], reason) for test, reason in result.skipped]
    broken = len(result.failures) + len(result.errors)
    executed = result.testsRun - len(skipped)
    validated = not skipped and not broken
    lines = [
        '### WEAVER isolation acceptance',
        '',
        f'- Isolation tests: {result.testsRun}; executed {executed}; '
        f'passed {executed - broken}; failed {broken}; **skipped {len(skipped)}**',
        f'- Isolation validated on this host: **{"yes" if validated else "NO"}**',
    ]
    lines += [f'  - skipped `{name}`: {reason}' for name, reason in skipped]
    if skipped:
        lines.append('- Skipped acceptance tests are not verified security properties.')
    text = '\n'.join(lines)
    print(text)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a') as f:
            f.write(text + '\n')
    if skipped and os.environ.get('GITHUB_ACTIONS'):
        print(f'::warning title=Isolation not validated::{len(skipped)} isolation acceptance tests skipped '
              'on this host; the regression result does not demonstrate isolation.')
    for test, trace in result.failures + result.errors:
        print(f'\nFAILED {test.id()}\n{trace}', file=sys.stderr)
    return 1 if broken or (skipped and '--require' in sys.argv[1:]) else 0


if __name__ == '__main__':
    sys.exit(main())
