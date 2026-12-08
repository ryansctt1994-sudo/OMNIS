import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from commitments import checkpoint, opening, verify_inclusion, journal_hashes, canonical, root, leaf, node, h


def hashes(n):
    return [hashlib.sha256(str(i).encode()).hexdigest() for i in range(n)]


def valid(m, p):
    return verify_inclusion(m['descriptor'], m['commitment'], **p)


class Tests(unittest.TestCase):
    def test_empty_and_tree_shape(self):
        self.assertEqual(root([]), h(b''))
        a, b, c = [leaf(v, '00'*32) for v in hashes(3)]
        self.assertEqual(root([a,b,c]), node(node(a,b),c))
    def test_all_positions(self):
        for n in range(1,34):
            m = checkpoint(hashes(n))
            for i in range(n):
                self.assertTrue(valid(m, opening(m,i)))
    def test_tamper(self):
        m = checkpoint(hashes(5)); p = opening(m,2)
        for bad in [dict(p,index=3),dict(p,nonce='00'*32),dict(p,event_hash='11'*32),dict(p,siblings=p['siblings']+[None]),dict(p,siblings=p['siblings'][:-1])]:
            self.assertFalse(valid(m,bad))
        self.assertFalse(valid(dict(m,descriptor=dict(m['descriptor'],size=6)),p))
        self.assertFalse(valid(dict(m,commitment='00'*32),p))
    def test_order_and_randomness(self):
        a = checkpoint(hashes(3)); b = checkpoint(hashes(3))
        self.assertNotEqual(a['commitment'],b['commitment'])
        a['entries'].reverse()
        with self.assertRaises(ValueError): opening(a,0)
    def test_empty_and_bad_index(self):
        m = checkpoint([])
        with self.assertRaises(ValueError): opening(m,0)
        m = checkpoint(hashes(1))
        for i in [-1,1,True]:
            with self.assertRaises(ValueError): opening(m,i)
    def test_journal_binding(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'j.db'; value={'id':'demo'}; prev='0'*64; stamp='synthetic'
            event=h(canonical([1,value,stamp,prev])).hex()
            with sqlite3.connect(p) as db:
                db.execute('CREATE TABLE proposals(seq,id,body,recorded_at,previous,hash)')
                db.execute('INSERT INTO proposals VALUES(?,?,?,?,?,?)',(1,'demo',json.dumps(value),stamp,prev,event))
            before=p.read_bytes()
            self.assertEqual(journal_hashes(p,event),[event]); self.assertEqual(before,p.read_bytes())
            with self.assertRaises(ValueError): journal_hashes(p,prev)
            with sqlite3.connect(p) as db: db.execute("UPDATE proposals SET body='{}'")
            with self.assertRaises((ValueError,KeyError)): journal_hashes(p)


if __name__ == '__main__': unittest.main()
