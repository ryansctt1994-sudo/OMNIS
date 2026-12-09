"""CHRONICLE continuity (Mandate TASK 004): append-order hash chains, checkpoints and
historical prefix consistency for a guarded ledger. Read-only; standard library only.

A checkpoint records, for each protected table, the number of rows and the head of a hash
chain over those rows in append (rowid) order. `verify` recomputes the chains of the current
store and checks that every table still begins with exactly the checkpointed prefix.

What a result can and cannot say:
- PREFIX_CONSISTENT means the store extends the supplied checkpoint. It does not mean the
  store is current. If the store and every checkpoint the verifier is given are rolled back
  together (C13), the verifier sees an older but self-consistent history and reports it
  consistent. Hashes agreeing is not rollback resistance.
- A rollback is detectable only against a checkpoint newer than the restored state, held
  where the party able to roll back the store cannot roll it back too. This module cannot
  check where a checkpoint was held or when it was made. Every report says so.
"""
import hashlib
import json
import sqlite3
from pathlib import Path

import chronicle

FORMAT = 'omnis-chronicle-continuity-v1'
DOMAIN = b'OMNIS-CHRONICLE-CHAIN-v1\x00'
HEX = frozenset('0123456789abcdef')

NOT_ESTABLISHED = {
    'freshness': 'NOT_ESTABLISHED',
    'rollback_resistance': 'NOT_ESTABLISHED',
    'checkpoint_custody': 'NOT_ESTABLISHED',
    'authenticity': 'NOT_ESTABLISHED',
}
ASSUMPTIONS = (
    'The retained checkpoint was produced from this store at some earlier time; its age and its holder are not verified.',
    'A rollback newer than every supplied checkpoint is undetectable (C13: store and anchor rolled back together).',
    'Rows are ordered by rowid. SQLite does not promise that VACUUM keeps rowids, so a renumbering that reorders rows reports FORKED (fails closed).',
    'Guards are checked on open; a privileged writer who rebuilds the history and all checkpoints the verifier sees is not detected.',
)


def _encode(value):
    raw = json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(',', ':')).encode('ascii')
    return len(raw).to_bytes(8, 'big') + raw


def _typed(value):
    if isinstance(value, bytes):
        return ['blob', value.hex()]
    if isinstance(value, float):
        return ['real', value.hex()]  # exact, and never NaN-ambiguous
    return [type(value).__name__, value]


def _genesis(table, columns):
    return hashlib.sha256(DOMAIN + _encode([FORMAT, table, columns])).hexdigest()


def _link(previous, row):
    return hashlib.sha256(DOMAIN + bytes.fromhex(previous) + _encode([_typed(v) for v in row])).hexdigest()


def _open(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    db.execute('BEGIN')
    return db


def _chains(db, stops=None):
    """Per protected table: length, head, and the head after `stops[table]` rows (None if short)."""
    version = db.execute('PRAGMA user_version').fetchone()[0]
    chronicle.check(db, version)
    result = {}
    for table in chronicle.tables(version):
        columns = [r[1] for r in db.execute(f'PRAGMA table_info({table})')]
        head, length = _genesis(table, columns), 0
        want = (stops or {}).get(table)
        at_stop = head if want == 0 else None
        for row in db.execute(f'SELECT {",".join(columns)} FROM {table} ORDER BY rowid'):
            head = _link(head, row)
            length += 1
            if length == want:
                at_stop = head
        result[table] = {'length': length, 'head': head, 'head_at_checkpoint': at_stop}
    return version, result


def checkpoint(path):
    """Current lengths and heads. Retain the result outside the operator's rollback domain."""
    db = _open(path)
    try:
        version, chains = _chains(db)
    finally:
        db.close()
    return {'format': FORMAT, 'user_version': version,
            'tables': {t: {'length': c['length'], 'head': c['head']} for t, c in chains.items()}}


def _well_formed(retained):
    if type(retained) is not dict or set(retained) != {'format', 'user_version', 'tables'}:
        return False
    if retained['format'] != FORMAT or type(retained['user_version']) is not int:
        return False
    tables = retained['tables']
    if type(tables) is not dict or not tables:
        return False
    for name, entry in tables.items():
        if type(name) is not str or type(entry) is not dict or set(entry) != {'length', 'head'}:
            return False
        if type(entry['length']) is not int or entry['length'] < 0:
            return False
        head = entry['head']
        if type(head) is not str or len(head) != 64 or not set(head) <= HEX:
            return False
    return True


def verify(path, retained):
    """Compare the store with an independently retained checkpoint. Never modifies the store."""
    report = {'format': FORMAT, **NOT_ESTABLISHED, 'assumptions': list(ASSUMPTIONS)}
    if not _well_formed(retained):
        return {**report, 'status': 'REFUSED', 'reason': 'MALFORMED'}
    db = _open(path)
    try:
        stops = {t: e['length'] for t, e in retained['tables'].items()}
        version, chains = _chains(db, stops)
    except ValueError as exc:  # guard schema missing, altered or unsupported
        return {**report, 'status': 'REFUSED', 'reason': 'GUARD_SCHEMA', 'detail': str(exc)}
    finally:
        db.close()
    report['current'] = {'user_version': version,
                         'tables': {t: {'length': c['length'], 'head': c['head']} for t, c in chains.items()}}
    if version < retained['user_version']:
        return {**report, 'status': 'REFUSED', 'reason': 'REGRESSED', 'detail': 'schema version is older than the checkpoint'}
    for table, entry in sorted(retained['tables'].items()):
        if table not in chains:
            return {**report, 'status': 'REFUSED', 'reason': 'FORKED', 'detail': f'{table}: table no longer protected'}
        current = chains[table]
        if current['length'] < entry['length']:
            return {**report, 'status': 'REFUSED', 'reason': 'REGRESSED',
                    'detail': f"{table}: {current['length']} rows, checkpoint has {entry['length']}"}
        if current['head_at_checkpoint'] != entry['head']:
            return {**report, 'status': 'REFUSED', 'reason': 'FORKED',
                    'detail': f"{table}: first {entry['length']} rows differ from the checkpoint"}
    report['appended_since_checkpoint'] = {t: chains[t]['length'] - e['length'] for t, e in sorted(retained['tables'].items())}
    report['tables_not_covered'] = sorted(set(chains) - set(retained['tables']))
    return {**report, 'status': 'PREFIX_CONSISTENT'}
