"""TASK 007: mutation check of sentinel.review. Usage: python3 task007_mutations.py FOUNDATION_DIR

Each mutant removes or weakens one check. KILLED means test_sentinel (and, if present,
test_sentinel_custody) failed against it. Run on a copy of foundation/; the source is untouched.
"""
import pathlib, shutil, subprocess, sys, tempfile
src = pathlib.Path(sys.argv[1]).resolve()
MUTANTS = {
    'no size bound': ('not 0 < len(raw) <= MAX_BYTES', 'not 0 < len(raw)'),
    'no packet shape': ('if set(packet) != {"version", "scope", "evidence"} or packet["version"] != VERSION:', 'if False:'),
    'no scope binding': ('if packet["scope"] != binding:', 'if False:'),
    'no evidence count': ('if type(entries) is not list or len(entries) != len(ROLES):', 'if type(entries) is not list:'),
    'no entry shape': ('if type(entry) is not dict or set(entry) != {"role", "artifact_id", "sha256"}:', 'if type(entry) is not dict:'),
    'no repeated role': ('role not in ROLES or role in seen_roles', 'role not in ROLES'),
    'no repeated artifact': ('not token(aid) or aid in ids', 'not token(aid)'),
    'no digest check': ('if sha256(raw) != claimed:', 'if False:'),
    'no observation shape': ('if set(observation) != {"version", "scope", "role", "run_id", "observed"}:', 'if False:'),
    'no observation scope': ('observation["scope"] != binding or ', ''),
    'no observation role': (' or observation["role"] != role:', ':'),
    'no repeated run': ('not token(run) or run in runs', 'not token(run)'),
    'missing is not incomplete': ('if missing or "unknown" in outcomes.values():', 'if "unknown" in outcomes.values():'),
    'unknown is not incomplete': ('if missing or "unknown" in outcomes.values():', 'if missing:'),
    'no baseline control': ('if outcomes["baseline"] != scope.baseline_expected:', 'if False:'),
    'no repeat agreement': ('if outcomes["trial"] != outcomes["repeat"]:', 'if False:'),
    'deviation reported as conforms': ('else "candidate_deviation")', 'else "candidate_conforms")'),
    'unknown accepted as expectation': ('outcome not in OUTCOMES or outcome == "unknown"', 'outcome not in OUTCOMES'),
    'missing hides invalid record': ('                missing = True\n                continue', '                missing = True\n                break'),
}
tests = [t for t in ('test_sentinel', 'test_sentinel_custody') if (src / f'{t}.py').exists()]
for name, (a, b) in MUTANTS.items():
    with tempfile.TemporaryDirectory() as d:
        dst = pathlib.Path(d) / 'f'
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', 'integration_001'))
        p = dst / 'sentinel.py'
        s = p.read_text()
        if s.count(a) != 1:   # not an assert: python -O would strip it
            raise SystemExit(f'mutant {name}: pattern occurs {s.count(a)} times, expected 1')
        p.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, '-m', 'unittest', *tests], cwd=dst, capture_output=True, text=True)
        last = [l for l in r.stderr.splitlines() if l.startswith(('OK', 'FAILED'))]
        print(f"{'KILLED' if r.returncode else 'SURVIVED':9} {name}: {last[-1] if last else ''}")
