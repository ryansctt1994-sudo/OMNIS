"""TASK 004: mutation check of chronicle_continuity. Usage: python3 task004_mutations.py FOUNDATION_DIR"""
import shutil, subprocess, sys, tempfile, pathlib
src = pathlib.Path(sys.argv[1]).resolve()  # the foundation directory
MUTANTS = {
 'no length check (REGRESSED)': ("if current['length'] < entry['length']:", "if False:"),
 'no prefix head comparison (FORKED)': ("if current['head_at_checkpoint'] != entry['head']:", "if False:"),
 'chain without predecessor': ("DOMAIN + bytes.fromhex(previous) + _encode", "DOMAIN + _encode"),
 'accept any checkpoint shape': ("def _well_formed(retained):\n", "def _well_formed(retained):\n    return True\n"),
 'ignore schema version regression': ("if version < retained['user_version']:", "if False:"),
 'guard failure tolerated': ("    chronicle.check(db, version)\n    result", "    result"),
 'unknown checkpoint table tolerated': ("        if table not in chains:\n            return", "        if table not in chains:\n            continue\n            return"),
 'status always consistent': ("return {**report, 'status': 'REFUSED', 'reason': 'REGRESSED',\n", "return {**report, 'status': 'PREFIX_CONSISTENT', 'reason': 'REGRESSED',\n"),
}
results = {}
for name, (a, b) in MUTANTS.items():
    with tempfile.TemporaryDirectory() as d:
        dst = pathlib.Path(d) / 'f'
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', 'integration_001'))
        p = dst / 'chronicle_continuity.py'
        s = p.read_text()
        if s.count(a) != 1:   # not an assert: python -O would strip it and mutate silently
            raise SystemExit(f'mutant {name}: pattern occurs {s.count(a)} times, expected 1')
        p.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, '-m', 'unittest', 'test_chronicle_continuity'], cwd=dst, capture_output=True, text=True)
        last = [l for l in r.stderr.splitlines() if l.startswith(('OK', 'FAILED'))]
        results[name] = ('KILLED' if r.returncode else 'SURVIVED', last[-1] if last else '')
for k, v in results.items():
    print(f'{v[0]:9} {k}: {v[1]}')
