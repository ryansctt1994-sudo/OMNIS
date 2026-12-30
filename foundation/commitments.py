"""Offline Merkle commitments for Evidence 004 journals; no network or write authority."""
import hashlib
import json
import secrets
import sqlite3
from pathlib import Path
from reaudit import parse_body

ALGORITHM = 'omnis-merkle-sha256-v1'
ZERO = '0' * 64


def h(data):
    return hashlib.sha256(data).digest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False).encode()


def hex32(value):
    if not isinstance(value, str) or len(value) != 64:
        raise ValueError('expected 32-byte lowercase hex')
    b = bytes.fromhex(value)
    if b.hex() != value:
        raise ValueError('noncanonical hex')
    return b


def split(n):
    return 1 << ((n - 1).bit_length() - 1)


def leaf(event_hash, nonce):
    return h(b'\x00' + hex32(event_hash) + hex32(nonce))


def node(left, right):
    return h(b'\x01' + left + right)


def root(leaves):
    n = len(leaves)
    if n == 0:
        return h(b'')
    if n == 1:
        return leaves[0]
    k = split(n)
    return node(root(leaves[:k]), root(leaves[k:]))


def path(leaves, index):
    n = len(leaves)
    if type(index) is not int or not 0 <= index < n:
        raise ValueError('index out of range')
    if n == 1:
        return []
    k = split(n)
    if index < k:
        return path(leaves[:k], index) + [root(leaves[k:]).hex()]
    return path(leaves[k:], index - k) + [root(leaves[:k]).hex()]


def descriptor(leaves):
    return {'algorithm': ALGORITHM, 'size': len(leaves), 'root': root(leaves).hex()}


def commitment(desc):
    if set(desc) != {'algorithm', 'size', 'root'} or desc['algorithm'] != ALGORITHM or type(desc['size']) is not int or not 0 <= desc['size'] < 2**64:
        raise ValueError('invalid descriptor')
    return h(b'OMNIS-CHECKPOINT-v1\x00' + desc['size'].to_bytes(8, 'big') + hex32(desc['root'])).hex()


def verify_inclusion(desc, expected, index, event_hash, nonce, siblings):
    """Verify against an independently retained commitment; no truth claim."""
    try:
        if commitment(desc) != expected or type(index) is not int or not 0 <= index < desc['size'] or not isinstance(siblings, list) or len(siblings) > 64:
            return False
        it = iter(siblings)
        def rebuild(i, n):
            if n == 1:
                return leaf(event_hash, nonce)
            k = split(n)
            if i < k:
                child = rebuild(i, k)
                return node(child, hex32(next(it)))
            child = rebuild(i - k, n - k)
            return node(hex32(next(it)), child)
        result = rebuild(index, desc['size']).hex()
        sentinel = object()
        return result == desc['root'] and next(it, sentinel) is sentinel
    except (ValueError, TypeError, KeyError, StopIteration):
        return False


def journal_hashes(path, expected_head=None):
    """Read a consistent SQLite snapshot and verify the existing event chain."""
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    try:
        db.execute('BEGIN')
        previous, hashes = ZERO, []
        for i, row in enumerate(db.execute('SELECT seq,id,body,recorded_at,previous,hash FROM proposals ORDER BY seq'), 1):
            seq, id_, body, stamp, parent, event_hash = row
            value = parse_body(body)
            if seq != i or id_ != value['id'] or parent != previous or h(canonical([seq, value, stamp, parent])).hex() != event_hash:
                raise ValueError('invalid journal chain')
            hashes.append(event_hash)
            previous = event_hash
        if expected_head is not None and previous != expected_head:
            raise ValueError('journal head mismatch')
        return hashes
    finally:
        db.close()


def checkpoint(hashes):
    """Private manifest; preserve nonces or openings cannot be reproduced."""
    entries = [{'event_hash': v, 'nonce': secrets.token_hex(32)} for v in hashes]
    leaves = [leaf(e['event_hash'], e['nonce']) for e in entries]
    desc = descriptor(leaves)
    return {'descriptor': desc, 'commitment': commitment(desc), 'entries': entries}


def opening(manifest, index):
    entries = manifest['entries']
    leaves = [leaf(e['event_hash'], e['nonce']) for e in entries]
    desc = descriptor(leaves)
    if desc != manifest['descriptor'] or commitment(desc) != manifest['commitment']:
        raise ValueError('manifest mismatch')
    siblings = path(leaves, index)
    return {'index': index, **entries[index], 'siblings': siblings}
