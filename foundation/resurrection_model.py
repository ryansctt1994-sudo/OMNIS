"""TASK 006: synthetic model of a resource owner, for authority-resurrection regressions.

A test specimen, not runtime authority and not Cathedral's code. It follows the shape of
Weaver--Cathedral ADR-0001 (exact proposal binding, epochs, time window, single use, one
local transaction) so that rollback threats can be exercised against three freshness sources:

- 'caller':      the current revocation epoch and time are arguments of `commit`, as in the
                 inspected Cathedral `commit_increment(now=, current_revocation_epoch=)`;
- 'local':       epoch, time floor and consumed grants live in the owner's own database;
- 'independent': they also live in a separately controlled store (`Freshness`) that a
                 rollback of the owner's database does not roll back.

HMAC-SHA256 stands in for issuer signatures, so the owner here could mint grants. ADR-0001
rejects that for real use. Rollback threats do not depend on the signature scheme.
"""
from datetime import datetime, timedelta
import hashlib
import hmac
import json
import sqlite3
from pathlib import Path

MODES = ('caller', 'local', 'independent')


class Rejected(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _mac(key, grant):
    body = {k: grant[k] for k in sorted(grant) if k != 'mac'}
    return hmac.new(key, json.dumps(body, sort_keys=True, separators=(',', ':')).encode(), 'sha256').hexdigest()


def issue(key, proposal, grant_id, epoch, not_before, expires_at):
    grant = {'grant_id': grant_id, 'proposal_digest': digest(proposal), 'operation_id': proposal['operation_id'],
             'resource': proposal['resource'], 'epoch': epoch,
             'not_before': not_before.isoformat(), 'expires_at': expires_at.isoformat()}
    return dict(grant, mac=_mac(key, grant))


class Freshness:
    """Monotonic facts kept outside the owner's rollback domain (a separate file here)."""

    def __init__(self, path):
        self.path = Path(path)
        if not self.path.exists():
            self._write({'epoch': 0, 'time_floor': None, 'consumed': [], 'journal_length': 0})

    def _read(self):
        return json.loads(self.path.read_text())

    def _write(self, state):
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state, sort_keys=True))
        temporary.replace(self.path)

    def get(self):
        return self._read()

    def update(self, **changes):
        state = self._read()
        state.update(changes)
        self._write(state)


class Owner:
    def __init__(self, path, key, mode, freshness=None, effects=None):
        if mode not in MODES or (mode == 'independent') != (freshness is not None):
            raise ValueError('mode and freshness store disagree')
        self.path, self.key, self.mode, self.freshness = Path(path), key, mode, freshness
        self.effects = Path(effects) if effects else self.path.with_name(self.path.name + '.effects')
        with sqlite3.connect(self.path) as db:
            db.executescript('''
              CREATE TABLE IF NOT EXISTS meta(id INTEGER PRIMARY KEY CHECK(id=1), epoch INTEGER NOT NULL, time_floor TEXT);
              INSERT OR IGNORE INTO meta VALUES(1, 0, NULL);
              CREATE TABLE IF NOT EXISTS counter(resource TEXT PRIMARY KEY, value INTEGER NOT NULL);
              CREATE TABLE IF NOT EXISTS consumed(grant_id TEXT PRIMARY KEY, operation_id TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS operations(operation_id TEXT PRIMARY KEY, proposal_digest TEXT NOT NULL,
                                                    grant_id TEXT NOT NULL, result TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS journal(seq INTEGER PRIMARY KEY, operation_id TEXT NOT NULL);''')

    # Authority state ---------------------------------------------------------------

    def revoke(self):
        """Invalidate every outstanding grant by advancing the revocation epoch."""
        with sqlite3.connect(self.path) as db:
            db.execute('UPDATE meta SET epoch = epoch + 1')
        if self.freshness:
            self.freshness.update(epoch=self.freshness.get()['epoch'] + 1)

    def epoch(self):
        if self.freshness:
            return self.freshness.get()['epoch']
        with sqlite3.connect(self.path) as db:
            return db.execute('SELECT epoch FROM meta').fetchone()[0]

    def value(self, resource):
        with sqlite3.connect(self.path) as db:
            row = db.execute('SELECT value FROM counter WHERE resource = ?', (resource,)).fetchone()
        return row[0] if row else 0

    # Commit ------------------------------------------------------------------------

    def commit(self, proposal, grant, now, *, caller_epoch=None, crash_before_commit=False):
        """Apply one increment at most once, or raise Rejected. The effect is also appended
        to an effects log outside the database, standing in for the outside world."""
        db = sqlite3.connect(self.path, isolation_level=None)
        try:
            db.execute('BEGIN IMMEDIATE')
            prior = db.execute('SELECT proposal_digest, grant_id, result FROM operations WHERE operation_id = ?',
                               (proposal['operation_id'],)).fetchone()
            if prior:
                if (prior[0], prior[1]) != (digest(proposal), grant['grant_id']):
                    raise Rejected('operation_conflict')
                db.execute('ROLLBACK')
                return dict(json.loads(prior[2]), status='ALREADY_COMMITTED')
            self._check(db, proposal, grant, now, caller_epoch)
            value = (db.execute('SELECT value FROM counter WHERE resource = ?', (proposal['resource'],)).fetchone() or (0,))[0]
            value += proposal['amount']
            db.execute('INSERT INTO consumed VALUES (?, ?)', (grant['grant_id'], proposal['operation_id']))
            db.execute('INSERT OR REPLACE INTO counter VALUES (?, ?)', (proposal['resource'], value))
            db.execute('INSERT INTO journal(operation_id) VALUES (?)', (proposal['operation_id'],))
            length = db.execute('SELECT count(*) FROM journal').fetchone()[0]
            result = {'operation_id': proposal['operation_id'], 'value': value, 'status': 'COMMITTED'}
            db.execute('INSERT INTO operations VALUES (?, ?, ?, ?)',
                       (proposal['operation_id'], digest(proposal), grant['grant_id'], json.dumps(result)))
            if self.mode != 'caller':
                db.execute('UPDATE meta SET time_floor = ?', (now.isoformat(),))
            if self.freshness:
                # Burn the grant in the independent store before the local commit: a crash
                # between the two loses liveness (the grant is spent, no effect) but never
                # lets the grant be used twice.
                state = self.freshness.get()
                self.freshness.update(consumed=state['consumed'] + [grant['grant_id']], journal_length=length,
                                      time_floor=max(filter(None, [state['time_floor'], now.isoformat()])))
            if crash_before_commit:
                raise RuntimeError('injected crash before COMMIT')
            db.execute('COMMIT')
        except BaseException:
            if db.in_transaction:
                db.execute('ROLLBACK')
            raise
        finally:
            db.close()
        with open(self.effects, 'a') as log:
            log.write(json.dumps({'grant_id': grant['grant_id'], 'operation_id': proposal['operation_id']}) + '\n')
        return result

    def _check(self, db, proposal, grant, now, caller_epoch):
        if not hmac.compare_digest(grant.get('mac', ''), _mac(self.key, grant)):
            raise Rejected('grant_signature_invalid')
        if grant['proposal_digest'] != digest(proposal):
            raise Rejected('proposal_digest_mismatch')
        if (grant['operation_id'], grant['resource']) != (proposal['operation_id'], proposal['resource']):
            raise Rejected('binding_mismatch')
        if self.freshness:
            state = self.freshness.get()
            length = db.execute('SELECT count(*) FROM journal').fetchone()[0]
            if length < state['journal_length']:
                raise Rejected('state_regressed')
        # Revocation epoch: whose word counts depends on the mode.
        if self.mode == 'caller':
            if type(caller_epoch) is not int:
                raise Rejected('epoch_missing')
            current = caller_epoch
        elif self.mode == 'local':
            current = db.execute('SELECT epoch FROM meta').fetchone()[0]
        else:
            current = state['epoch']
        if grant['epoch'] != current:
            raise Rejected('revoked')
        # Time: a floor of the latest time seen protects against a clock set back.
        floors = []
        if self.mode != 'caller':
            floors.append(db.execute('SELECT time_floor FROM meta').fetchone()[0])
        if self.freshness:
            floors.append(state['time_floor'])
        floors = [datetime.fromisoformat(f) for f in floors if f]
        if floors and now < max(floors):
            raise Rejected('clock_regressed')
        if now < datetime.fromisoformat(grant['not_before']):
            raise Rejected('not_yet_valid')
        if now >= datetime.fromisoformat(grant['expires_at']):
            raise Rejected('expired')
        # Single use.
        if db.execute('SELECT 1 FROM consumed WHERE grant_id = ?', (grant['grant_id'],)).fetchone():
            raise Rejected('grant_consumed')
        if self.freshness and grant['grant_id'] in state['consumed']:
            raise Rejected('grant_consumed')

    def effects_of(self, grant_id):
        if not self.effects.exists():
            return 0
        return sum(json.loads(line)['grant_id'] == grant_id for line in self.effects.read_text().splitlines())


def backup(source, target):
    with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
        src.backup(dst)


ONE_MINUTE = timedelta(minutes=1)
