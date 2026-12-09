"""TASK 010 - verification of verification.

Checks that the foundation suite's own reporting cannot silently claim more than it ran:

  A. discovery census     - test methods defined in source vs. tests the loader runs;
                            shadowed (duplicate) test names; test-shaped files outside the pattern
  B. import origins       - every foundation module the suite imports resolves to foundation/;
                            foundation module names that also exist elsewhere on sys.path
  C. exit codes           - synthetic suites: pass, fail, error, import error, all-skipped, empty;
                            the tee pipeline with and without pipefail
  D. optimized Python     - bare assert statements in shipped code; suite under -O and -OO
  E. missing dependency   - the suite with pydantic made unimportable must fail, not pass
  F. skip census          - every skip with its reason; skips are never counted as passes

Runs only the repository's own synthetic suite and small generated fixtures, in subprocesses.
No network, no model calls, no sibling-repository code. Prints one JSON document.

    python3 foundation/integration_001/task010_verification_audit.py > evidence/task010-audit.json
"""
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap

ROOT = Path(__file__).resolve().parents[1]           # foundation/
PY = sys.executable


def run(args, cwd=None, env=None, timeout=900):
    proc = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def summary_line(stderr):
    ran = re.search(r'^Ran (\d+) tests?', stderr, re.M)
    tail = [l for l in stderr.strip().splitlines() if l.startswith(('OK', 'FAILED', 'NO TESTS RAN'))]
    return {'ran': int(ran.group(1)) if ran else None, 'result': tail[-1] if tail else None}


# A. discovery census --------------------------------------------------------------------------
def defined_tests():
    defined, duplicates = {}, []
    for path in sorted(ROOT.glob('test_*.py')):
        tree = ast.parse(path.read_text(), str(path))
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            seen = {}
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith('test'):
                    if item.name in seen:
                        duplicates.append(f'{path.stem}.{node.name}.{item.name} (lines {seen[item.name]}, {item.lineno})')
                    seen[item.name] = item.lineno
            if seen:
                defined[f'{path.stem}.{node.name}'] = sorted(seen)
    return defined, duplicates


def loaded_tests():
    code = textwrap.dedent('''
        import json, sys, unittest
        sys.path.insert(0, sys.argv[1])
        suite = unittest.defaultTestLoader.discover(sys.argv[1])
        ids, errors = [], list(unittest.defaultTestLoader.errors)
        def walk(s):
            for t in s:
                if isinstance(t, unittest.TestSuite): walk(t)
                else: ids.append(t.id())
        walk(suite)
        print(json.dumps({'ids': ids, 'loader_errors': errors}))
    ''')
    rc, out, err = run([PY, '-c', code, str(ROOT)], cwd=ROOT)
    return json.loads(out)


def discovery():
    defined, duplicates = defined_tests()
    loaded = loaded_tests()
    loaded_by_class = {}
    for tid in loaded['ids']:
        mod, cls, name = tid.rsplit('.', 2)
        loaded_by_class.setdefault(f'{mod}.{cls}', set()).add(name)
    missing = [f'{c}.{n}' for c, names in defined.items() for n in names if n not in loaded_by_class.get(c, ())]
    # A test-shaped file the default pattern (test*.py) would not pick up.
    stray = [str(p.relative_to(ROOT)) for p in ROOT.rglob('*.py')
             if not p.name.startswith('test') and 'unittest.TestCase' in p.read_text(errors='replace')
             and p.parent == ROOT]
    unmatched = [p.name for p in ROOT.glob('*test*.py') if not p.name.startswith('test')]
    return {
        'defined_methods': sum(len(v) for v in defined.values()),
        'loaded_tests': len(loaded['ids']),
        'inherited_or_generated': len(loaded['ids']) - sum(len(v) for v in defined.values()) + len(missing),
        'defined_but_not_loaded': missing,
        'shadowed_duplicates': duplicates,
        'loader_errors': loaded['loader_errors'],
        'testcase_outside_pattern': stray,
        'test_named_files_outside_pattern': unmatched,
    }


# B. import origins ----------------------------------------------------------------------------
def import_origins():
    stems = sorted(p.stem for p in ROOT.glob('*.py'))
    code = textwrap.dedent('''
        import importlib.util, json, sys, unittest
        root = sys.argv[1]
        stems = json.loads(sys.argv[2])
        # Where would each name resolve WITHOUT foundation/ on the path?
        elsewhere = {}
        saved = list(sys.path)
        sys.path[:] = [p for p in saved if p not in ('', '.', root)]
        for s in stems:
            spec = importlib.util.find_spec(s) if s not in sys.builtin_module_names else None
            if s in sys.builtin_module_names or spec is not None:
                elsewhere[s] = getattr(spec, 'origin', 'built-in') if spec else 'built-in'
        sys.path[:] = saved
        sys.path.insert(0, root)
        unittest.defaultTestLoader.discover(root)
        origins = {s: getattr(sys.modules[s], '__file__', None) for s in stems if s in sys.modules}
        print(json.dumps({'elsewhere': elsewhere, 'origins': origins}))
    ''')
    rc, out, err = run([PY, '-c', code, str(ROOT), json.dumps(stems)], cwd=ROOT)
    data = json.loads(out)
    foreign = {k: v for k, v in data['origins'].items()
               if v is None or Path(v).resolve().parent != ROOT}
    return {
        'foundation_modules': len(stems),
        'imported_by_suite': len(data['origins']),
        'not_imported_by_suite': sorted(set(stems) - set(data['origins'])),
        'not_from_foundation': foreign,
        'names_also_resolvable_elsewhere': data['elsewhere'],
    }


# C. exit codes --------------------------------------------------------------------------------
FIXTURES = {
    'pass': 'import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertTrue(True)\n',
    'fail': 'import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertTrue(False)\n',
    'error': 'import unittest\nclass T(unittest.TestCase):\n    def test_a(self): raise RuntimeError("x")\n',
    'import_error': 'import unittest\nimport module_that_does_not_exist_task010\n'
                    'class T(unittest.TestCase):\n    def test_a(self): pass\n',
    'all_skipped': 'import unittest\n@unittest.skip("fixture")\nclass T(unittest.TestCase):\n'
                   '    def test_a(self): pass\n',
    'inconclusive': 'import unittest\nclass Inconclusive(AssertionError): pass\n'
                    'class T(unittest.TestCase):\n    def test_a(self): raise Inconclusive("undecided")\n',
    'empty': '',
}


def exit_codes():
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, body in FIXTURES.items():
            d = Path(tmp, name)
            d.mkdir()
            if body:
                (d / 'test_fixture.py').write_text(body)
            rc, _, err = run([PY, '-m', 'unittest', 'discover', '-s', str(d)], cwd=d)
            results[name] = {'exit': rc, **summary_line(err)}
        pipe = {}
        for label, prefix in (('without_pipefail', ''), ('with_pipefail', 'set -o pipefail; ')):
            d = Path(tmp, 'fail')
            rc, _, _ = run(['bash', '-c', f'{prefix}{PY} -m unittest discover -s {d} 2>&1 | tee {tmp}/log'], cwd=d)
            pipe[label] = rc
        results['tee_pipeline_failing_suite'] = pipe
    return results


# D. optimized Python --------------------------------------------------------------------------
def bare_asserts():
    found = []
    for path in sorted(ROOT.rglob('*.py')):
        if '__pycache__' in path.parts:
            continue
        tree = ast.parse(path.read_text(), str(path))
        found += [f'{path.relative_to(ROOT)}:{n.lineno}' for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    return found


def suite(flags=(), env_extra=None, prelude=None):
    env = dict(os.environ, **(env_extra or {}))
    if prelude:
        args = [PY, *flags, '-c', prelude + '\nimport unittest, sys\n'
                'unittest.main(module=None, argv=["unittest", "discover", "-s", sys.argv[1]])', str(ROOT)]
    else:
        args = [PY, *flags, '-m', 'unittest', 'discover', '-s', str(ROOT)]
    rc, _, err = run(args, cwd=ROOT, env=env)
    errors = sorted(set(re.findall(r'^(?:ERROR|FAIL): \S+ \((\S+)\)', err, re.M)))
    return {'exit': rc, **summary_line(err), 'failing_or_erroring': errors}


# F. skip census -------------------------------------------------------------------------------
def skips():
    rc, _, err = run([PY, '-m', 'unittest', 'discover', '-s', str(ROOT), '-v'], cwd=ROOT)
    found = re.findall(r'^\S+ \((\S+)\)(?:\n.*?)? \.\.\. skipped (.*)$', err, re.M)
    return {'exit': rc, **summary_line(err),
            'skipped': [{'test': t, 'reason': r.strip("'")} for t, r in found]}


def main():
    report = {
        'python': sys.version.split()[0],
        'A_discovery': discovery(),
        'B_import_origins': import_origins(),
        'C_exit_codes': exit_codes(),
        'D_bare_asserts': bare_asserts(),
        'D_suite_normal': suite(),
        'D_suite_O': suite(('-O',)),
        'D_suite_OO': suite(('-OO',)),
        'E_suite_without_pydantic': suite(prelude="import sys\nsys.modules['pydantic'] = None"),
        'F_skips': skips(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
