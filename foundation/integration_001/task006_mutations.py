"""TASK 006: mutation check of resurrection_model. Usage: python3 task006_mutations.py FOUNDATION_DIR"""
import pathlib, shutil, subprocess, sys, tempfile
src = pathlib.Path(sys.argv[1]).resolve()
MUTANTS = {
    'no MAC check': ("if not hmac.compare_digest(grant.get('mac', ''), _mac(self.key, grant)):", "if False:"),
    'no proposal binding': ("if grant['proposal_digest'] != digest(proposal):", "if False:"),
    'no regression check': ("if length < state['journal_length']:", "if False:"),
    'no epoch check': ("if grant['epoch'] != current:", "if False:"),
    'no time floor': ("if floors and now < max(floors):", "if False:"),
    'no expiry': ("if now >= datetime.fromisoformat(grant['expires_at']):", "if False:"),
    'no local single use': ("if db.execute('SELECT 1 FROM consumed WHERE grant_id = ?', (grant['grant_id'],)).fetchone():", "if False:"),
    'no independent single use': ("if self.freshness and grant['grant_id'] in state['consumed']:", "if False:"),
    'exact retry ignores semantics': ("if (prior[0], prior[1]) != (digest(proposal), grant['grant_id']):", "if False:"),
    'commit before crash point': ("            if crash_before_commit:\n                raise RuntimeError('injected crash before COMMIT')\n            db.execute('COMMIT')",
                                  "            db.execute('COMMIT')\n            if crash_before_commit:\n                raise RuntimeError('injected crash before COMMIT')"),
}
for name, (a, b) in MUTANTS.items():
    with tempfile.TemporaryDirectory() as d:
        dst = pathlib.Path(d) / 'f'
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', 'integration_001'))
        p = dst / 'resurrection_model.py'
        s = p.read_text()
        if s.count(a) != 1:   # not an assert: python -O would strip it and mutate silently
            raise SystemExit(f'mutant {name}: pattern occurs {s.count(a)} times, expected 1')
        p.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, '-m', 'unittest', 'test_resurrection'], cwd=dst, capture_output=True, text=True)
        last = [l for l in r.stderr.splitlines() if l.startswith(('OK', 'FAILED'))]
        print(f"{'KILLED' if r.returncode else 'SURVIVED':9} {name}: {last[-1] if last else ''}")
