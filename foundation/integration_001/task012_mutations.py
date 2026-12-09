"""TASK 012 step 2: mutation check for protected_effect_model: each mutant removes one protection."""
import pathlib, shutil, subprocess, sys, tempfile
SRC = pathlib.Path(__file__).resolve().parent.parent
MUTANTS = {
 'M1 no MAC check': ("        if not verify(grant):\n            raise Rejected('grant_signature_invalid')", "        pass"),
 'M2 no digest check': ("        if not hmac.compare_digest(grant['proposal_digest'], digest):\n            raise Rejected('proposal_digest_mismatch')", "        pass"),
 'M3 no owner binding': ("(self.owner_id, proposal['operation_id']", "(grant['owner_id'], proposal['operation_id']"),
 'M4 no authority pairing': ("        if state['authority_id'] != db.execute('SELECT authority_id FROM meta').fetchone()[0]:\n            raise Rejected('authority_mismatch')\n        if db.execute", "        if db.execute"),
 'M5 no high-water check': ("            raise Rejected('state_regressed')", "            pass"),
 'M6 no epoch check': ("            raise Rejected('revoked')", "            pass"),
 'M7 no time floor': ("            raise Rejected('clock_regressed')", "            pass"),
 'M8 no authority burn check': ("any(b['grant_id'] == grant['grant_id'] for b in state['burns']) or \\\n                ", ""),
 'M9 no local consumed check': (" or \\\n                db.execute('SELECT 1 FROM consumed WHERE grant_id = ?', (grant['grant_id'],)).fetchone():", ":"),
 'M10 no precondition': ("            raise Rejected('precondition_mismatch')", "            pass"),
 'M11 retry before verify (C-F3)': ("                    self._verify(grant)                   # D3", "                    pass  # D3"),
 'M12 no canonical check': ("value = load_exact(text, lambda v: canonical(v).decode('utf-8'), 'malformed_proposal')", "value = __import__('json').loads(text)"),
 'M13 bool accepted as int': ("    return type(value) is int and low", "    return isinstance(value, int) and low"),
 'M14 burn after commit': ("                if crash == 'after_burn':\n                    raise RuntimeError('injected crash after burn, before COMMIT')\n                db.execute('COMMIT')", "                db.execute('COMMIT')\n                if crash == 'after_burn':\n                    raise RuntimeError('injected crash after burn, before COMMIT')"),
 'M15 reconcile ignores observer': ("                if observer.count(burn['operation_id']) or burn['journal_index'] != length + 1:", "                if burn['journal_index'] != length + 1:"),
 'M16 redispatch without observer': ("        seen = [op for op in pending if observer.count(op)]", "        seen = []"),
 'M17 missing authority is genesis': ("        except (OSError, ValueError):\n            raise Rejected('authority_unreachable') from None", "        except (OSError, ValueError):\n            return {'authority_id': None, 'epoch': 0, 'time_floor': None, 'journal_length': 0, 'burns': []}"),
 'M18 audit misses unrecorded': ("    return {'unrecorded': sorted(set(seen) - set(recorded)),", "    return {'unrecorded': [],"),
 'M19 observer counts at most one': ("        return sum(e['operation_id'] == operation_id for e in self._target.entries())", "        return int(any(e['operation_id'] == operation_id for e in self._target.entries()))"),
 'M20 max_uses unchecked': (" or grant['max_uses'] != 1", ""),
}
orig = (SRC / 'protected_effect_model.py').read_text()
killed = 0
for name, (a, b) in MUTANTS.items():
    assert orig.count(a) == 1, name
    with tempfile.TemporaryDirectory() as d:
        for f in ('strict_json.py', 'test_protected_effect_model.py'):
            shutil.copy(SRC / f, d)
        pathlib.Path(d, 'protected_effect_model.py').write_text(orig.replace(a, b))
        r = subprocess.run([sys.executable, '-m', 'unittest', 'test_protected_effect_model'], cwd=d, capture_output=True, text=True)
        status = 'KILLED' if r.returncode else 'SURVIVED'
        killed += r.returncode != 0
        print(f'{status:8} {name}')
print(f'{killed}/{len(MUTANTS)} killed')
