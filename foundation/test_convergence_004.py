"""PRAXIS-CONVERGENCE-001: independently constructed Merkle vectors and refusal controls."""
import hashlib
import unittest

import commitments as c
import consistency as s


def h(raw):
    return hashlib.sha256(raw).digest()


EVENTS = [bytes([i + 1]).hex() * 32 for i in range(17)]
NONCES = [bytes([i + 33]).hex() * 32 for i in range(17)]
LEAVES = [h(b'\x00' + bytes.fromhex(e + n)) for e, n in zip(EVENTS, NONCES)]
A, B, C, D, E = LEAVES[:5]
AB = h(b'\x01' + A + B)
CD = h(b'\x01' + C + D)
OLD = h(b'\x01' + AB + C)
NEW = h(b'\x01' + h(b'\x01' + AB + CD) + E)


def desc(size, root):
    return {'algorithm': 'omnis-merkle-sha256-v1', 'size': size, 'root': root.hex()}


def anchor(size, root):
    return h(b'OMNIS-CHECKPOINT-v1\x00' + size.to_bytes(8, 'big') + root).hex()


class MerkleInheritanceTests(unittest.TestCase):
    def inclusion(self, index=2, event=None, nonce=None, siblings=None, expected=None):
        return c.verify_inclusion(desc(5, NEW), anchor(5, NEW) if expected is None else expected,
                                  index, EVENTS[2] if event is None else event,
                                  NONCES[2] if nonce is None else nonce,
                                  [D.hex(), AB.hex(), E.hex()] if siblings is None else siblings)

    def consistency(self, old=OLD, new=NEW, siblings=None):
        return s.verify(desc(3, old), anchor(3, old), desc(5, new), anchor(5, new),
                        [C.hex(), D.hex(), AB.hex(), E.hex()] if siblings is None else siblings)

    def test_independent_hash_domains_and_anchors(self):
        self.assertEqual([c.leaf(e, n) for e, n in zip(EVENTS, NONCES)], LEAVES)
        self.assertEqual(c.root(LEAVES[:3]), OLD)
        self.assertEqual(c.root(LEAVES[:5]), NEW)
        self.assertEqual(c.commitment(desc(5, NEW)), anchor(5, NEW))

    def test_fixed_inclusion_vector(self):
        self.assertEqual(c.path(LEAVES[:5], 2), [D.hex(), AB.hex(), E.hex()])
        self.assertTrue(self.inclusion())

    def test_every_index_small_trees(self):
        for size in range(1, 18):
            tree = LEAVES[:size]
            d = c.descriptor(tree)
            for index in range(size):
                with self.subTest(size=size, index=index):
                    p = c.path(tree, index)
                    self.assertLessEqual(len(p), (size - 1).bit_length())
                    self.assertTrue(c.verify_inclusion(d, c.commitment(d), index,
                                                       EVENTS[index], NONCES[index], p))

    def test_wrong_leaf_nonce_or_anchor_refused(self):
        self.assertFalse(self.inclusion(event=EVENTS[1]))
        self.assertFalse(self.inclusion(nonce=NONCES[1]))
        self.assertFalse(self.inclusion(expected='ff' * 32))

    def test_wrong_index_and_type_refused(self):
        for index in (0, 1, 3, 4, -1, 5, True, 2.0, '2'):
            with self.subTest(index=index):
                self.assertFalse(self.inclusion(index=index))

    def test_inclusion_proof_shape_and_order(self):
        p = [D.hex(), AB.hex(), E.hex()]
        for bad in (p[:-1], p + ['00' * 32], [p[1], p[0], p[2]],
                    ['g' * 64] + p[1:], [p[0].upper()] + p[1:]):
            with self.subTest(bad=bad):
                self.assertFalse(self.inclusion(siblings=bad))

    def test_fixed_consistency_vector(self):
        self.assertEqual(s.proof(LEAVES[:5], 3), [C.hex(), D.hex(), AB.hex(), E.hex()])
        self.assertTrue(self.consistency())

    def test_recomputed_old_root_must_match(self):
        changed = h(b'\x01' + AB + D)
        self.assertFalse(self.consistency(old=changed))

    def test_recomputed_new_root_must_match(self):
        changed = h(b'\x01' + h(b'\x01' + AB + CD) + A)
        self.assertFalse(self.consistency(new=changed))

    def test_consistency_proof_shape_and_order(self):
        p = [C.hex(), D.hex(), AB.hex(), E.hex()]
        for bad in (p[:-1], p + ['00' * 32], [p[1], p[0], p[2], p[3]],
                    ['bad'] + p[1:]):
            with self.subTest(bad=bad):
                self.assertFalse(self.consistency(siblings=bad))

    def test_same_size_empty_and_reverse(self):
        empty = h(b'')
        self.assertTrue(s.verify(desc(0, empty), anchor(0, empty), desc(5, NEW), anchor(5, NEW), []))
        self.assertTrue(s.verify(desc(5, NEW), anchor(5, NEW), desc(5, NEW), anchor(5, NEW), []))
        self.assertFalse(s.verify(desc(5, NEW), anchor(5, NEW), desc(3, OLD), anchor(3, OLD), []))
        self.assertFalse(s.verify(desc(0, A), anchor(0, A), desc(5, NEW), anchor(5, NEW), []))

    def test_outer_commitment_binding(self):
        p = [C.hex(), D.hex(), AB.hex(), E.hex()]
        self.assertFalse(s.verify(desc(3, OLD), '00' * 32, desc(5, NEW), anchor(5, NEW), p))
        self.assertFalse(s.verify(desc(3, OLD), anchor(3, OLD), desc(5, NEW), '00' * 32, p))


if __name__ == '__main__':
    unittest.main()
