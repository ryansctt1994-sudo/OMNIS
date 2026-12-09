"""Check a verbose unittest log so that "OK" cannot claim more than was executed.

unittest exits 0 when every test is skipped, and a test lost at discovery is simply never
counted. This reads the log of `python -m unittest discover -s foundation -v` and refuses
(exit 1) unless all of the following hold:

  - the run ended in OK;
  - the number of tests run equals the number of test methods defined in foundation/test_*.py
    (counted from source, so a test lost at discovery or shadowed by a duplicate name shows);
  - every skip line in the log is accounted for by the summary's skip count, and vice versa;
  - each skip is an acceptance test (namespace isolation or systemd-scope containment)
    refusing because its required containment is unavailable on this host;
  - there are no expected failures or unexpected successes;
  - with --no-skips, nothing was skipped at all (the reference host).

Skips are reported, never counted as passes. Exit 2 means the log could not be read as a
complete run: that is not a pass either.

    python foundation/suite_census.py suite.log
    python foundation/suite_census.py suite.log --no-skips
"""
import argparse
import ast
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent

# Tests that may skip, and only for this reason: their required containment is unavailable.
ACCEPTANCE = ('test_isolation.', 'test_containment.ScopeTests.', 'test_containment.CombinedTests.')
REASON = re.compile(r'^(isolation|containment) unavailable: .+; refusing to run$')

SKIP_LINE = re.compile(r"\(([\w.]+)\)(?:\n[^\n]*)? \.\.\. skipped '(.*)'$", re.M)


def defined_tests(root=ROOT):
    """Test methods defined in classes of foundation/test_*.py, counted from source."""
    count, duplicates = 0, []
    for path in sorted(root.glob('test_*.py')):
        for node in ast.parse(path.read_text(), str(path)).body:
            if isinstance(node, ast.ClassDef):
                names = [n.name for n in node.body
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test')]
                count += len(set(names))
                duplicates += sorted({f'{path.stem}.{node.name}.{n}' for n in names if names.count(n) > 1})
    return count, duplicates


def census(log, no_skips=False, root=ROOT):
    """Return (verdict, findings, skips); verdict is PASS, FAIL or UNREADABLE."""
    ran = re.findall(r'^Ran (\d+) tests? in ', log, re.M)
    final = re.findall(r'^(OK|FAILED|NO TESTS RAN)(?: \((.*)\))?\s*$', log, re.M)
    if len(ran) != 1 or len(final) != 1:
        return 'UNREADABLE', [f'expected one "Ran N tests" and one result line; found {len(ran)} and {len(final)}'], []
    findings = []
    status, detail = final[0]
    counts = {k.strip(): int(v) for k, v in re.findall(r'([a-z ]+)=(\d+)', detail or '')}
    if status != 'OK':
        findings.append(f'run did not end in OK: {status} ({detail})')
    expected, duplicates = defined_tests(root)
    findings += [f'duplicate test name shadows another: {d}' for d in duplicates]
    if int(ran[0]) != expected:
        findings.append(f'ran {ran[0]} tests but {expected} are defined in source')
    skips = SKIP_LINE.findall(log)
    if len(skips) != counts.get('skipped', 0):
        return 'UNREADABLE', findings + [f'summary reports {counts.get("skipped", 0)} skipped but '
                                         f'{len(skips)} skip lines were parsed'], skips
    for test, reason in skips:
        if no_skips:
            findings.append(f'skipped where no skip is allowed: {test}: {reason}')
        elif not (test.startswith(ACCEPTANCE) and REASON.match(reason)):
            findings.append(f'skip not allowed by policy: {test}: {reason}')
    for key in ('unexpected successes', 'expected failures'):   # neither is a pass
        if counts.get(key):
            findings.append(f'{key}: {counts[key]}')
    return ('FAIL' if findings else 'PASS'), findings, skips


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('log')
    parser.add_argument('--no-skips', action='store_true', help='refuse any skip (reference host)')
    args = parser.parse_args(argv)
    verdict, findings, skips = census(Path(args.log).read_text(errors='replace'), args.no_skips)
    print(f'suite census: {verdict}; {len(skips)} skipped (not counted as passed)')
    for test, reason in skips:
        print(f'  skipped: {test}: {reason}')
    for finding in findings:
        print(f'  {finding}')
    return {'PASS': 0, 'FAIL': 1}.get(verdict, 2)


if __name__ == '__main__':
    sys.exit(main())
