"""Append-only extensions of OMNIS Evidence 005 commitments; offline only."""
import secrets
from commitments import commitment, descriptor, hex32, leaf, node, root, split, journal_hashes


def manifest_leaves(manifest, expected):
    if set(manifest) != {'descriptor', 'commitment', 'entries'} or manifest['commitment'] != expected:
        raise ValueError('manifest identity mismatch')
    entries = manifest['entries']
    if not isinstance(entries, list) or any(not isinstance(e, dict) or set(e) != {'event_hash', 'nonce'} for e in entries):
        raise ValueError('invalid entries')
    leaves = [leaf(e['event_hash'], e['nonce']) for e in entries]
    if descriptor(leaves) != manifest['descriptor'] or commitment(manifest['descriptor']) != expected:
        raise ValueError('manifest integrity failure')
    return leaves


def proof(leaves, size):
    if type(size) is not int or not 0 <= size <= len(leaves):
        raise ValueError('invalid prefix size')
    if size == 0:
        return []
    def sub(m, items, known):
        if m == len(items):
            return [] if known else [root(items).hex()]
        k = split(len(items))
        if m <= k:
            return sub(m, items[:k], known) + [root(items[k:]).hex()]
        return sub(m-k, items[k:], False) + [root(items[:k]).hex()]
    return sub(size, leaves, True)


def verify(old, old_expected, new, new_expected, siblings):
    """Reconstruct both roots against separately retained outer commitments."""
    try:
        if commitment(old) != old_expected or commitment(new) != new_expected:
            return False
        m, n = old['size'], new['size']
        if m > n or not isinstance(siblings, list) or len(siblings) > 65:
            return False
        if m == n:
            return not siblings and old == new and (m != 0 or old['root'] == root([]).hex())
        if m == 0:
            return not siblings and old['root'] == root([]).hex()
        it = iter(siblings)
        def rebuild(a, b, known):
            if a == b:
                x = hex32(old['root']) if known else hex32(next(it))
                return x, x
            k = split(b)
            if a <= k:
                x, y = rebuild(a, k, known)
                return x, node(y, hex32(next(it)))
            x, y = rebuild(a-k, b-k, False)
            left = hex32(next(it))
            return node(left, x), node(left, y)
        a, b = rebuild(m, n, True)
        sentinel = object()
        return a.hex() == old['root'] and b.hex() == new['root'] and next(it, sentinel) is sentinel
    except (ValueError, TypeError, KeyError, StopIteration, AttributeError):
        return False


def extend(manifest, expected, hashes):
    """Preserve original nonces and reject changed, missing or reordered prefixes."""
    manifest_leaves(manifest, expected)
    hashes = list(hashes)
    for v in hashes:
        hex32(v)
    old = manifest['entries']
    if len(hashes) < len(old) or hashes[:len(old)] != [e['event_hash'] for e in old]:
        raise ValueError('journal prefix changed')
    entries = [dict(e) for e in old] + [{'event_hash': v, 'nonce': secrets.token_hex(32)} for v in hashes[len(old):]]
    leaves = [leaf(e['event_hash'], e['nonce']) for e in entries]
    desc = descriptor(leaves)
    result = {'descriptor': desc, 'commitment': commitment(desc), 'entries': entries}
    siblings = proof(leaves, len(old))
    if not verify(manifest['descriptor'], expected, desc, result['commitment'], siblings):
        raise ValueError('internal consistency verification failed')
    return result, siblings


def extend_journal(manifest, expected, path, expected_head=None):
    return extend(manifest, expected, journal_hashes(path, expected_head))
