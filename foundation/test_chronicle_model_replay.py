"""B23: bind formal/tla/ChronicleContinuity.tla to chronicle_continuity by replay.

Seeded random walks over the model's actions are executed on a real LedgerV2 store. At every
step the real `chronicle_continuity.verify` verdict must equal the model's StrictVerdict, and the
model's NoUndetectedRollback property is checked against the real verdict.

Limits (stated, not hidden):
- The model operators below are a Python transcription of the TLA+ definitions, checked by
  inspection only; nothing mechanically ties this file to the .tla text.
- Random walks are a sample, not an exhaustive replay of TLC's state graph.
- Only the `records` table is driven; the other protected tables stay empty.
- It binds the verdict function, not custody: where an anchor is kept is outside both.
"""
from contextlib import closing
import json
import random
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

import chronicle_continuity as cc
from ledger_v2 import LedgerV2
from test_chronicle_continuity import Store

MAX_LEN, MAX_EVENTS, WALKS, DEPTH, SEED = 3, 5, 120, 9, 23


# Python transcription of ChronicleContinuity.tla ------------------------------------------

def is_prefix(p, s):
    return len(p) <= len(s) and s[:len(p)] == p


def strict_verdict(s, a):
    if len(s) < len(a):
        return 'REGRESSED'
    if s[:len(a)] != a:
        return 'FORKED'
    return 'PREFIX_CONSISTENT'


def real_verdict(report):
    return report['status'] if report['status'] == 'PREFIX_CONSISTENT' else report['reason']


class Walk:
    """Model state plus the real store it drives."""

    def __init__(self, directory):
        self.dir = Path(directory)
        self.store = Store(self.dir)
        with closing(LedgerV2(self.store.path)):
            pass
        self.m = {'store': [], 'anchor': [], 'backupStore': [], 'backupAnchor': [], 'lastCk': [], 'next': 1}
        self.anchor = cc.checkpoint(self.store.path)       # real counterpart of anchor
        self.backup_anchor = json.loads(json.dumps(self.anchor))
        self.store.backup(self.dir / 'backup.db')

    def enabled(self, c13):
        m, fresh = self.m, self.m['next'] <= MAX_EVENTS
        actions = ['Checkpoint', 'Backup', 'RestoreStore']
        if fresh and len(m['store']) < MAX_LEN:
            actions.append('Write')
        if fresh and m['store']:
            actions.append('Tamper')
        if m['store']:
            actions.append('Truncate')
        if c13:
            actions.append('CoordinatedRollback')
        return actions

    def step(self, action, rng):
        m = self.m
        if action == 'Write':
            token = m['next']
            self.store.put({'id': f'G{token:03d}', 'revision': 1, 'title': f't{token}', 'status': 'provisional',
                            'provenance': {'branch': 'model-replay'}})
            m['store'] = m['store'] + [token]
            m['next'] += 1
        elif action == 'Checkpoint':
            self.anchor = cc.checkpoint(self.store.path)
            m['anchor'] = m['lastCk'] = list(m['store'])
        elif action == 'Backup':
            self.store.backup(self.dir / 'backup.db')
            self.backup_anchor = json.loads(json.dumps(self.anchor))
            m['backupStore'], m['backupAnchor'] = list(m['store']), list(m['anchor'])
        elif action == 'RestoreStore':
            self.store.restore(self.dir / 'backup.db')
            m['store'] = list(m['backupStore'])
        elif action == 'Tamper':
            i = rng.randrange(len(m['store']))
            token = m['next']
            with closing(sqlite3.connect(self.store.path)) as db:
                rowid, body = db.execute('SELECT rowid, body FROM records ORDER BY rowid LIMIT 1 OFFSET ?',
                                         (i,)).fetchone()
            edited = dict(json.loads(body), title=f'tampered-{token}')   # still a valid record
            self.store.privileged(('UPDATE records SET body = ? WHERE rowid = ?',
                                   (json.dumps(edited, sort_keys=True), rowid)))
            m['store'] = m['store'][:i] + [token] + m['store'][i + 1:]
            m['next'] += 1
        elif action == 'Truncate':
            self.store.privileged('DELETE FROM records WHERE rowid = (SELECT max(rowid) FROM records)')
            m['store'] = m['store'][:-1]
        elif action == 'CoordinatedRollback':
            self.store.restore(self.dir / 'backup.db')
            self.anchor = json.loads(json.dumps(self.backup_anchor))
            m['store'], m['anchor'] = list(m['backupStore']), list(m['backupAnchor'])
        else:
            raise AssertionError(action)


class ModelReplay(unittest.TestCase):
    def replay(self, c13):
        rng = random.Random(SEED + c13)
        steps = violations = 0
        seen, verdicts = set(), set()
        for walk in range(WALKS):
            with tempfile.TemporaryDirectory() as d:
                w = Walk(d)
                trace = []
                for _ in range(rng.randrange(1, DEPTH + 1)):
                    action = rng.choice(w.enabled(c13))
                    w.step(action, rng)
                    trace.append(action)
                    seen.add(action)
                    model = strict_verdict(w.m['store'], w.m['anchor'])
                    real = real_verdict(cc.verify(w.store.path, w.anchor))
                    self.assertEqual(real, model, f'walk {walk}: {trace}, model state {w.m}')
                    verdicts.add(real)
                    if real == 'PREFIX_CONSISTENT' and not is_prefix(w.m['lastCk'], w.m['store']):
                        violations += 1
                    steps += 1
        return steps, violations, seen, verdicts

    def test_real_verdict_equals_model_and_no_undetected_rollback_without_c13(self):
        steps, violations, seen, verdicts = self.replay(c13=False)
        self.assertEqual(verdicts, {'PREFIX_CONSISTENT', 'REGRESSED', 'FORKED'})
        self.assertEqual(seen, {'Write', 'Checkpoint', 'Backup', 'RestoreStore', 'Tamper', 'Truncate'})
        self.assertGreater(steps, 400)
        self.assertEqual(violations, 0)

    def test_c13_accepts_stale_history_in_the_real_code_as_in_the_model(self):
        steps, violations, seen, _ = self.replay(c13=True)
        self.assertIn('CoordinatedRollback', seen)
        self.assertGreater(violations, 0)                 # the TLC counterexample, reproduced on real code


if __name__ == '__main__':
    unittest.main()
