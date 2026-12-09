"""Check a verbose unittest log so that "OK" cannot claim more than was executed.

unittest exits 0 when every test is skipped, and a test lost at discovery is simply never
counted. This reads the log of `python -m unittest discover -s foundation -v` and refuses
(exit 1) unless all of the following hold:

  - the run ended in OK, and its summary has no field other than the five unittest writes;
  - the set of tests in the log is exactly the set of test methods defined in
    foundation/test_*.py (read from source), each appearing once: a lost test cannot be
    compensated for by an extra or repeated one;
  - no duplicate test name shadows another in source;
  - every skip line in the log is accounted for by the summary's skip count, and vice versa;
  - each skip is an acceptance test (namespace isolation or systemd-scope containment)
    refusing because its required containment is unavailable, in an allowed category;
  - there are no expected failures or unexpected successes;
  - with --no-skips, nothing was skipped at all (the reference host).

Skips are reported, never counted as passes. Exit 2 means the log could not be read as
exactly one complete run (truncated, repeated, interleaved beyond recognition or carrying an
unknown summary field): that is not a pass either.

    python foundation/suite_census.py suite.log                     # skips: isolation or containment
    python foundation/suite_census.py suite.log --allow isolation   # default runner: scopes must run
    python foundation/suite_census.py suite.log --no-skips          # reference host
"""
import argparse
import ast
from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent

# Tests that may skip, and only for this reason: their required containment is unavailable.
ACCEPTANCE = ('test_isolation.', 'test_containment.ScopeTests.', 'test_containment.CombinedTests.')
REASON = re.compile(r'^(isolation|containment) unavailable: .+; refusing to run$')
CATEGORIES = ('isolation', 'containment')
SUMMARY_FIELDS = {'failures', 'errors', 'skipped', 'expected failures', 'unexpected successes'}

SKIP_LINE = re.compile(r"\(([\w.]+)\)(?:\n[^\n]*)? \.\.\. skipped '(.*)'$", re.M)
# Progress lines start unindented with the method name and its full id; subtest lines are indented.
START = re.compile(r'^(test\w*) \(([\w.]+)\)(?: \.\.\.|$)', re.M)
SEPARATOR = re.compile(r'^(=|-){70}$', re.M)


def defined_ids(root=ROOT):
    """(ids, duplicates): test methods defined in classes of test_*.py under root, from source."""
    ids, duplicates = [], []
    for path in sorted(root.glob('test_*.py')):
        for node in ast.parse(path.read_text(), str(path)).body:
            if isinstance(node, ast.ClassDef):
                names = [n.name for n in node.body
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test')]
                ids += sorted({f'{path.stem}.{node.name}.{n}' for n in names})
                duplicates += sorted({f'{path.stem}.{node.name}.{n}' for n in names if names.count(n) > 1})
    return ids, duplicates


def defined_tests(root=ROOT):
    """(count, duplicates), kept for callers that only need the number."""
    ids, duplicates = defined_ids(root)
    return len(ids), duplicates


def executed_ids(log):
    """Test ids in the progress section (before the first separator line), in order."""
    progress = SEPARATOR.split(log, maxsplit=1)[0]
    return [tid for name, tid in START.findall(progress) if tid.endswith('.' + name)]


def census(log, no_skips=False, root=ROOT, allow=CATEGORIES):
    """Return (verdict, findings, skips); verdict is PASS, FAIL or UNREADABLE."""
    ran = re.findall(r'^Ran (\d+) tests? in ', log, re.M)
    final = re.findall(r'^(OK|FAILED|NO TESTS RAN)(?: \((.*)\))?\s*$', log, re.M)
    if len(ran) != 1 or len(final) != 1:
        return 'UNREADABLE', [f'expected one "Ran N tests" and one result line; found {len(ran)} and {len(final)}'], []
    status, detail = final[0]
    fields = re.findall(r'([a-z ]+)=(\d+)', detail or '')
    counts = {k.strip(): int(v) for k, v in fields}
    unknown = sorted(set(counts) - SUMMARY_FIELDS)
    if unknown or len(counts) != len(fields) or (detail and ', '.join(f'{k}={v}' for k, v in counts.items()) != detail):
        return 'UNREADABLE', [f'unrecognised result summary: {status} ({detail})'], []
    executed = executed_ids(log)
    if len(executed) != int(ran[0]):
        return 'UNREADABLE', [f'summary says {ran[0]} tests ran but {len(executed)} progress lines were read'], []
    skips = SKIP_LINE.findall(log)
    if len(skips) != counts.get('skipped', 0):
        return 'UNREADABLE', [f'summary reports {counts.get("skipped", 0)} skipped but '
                              f'{len(skips)} skip lines were parsed'], skips

    findings = []
    if status != 'OK':
        findings.append(f'run did not end in OK: {status} ({detail})')
    expected, duplicates = defined_ids(root)
    findings += [f'duplicate test name shadows another: {d}' for d in duplicates]
    seen = Counter(executed)
    findings += [f'executed more than once: {t} ({n} times)' for t, n in sorted(seen.items()) if n > 1]
    findings += [f'defined but not executed: {t}' for t in sorted(set(expected) - set(seen))]
    findings += [f'executed but not defined in source: {t}' for t in sorted(set(seen) - set(expected))]
    if int(ran[0]) != len(expected):
        findings.append(f'ran {ran[0]} tests but {len(expected)} are defined in source')
    allowed = () if no_skips else tuple(allow)
    for test, reason in skips:
        category = REASON.match(reason)
        if no_skips:
            findings.append(f'skipped where no skip is allowed: {test}: {reason}')
        elif not (test.startswith(ACCEPTANCE) and category and category.group(1) in allowed):
            findings.append(f'skip not allowed by policy: {test}: {reason}')
    for key in ('failures', 'errors', 'unexpected successes', 'expected failures'):   # none is a pass
        if counts.get(key):
            findings.append(f'{key}: {counts[key]}')
    return ('FAIL' if findings else 'PASS'), findings, skips


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('log')
    parser.add_argument('--no-skips', action='store_true', help='refuse any skip (reference host)')
    parser.add_argument('--allow', default=','.join(CATEGORIES),
                        help='comma-separated skip categories allowed: isolation, containment')
    args = parser.parse_args(argv)
    allow = tuple(c for c in args.allow.split(',') if c)
    if set(allow) - set(CATEGORIES):
        parser.error(f'unknown category in --allow: {args.allow}')
    verdict, findings, skips = census(Path(args.log).read_text(errors='replace'), args.no_skips, allow=allow)
    print(f'suite census: {verdict}; {len(skips)} skipped (not counted as passed)')
    for test, reason in skips:
        print(f'  skipped: {test}: {reason}')
    for finding in findings:
        print(f'  {finding}')
    return {'PASS': 0, 'FAIL': 1}.get(verdict, 2)


if __name__ == '__main__':
    sys.exit(main())
