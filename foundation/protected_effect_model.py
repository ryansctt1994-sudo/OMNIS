"""TASK 012 step 2: synthetic protected-effect specimen following PROTECTED_EFFECT_SPEC_012.md.

A test specimen, not runtime authority. Standard library only. Approved by Ryan (2026-12-09,
"Approve step 2") as a model upgrade; D1-D8 ratified as recommended. It sits beside
`resurrection_model.py` (TASK 006), which is kept unchanged as the baseline the specification
argues from.

What it models, by requirement:
  PE-1  the owner hashes the exact proposal bytes it receives; non-canonical bytes are refused.
  PE-2  owner_id, resource, verb and operation_id are bound.
  PE-3/4 grants are checked against pinned issuer keys by key id. HMAC STANDS IN for Ed25519
        (D1): with HMAC the verifier holds the secret and so *could* mint. NC-4 (owner cannot
        mint) is therefore not demonstrable here and is not claimed.
  PE-5  epoch, time floor and journal high-water mark come from the Authority, never from the
        caller. Genesis is explicit; a missing Authority is unreachable, never new; the owner is
        paired with one authority_id.
  PE-6  the grant is burned in the Authority before the local COMMIT. An exact retry is answered
        only after the grant's MAC verifies (D3).
  PE-7  one local transaction for state, consumed mirror, journal, outbox and receipt; the effect
        is dispatched from the outbox after COMMIT, keyed by operation_id.
  PE-8  an Observer reads the Target (the outside world), not the owner's records.
  PE-9  reconcile(): pending outbox rows are dispatched; burns with no local record become
        `spent_no_effect` journal entries only when the Observer sees no effect, otherwise the
        owner reports DIVERGED and changes nothing (D8).
  PE-10 a coordinated rollback of owner and Authority is NOT prevented. Only the Observer can
        detect it, and only if the Target does not absorb the duplicate.
"""
from datetime import datetime
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import sqlite3

from strict_json import load_exact

PROFILE = 'omnis-utf8-v0'
VERB = 'increment'
PROPOSAL_FIELDS = {'profile', 'operation_id', 'owner_id', 'resource', 'verb', 'amount', 'precondition'}
GRANT_FIELDS = {'grant_id', 'issuer_key_id', 'owner_id', 'profile', 'proposal_digest', 'operation_id',
                'resource', 'verb', 'revocation_epoch', 'not_before', 'expires_at', 'max_uses', 'mac'}
MAX_AMOUNT = 1000


class Rejected(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def canonical(value):
    """omnis-utf8-v0: sorted keys, no whitespace, UTF-8, no NaN or infinity."""
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode('utf-8')


def _is_int(value, low, high):
    return type(value) is int and low <= value <= high


def _is_name(value):
    return type(value) is str and 0 < len(value) <= 128 and value.isprintable()


def parse_proposal(data):
    """Return (proposal, digest) for exact canonical bytes, or raise Rejected."""
    if type(data) is not bytes:
        raise Rejected('malformed_proposal')
    try:
        text = data.decode('utf-8')
        value = load_exact(text, lambda v: canonical(v).decode('utf-8'), 'malformed_proposal')
    except (UnicodeDecodeError, ValueError):
        raise Rejected('malformed_proposal') from None
    if (set(value) != PROPOSAL_FIELDS or value['profile'] != PROFILE or value['verb'] != VERB
            or not all(_is_name(value[k]) for k in ('operation_id', 'owner_id', 'resource'))
            or not _is_int(value['amount'], 1, MAX_AMOUNT) or not _is_int(value['precondition'], 0, 2 ** 62)):
        raise Rejected('malformed_proposal')
    return value, hashlib.sha256(data).hexdigest()


def _grant_body(grant):
    return canonical({k: grant[k] for k in grant if k != 'mac'})


class Issuer:
    """Holds a signing key. Separate from the owner by construction (PE-3); see the HMAC caveat."""

    def __init__(self, key_id, key):
        self.key_id, self._key = key_id, key

    def issue(self, proposal_bytes, grant_id, epoch, not_before, expires_at):
        proposal, digest = parse_proposal(proposal_bytes)
        grant = {'grant_id': grant_id, 'issuer_key_id': self.key_id, 'owner_id': proposal['owner_id'],
                 'profile': PROFILE, 'proposal_digest': digest, 'operation_id': proposal['operation_id'],
                 'resource': proposal['resource'], 'verb': proposal['verb'], 'revocation_epoch': epoch,
                 'not_before': not_before.isoformat(), 'expires_at': expires_at.isoformat(), 'max_uses': 1}
        return dict(grant, mac=hmac.new(self._key, _grant_body(grant), 'sha256').hexdigest())

    def verifier(self):
        key = self._key
        return lambda grant: hmac.compare_digest(grant['mac'], hmac.new(key, _grant_body(grant), 'sha256').hexdigest())


class Authority:
    """Freshness authority: epochs, time floor, burns and the journal high-water mark (PE-5, PE-6).
    Stored in its own file, standing for a separate control domain."""

    def __init__(self, path):
        self.path = Path(path)

    @classmethod
    def genesis(cls, path):
        path = Path(path)
        if path.exists():
            raise FileExistsError('authority already exists; genesis happens once')
        authority = cls(path)
        authority._write({'authority_id': secrets.token_hex(16), 'epoch': 0, 'time_floor': None,
                          'journal_length': 0, 'burns': []})
        return authority

    def get(self):
        try:
            return json.loads(self.path.read_text())
        except (OSError, ValueError):
            raise Rejected('authority_unreachable') from None

    def _write(self, state):
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state, sort_keys=True))
        temporary.replace(self.path)

    def update(self, **changes):
        state = self.get()
        state.update(changes)
        self._write(state)

    def revoke(self):
        self.update(epoch=self.get()['epoch'] + 1)


class Target:
    """The outside world the effect lands in. `idempotent` models a target that honours the
    operation_id as an idempotency key; its record is outside every OMNIS rollback domain."""

    def __init__(self, path, idempotent=True):
        self.path, self.idempotent = Path(path), idempotent

    def entries(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    def apply(self, operation_id, grant_id, amount):
        if self.idempotent and any(e['operation_id'] == operation_id for e in self.entries()):
            return
        with open(self.path, 'a') as log:
            log.write(json.dumps({'operation_id': operation_id, 'grant_id': grant_id, 'amount': amount}) + '\n')


class Observer:
    """Reads the Target only (PE-8). It never reads the owner's database, journal or outbox."""

    def __init__(self, target):
        self._target = target

    def count(self, operation_id):
        return sum(e['operation_id'] == operation_id for e in self._target.entries())

    def confirm(self, operation_id, window_closed=True):
        seen = self.count(operation_id)
        if seen == 1:
            return 'CONFIRMED'
        if seen > 1:
            return 'DIVERGED'
        return 'UNCONFIRMED' if window_closed else 'PENDING'


CRASH_POINTS = ('after_burn', 'after_commit', 'after_apply')


class Owner:
    def __init__(self, path, owner_id, verifiers, authority, target):
        self.path, self.owner_id = Path(path), owner_id
        self._verifiers = dict(verifiers)          # pinned by the host: key_id -> verify(grant)
        self.authority, self.target = authority, target
        with self._db() as db:
            db.executescript('''
              CREATE TABLE IF NOT EXISTS meta(id INTEGER PRIMARY KEY CHECK(id=1), authority_id TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS counter(resource TEXT PRIMARY KEY, value INTEGER NOT NULL);
              CREATE TABLE IF NOT EXISTS consumed(grant_id TEXT PRIMARY KEY, operation_id TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS operations(operation_id TEXT PRIMARY KEY, proposal_digest TEXT NOT NULL,
                                                    grant_id TEXT NOT NULL, result TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS journal(seq INTEGER PRIMARY KEY, kind TEXT NOT NULL,
                                                 operation_id TEXT NOT NULL, grant_id TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS outbox(operation_id TEXT PRIMARY KEY, grant_id TEXT NOT NULL,
                                                amount INTEGER NOT NULL, dispatched INTEGER NOT NULL);''')
            if db.execute('SELECT 1 FROM meta').fetchone() is None:
                db.execute('INSERT INTO meta VALUES (1, ?)', (authority.get()['authority_id'],))

    def _db(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        return _Closing(db)

    def value(self, resource):
        with self._db() as db:
            row = db.execute('SELECT value FROM counter WHERE resource = ?', (resource,)).fetchone()
        return row[0] if row else 0

    def journal(self):
        with self._db() as db:
            return db.execute('SELECT kind, operation_id, grant_id FROM journal ORDER BY seq').fetchall()

    # Commit ------------------------------------------------------------------------

    def commit(self, proposal_bytes, grant, now, *, crash=None):
        """Apply one increment at most once; return a receipt dict or raise Rejected."""
        proposal, digest = parse_proposal(proposal_bytes)
        self._check_grant_shape(grant)
        with self._db() as db:
            try:
                db.execute('BEGIN IMMEDIATE')
                prior = db.execute('SELECT proposal_digest, grant_id, result FROM operations WHERE operation_id = ?',
                                   (proposal['operation_id'],)).fetchone()
                if prior:
                    self._verify(grant)                   # D3: no stored answer to an unverified grant
                    if (prior[0], prior[1]) != (digest, grant['grant_id']):
                        raise Rejected('operation_conflict')
                    self._check_binding(proposal, digest, grant)
                    db.execute('ROLLBACK')
                    return dict(json.loads(prior[2]), status='ALREADY_COMMITTED')
                state = self._check(db, proposal, digest, grant, now)
                resource, operation_id, grant_id = proposal['resource'], proposal['operation_id'], grant['grant_id']
                value = proposal['precondition'] + proposal['amount']
                db.execute('INSERT OR REPLACE INTO counter VALUES (?, ?)', (resource, value))
                db.execute('INSERT INTO consumed VALUES (?, ?)', (grant_id, operation_id))
                db.execute('INSERT INTO journal(kind, operation_id, grant_id) VALUES (?, ?, ?)',
                           ('effect', operation_id, grant_id))
                db.execute('INSERT INTO outbox VALUES (?, ?, ?, 0)', (operation_id, grant_id, proposal['amount']))
                length = db.execute('SELECT count(*) FROM journal').fetchone()[0]
                receipt = {'operation_id': operation_id, 'grant_id': grant_id, 'proposal_digest': digest,
                           'value': value, 'journal_index': length}
                db.execute('INSERT INTO operations VALUES (?, ?, ?, ?)',
                           (operation_id, digest, grant_id, json.dumps(receipt)))
                # PE-6: burn before the local COMMIT. A crash between the two loses liveness, which
                # reconcile() restores, never safety.
                self.authority.update(burns=state['burns'] + [{'grant_id': grant_id, 'operation_id': operation_id,
                                                               'journal_index': length}],
                                      journal_length=length,
                                      time_floor=max(filter(None, [state['time_floor'], now.isoformat()])))
                if crash == 'after_burn':
                    raise RuntimeError('injected crash after burn, before COMMIT')
                db.execute('COMMIT')
            except BaseException:
                if db.in_transaction:
                    db.execute('ROLLBACK')
                raise
        if crash == 'after_commit':
            return dict(receipt, status='COMMITTED_LOCAL')
        self._dispatch(operation_id, crash=crash)
        return dict(receipt, status='DISPATCHED')

    def _check_grant_shape(self, grant):
        if (type(grant) is not dict or set(grant) != GRANT_FIELDS
                or not all(_is_name(grant[k]) for k in ('grant_id', 'issuer_key_id', 'owner_id', 'operation_id', 'resource'))
                or grant['profile'] != PROFILE or grant['verb'] != VERB or grant['max_uses'] != 1
                or type(grant['max_uses']) is not int or not _is_int(grant['revocation_epoch'], 0, 2 ** 62)
                or not all(type(grant[k]) is str for k in ('proposal_digest', 'not_before', 'expires_at', 'mac'))):
            raise Rejected('malformed_grant')

    def _verify(self, grant):
        verify = self._verifiers.get(grant['issuer_key_id'])
        if verify is None:
            raise Rejected('unknown_issuer_key')
        if not verify(grant):
            raise Rejected('grant_signature_invalid')

    def _check_binding(self, proposal, digest, grant):
        if not hmac.compare_digest(grant['proposal_digest'], digest):
            raise Rejected('proposal_digest_mismatch')
        if (grant['owner_id'], grant['operation_id'], grant['resource'], grant['verb']) != \
                (self.owner_id, proposal['operation_id'], proposal['resource'], proposal['verb']) \
                or proposal['owner_id'] != self.owner_id:
            raise Rejected('binding_mismatch')

    def _check(self, db, proposal, digest, grant, now):
        self._verify(grant)
        self._check_binding(proposal, digest, grant)
        state = self.authority.get()                      # raises authority_unreachable
        if state['authority_id'] != db.execute('SELECT authority_id FROM meta').fetchone()[0]:
            raise Rejected('authority_mismatch')
        if db.execute('SELECT count(*) FROM journal').fetchone()[0] < state['journal_length']:
            raise Rejected('state_regressed')
        if grant['revocation_epoch'] != state['epoch']:
            raise Rejected('revoked')
        try:
            not_before, expires_at = (datetime.fromisoformat(grant[k]) for k in ('not_before', 'expires_at'))
        except ValueError:
            raise Rejected('malformed_grant') from None
        if state['time_floor'] and now < datetime.fromisoformat(state['time_floor']):
            raise Rejected('clock_regressed')
        if now < not_before:
            raise Rejected('not_yet_valid')
        if now >= expires_at:
            raise Rejected('expired')
        if any(b['grant_id'] == grant['grant_id'] for b in state['burns']) or \
                db.execute('SELECT 1 FROM consumed WHERE grant_id = ?', (grant['grant_id'],)).fetchone():
            raise Rejected('grant_consumed')
        current = db.execute('SELECT value FROM counter WHERE resource = ?', (proposal['resource'],)).fetchone()
        if proposal['precondition'] != (current[0] if current else 0):
            raise Rejected('precondition_mismatch')
        return state

    # Dispatch and recovery ----------------------------------------------------------

    def _dispatch(self, operation_id, crash=None, apply=True):
        with self._db() as db:
            row = db.execute('SELECT grant_id, amount, dispatched FROM outbox WHERE operation_id = ?',
                             (operation_id,)).fetchone()
            if row and not row[2]:
                if apply:
                    self.target.apply(operation_id, row[0], row[1])
                if crash == 'after_apply':
                    raise RuntimeError('injected crash after the effect, before the outbox is marked')
                db.execute('UPDATE outbox SET dispatched = 1 WHERE operation_id = ?', (operation_id,))

    def reconcile(self, observer):
        """PE-9. Returns a report; changes state only where the Authority's burn record and the
        Observer agree that nothing happened. Anything else is DIVERGED and left for a human."""
        state = self.authority.get()
        with self._db() as db:
            if state['authority_id'] != db.execute('SELECT authority_id FROM meta').fetchone()[0]:
                raise Rejected('authority_mismatch')
            pending = [r[0] for r in db.execute('SELECT operation_id FROM outbox WHERE dispatched = 0 ORDER BY rowid')]
        # Re-dispatch only what the Observer has not seen; never rely on the Target's idempotency.
        seen = [op for op in pending if observer.count(op)]
        for operation_id in pending:
            self._dispatch(operation_id, apply=operation_id not in seen)
        report = {'dispatched': [op for op in pending if op not in seen], 'already_observed': seen,
                  'spent_no_effect': [], 'diverged': []}
        with self._db() as db:
            db.execute('BEGIN IMMEDIATE')
            local = {r[0] for r in db.execute('SELECT grant_id FROM consumed')}
            length = db.execute('SELECT count(*) FROM journal').fetchone()[0]
            for burn in state['burns']:
                if burn['grant_id'] in local:
                    continue
                if observer.count(burn['operation_id']) or burn['journal_index'] != length + 1:
                    report['diverged'].append(burn['grant_id'])
                    continue
                db.execute('INSERT INTO consumed VALUES (?, ?)', (burn['grant_id'], burn['operation_id']))
                db.execute('INSERT INTO journal(kind, operation_id, grant_id) VALUES (?, ?, ?)',
                           ('spent_no_effect', burn['operation_id'], burn['grant_id']))
                length += 1
                report['spent_no_effect'].append(burn['grant_id'])
            if report['diverged'] or length != state['journal_length']:
                db.execute('ROLLBACK')
                report['spent_no_effect'] = []
                report['status'] = 'DIVERGED'
            else:
                db.execute('COMMIT')
                report['status'] = 'RECONCILED'
        return report


def audit(journal, target_entries):
    """H6 (NC-18): compare the owner's journal with what the Target shows. Run by a reviewer who is
    neither the owner nor the Observer. Returns {'unrecorded': [...], 'unobserved': [...],
    'duplicated': [...]} of operation_ids; all empty means consistent."""
    recorded = [op for kind, op, _ in journal if kind == 'effect']
    seen = [e['operation_id'] for e in target_entries]
    return {'unrecorded': sorted(set(seen) - set(recorded)),
            'unobserved': sorted(set(recorded) - set(seen)),
            'duplicated': sorted({op for op in seen if seen.count(op) > 1})}


class _Closing:
    """sqlite3's own context manager commits but does not close; this closes."""

    def __init__(self, db):
        self.db = db

    def __enter__(self):
        return self.db

    def __exit__(self, *exc):
        self.db.close()
        return False


def backup(source, target):
    src, dst = sqlite3.connect(source), sqlite3.connect(target)
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()
