import hashlib
import unittest
from commitments import checkpoint, descriptor, commitment, leaf, root
from consistency import extend, proof, verify


def hashes(n):
    return [hashlib.sha256(str(i).encode()).hexdigest() for i in range(n)]


class Tests(unittest.TestCase):
    def test_all_prefix_pairs(self):
        leaves = [leaf(x, '00'*32) for x in hashes(64)]
        for n in range(65):
            b = descriptor(leaves[:n])
            for m in range(n+1):
                a = descriptor(leaves[:m])
                p = proof(leaves[:n], m)
                self.assertTrue(verify(a, commitment(a), b, commitment(b), p), (m,n))
                self.assertLessEqual(len(p), n.bit_length()+1)
    def test_extensions_and_replay(self):
        a = checkpoint(hashes(3))
        b, p = extend(a, a['commitment'], hashes(9))
        self.assertEqual(a['entries'], b['entries'][:3])
        self.assertTrue(verify(a['descriptor'],a['commitment'],b['descriptor'],b['commitment'],p))
        self.assertEqual(extend(b,b['commitment'],hashes(9)), (b,[]))
        b['entries'][0]['nonce'] = '00'*32
        self.assertNotEqual(a['entries'][0],b['entries'][0])
    def test_prefix_rejections(self):
        a = checkpoint(hashes(3))
        for bad in [hashes(2), list(reversed(hashes(3))), ['ff'*32]+hashes(3)[1:], ['invalid']]:
            with self.assertRaises(ValueError): extend(a,a['commitment'],bad)
        with self.assertRaises(ValueError): extend(a,'00'*32,hashes(4))
    def test_malformed_proofs(self):
        a = checkpoint(hashes(5)); b,p = extend(a,a['commitment'],hashes(13))
        for bad in [p[:-1], p+['00'*32], ['ff'*32]+p[1:], None, ['bad']+p[1:]]:
            self.assertFalse(verify(a['descriptor'],a['commitment'],b['descriptor'],b['commitment'],bad))
        self.assertFalse(verify(b['descriptor'],b['commitment'],a['descriptor'],a['commitment'],p))
        self.assertFalse(verify(a['descriptor'],'00'*32,b['descriptor'],b['commitment'],p))
    def test_independent_randomization_not_consistent(self):
        a = checkpoint(hashes(3)); b = checkpoint(hashes(5))
        leaves = [leaf(e['event_hash'],e['nonce']) for e in b['entries']]
        self.assertFalse(verify(a['descriptor'],a['commitment'],b['descriptor'],b['commitment'],proof(leaves,3)))
    def test_empty_and_equal(self):
        a = checkpoint([]); b = checkpoint(hashes(1))
        self.assertTrue(verify(a['descriptor'],a['commitment'],b['descriptor'],b['commitment'],[]))
        self.assertFalse(verify(a['descriptor'],a['commitment'],b['descriptor'],b['commitment'],['00'*32]))
        fake = dict(a['descriptor'],root='ff'*32)
        self.assertFalse(verify(fake,commitment(fake),fake,commitment(fake),[]))
        c = checkpoint(hashes(1))
        self.assertFalse(verify(b['descriptor'],b['commitment'],c['descriptor'],c['commitment'],[]))
    def test_mutated_manifest(self):
        a=checkpoint(hashes(2)); a['entries'][0]['event_hash']='00'*32
        with self.assertRaises(ValueError): extend(a,a['commitment'],hashes(3))


if __name__ == '__main__': unittest.main()
