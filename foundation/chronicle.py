"""CHRONICLE 001: SQL mutation guards and externally retained snapshot digests."""
import hashlib
import hmac
import json
import sqlite3
from pathlib import Path

MARKER = 'chronicle_guard'
KEYS = {
    'records': (('id', 'revision'),),
    'reviews': (('cause', 'cause_revision', 'affected', 'affected_revision'),),
    'imports': (('sha256',),),
    'review_events': (('event_id',), ('cause', 'cause_revision', 'affected',
                                       'affected_revision', 'disposition')),
    MARKER: (('id',),),
}


def tables(version):
    if version not in (0, 2):
        raise ValueError('unsupported CHRONICLE ledger version')
    return ('records', 'reviews', 'imports', MARKER) + (('review_events',) if version == 2 else ())


def definitions(table):
    prefix = 'chronicle_' + table
    for action in ('UPDATE', 'DELETE'):
        name = prefix + '_' + action.lower()
        yield name, (f'CREATE TRIGGER {name} BEFORE {action} ON {table} '
                     "BEGIN SELECT RAISE(ABORT, 'CHRONICLE append-only'); END")
    # REPLACE can implicitly delete a conflicting row without firing DELETE
    # triggers when recursive_triggers is off. Check every unique key and rowid.
    conflicts = ['rowid = NEW.rowid']
    for key in KEYS[table]:
        conflicts.append('(' + ' AND '.join(f'{c} IS NEW.{c}' for c in key) + ')')
    name = prefix + '_insert'
    yield name, (f'CREATE TRIGGER {name} BEFORE INSERT ON {table} '
                 f'WHEN EXISTS (SELECT 1 FROM {table} WHERE ' + ' OR '.join(conflicts) + ') '
                 "BEGIN SELECT RAISE(ABORT, 'CHRONICLE conflicting insert'); END")


def install_table(db, table):
    for _, sql in definitions(table):
        db.execute(sql)


def check(db, version):
    expected = dict(pair for table in tables(version) for pair in definitions(table))
    actual = dict(db.execute("SELECT name,sql FROM sqlite_master WHERE type='trigger' AND name GLOB 'chronicle_*'"))
    if actual != expected or list(map(tuple, db.execute('SELECT * FROM chronicle_guard'))) != [(1, 1)]:
        raise ValueError('CHRONICLE guard schema mismatch')


def adopt(db, version):
    """Caller holds a write transaction. Adoption cannot authenticate old data."""
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (MARKER,)).fetchone():
        check(db, version)
        return
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND name GLOB 'chronicle_*'").fetchone():
        raise ValueError('CHRONICLE partial guard schema')
    db.execute('CREATE TABLE chronicle_guard(id INTEGER PRIMARY KEY CHECK(id=1), format INTEGER NOT NULL CHECK(format=1))')
    db.execute('INSERT INTO chronicle_guard VALUES(1,1)')
    for table in tables(version):
        install_table(db, table)
    check(db, version)


def snapshot(path):
    """Read-only exact logical snapshot; independently retain its digest.

    A legitimate append changes the digest. This is not a prefix proof.
    """
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    try:
        db.execute('BEGIN')
        version = db.execute('PRAGMA user_version').fetchone()[0]
        check(db, version)
        digest = hashlib.sha256(b'OMNIS-CHRONICLE-SNAPSHOT-v1\0')
        def feed(value):
            raw = json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(',', ':')).encode('ascii')
            digest.update(len(raw).to_bytes(8, 'big'))
            digest.update(raw)
        def typed(value):
            return ['blob', value.hex()] if isinstance(value, bytes) else [type(value).__name__, value]
        feed(version)
        for table in tables(version):
            columns = [r[1] for r in db.execute(f'PRAGMA table_info({table})')]
            feed([table, columns])
            for row in db.execute(f'SELECT * FROM {table} ORDER BY ' + ','.join(str(i+1) for i in range(len(columns)))):
                if table == 'imports':
                    key, _, payload = row
                    raw = payload.encode('utf-8') if isinstance(payload, str) else payload
                    if not isinstance(raw, bytes) or hashlib.sha256(raw).hexdigest() != key:
                        raise ValueError('CHRONICLE import digest mismatch')
                feed([typed(v) for v in row])
            feed(None)
        return digest.hexdigest()
    finally:
        db.close()


def verify_snapshot(path, expected):
    """Expected digest must come from a separately trusted source."""
    if not isinstance(expected, str) or len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
        raise ValueError('invalid expected CHRONICLE digest')
    return hmac.compare_digest(snapshot(path), expected)
