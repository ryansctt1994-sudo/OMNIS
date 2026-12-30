import itertools
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from omnis import Ledger
from ledger_v2 import LedgerV2, reverse_index, reachable
from test_omnis import record


def obligations(ledger):
    return [(r['cause'],r['cause_revision'],r['affected'],r['affected_revision']) for r in ledger.review_queue()]


class V2Tests(unittest.TestCase):
    def setUp(self):
        self.ledger = LedgerV2(':memory:')
    def tearDown(self):
        self.ledger.close()
    def test_permutations(self):
        batch = [record('G001',2),record('H001',edges=[('depends_on','G001')]),record('H002',edges=[('derived_from','H001')])]
        for order in itertools.permutations(batch):
            with self.subTest(order=[r['id'] for r in order]):
                db = LedgerV2(':memory:')
                try:
                    db.put(record('G001'))
                    db.put_batch(order)
                    self.assertEqual(obligations(db), [('G001',2,'H001',1),('G001',2,'H002',1),('H001',1,'H002',1)])
                finally:
                    db.close()
    def test_late_source(self):
        self.ledger.put(record('H001',edges=[('depends_on','G001')]))
        self.assertEqual(len(self.ledger.unresolved()),1)
        self.ledger.put(record('G001'))
        self.assertEqual(obligations(self.ledger),[('G001',1,'H001',1)])
        self.assertEqual(self.ledger.unresolved(),[])
    def test_net_revision_and_removed_edge(self):
        self.ledger.put_batch([record('G001'),record('H001',edges=[('depends_on','G001')])])
        self.ledger.put_batch([record('G001',2),record('G001',3),record('H001',2)])
        self.assertEqual(obligations(self.ledger),[('G001',1,'H001',1)])
        self.assertEqual(len(self.ledger.history('G001')),3)
    def test_decision_and_reopen(self):
        self.ledger.put_batch([record('G001'),record('H001',edges=[('depends_on','G001')])])
        event = self.ledger.review_queue()[0]['event_id']
        self.ledger.decide(event,'resolved','tester','checked exact revision')
        self.assertEqual(self.ledger.review_queue(),[])
        with self.assertRaises(ValueError):
            self.ledger.decide(event,'dismissed','tester','duplicate decision')
        self.ledger.put(record('G001',2))
        self.assertEqual(obligations(self.ledger),[('G001',2,'H001',1)])
        self.assertEqual([e['disposition'] for e in self.ledger.review_events()],['pending','resolved','pending'])
    def test_temporal(self):
        r=record('G001'); r['valid_time']={'from':'2020-01-01T00:00:00Z','to':'2021-01-01T00:00:00Z'}
        with patch('ledger_v2.now',return_value='2022-01-01T00:00:00+00:00'):
            self.ledger.put_batch([r,record('G002')])
        with patch('ledger_v2.now',return_value='2023-01-01T00:00:00+00:00'):
            self.ledger.put(dict(r,revision=2,title='corrected'))
        self.assertEqual(self.ledger.as_of('2022-06-01T00:00:00Z')[0]['revision'],1)
        self.assertEqual(self.ledger.as_of('2024-01-01T00:00:00Z','2020-06-01T00:00:00Z')[0]['revision'],2)
        self.assertEqual(len(self.ledger.as_of('2024-01-01T00:00:00Z','2020-06-01T00:00:00Z')),1)
        self.assertEqual(self.ledger.as_of('2024-01-01T00:00:00Z','2021-01-01T00:00:00Z'),[])
    def test_atomic_and_validation(self):
        for bad in [record('G002',2),record('G002',edges=[('unknown','G001')]),dict(record('G002'),valid_time={'from':'2020-01-01','to':None})]:
            with self.assertRaises(ValueError):
                self.ledger.put_batch([record('G001'),bad])
            self.assertEqual(self.ledger.current(),[])
            self.assertEqual(self.ledger.review_events(),[])
        self.assertEqual(self.ledger.put_batch([record('G001'),record('G001')]),1)
        with self.assertRaises(ValueError):
            self.ledger.put_batch([record('G002'),dict(record('G001'),title='collision')])
        self.assertIsNone(self.ledger.get('G002'))
    def test_ingest_raw_and_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'delta.json'
            raw=json.dumps({'new_records':{'seeds':[{'id':'G001','title':'source','status':'provisional'}]},'external_proposals':[record('AR:H030',branch='Aristotle')]}).encode()+b'\n'
            p.write_bytes(raw)
            with self.assertRaises(ValueError):
                self.ledger.ingest(p)
            self.assertEqual(self.ledger.ingest(p,'genesis'),2)
            self.assertEqual(self.ledger.ingest(p,'genesis'),0)
            self.assertEqual(self.ledger.db.execute('SELECT payload FROM imports').fetchone()[0],raw)
            self.assertEqual(self.ledger.get('AR:H030')['provenance']['branch'],'Aristotle')
            p.write_text(json.dumps({'new_records':{},'external_proposals':[{'id':'AR:H031','title':'missing','status':'provisional'}]}))
            with self.assertRaises(ValueError):
                self.ledger.ingest(p,'genesis')
    def test_legacy_migration(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'ledger.db'; old=Ledger(p)
            old.put(record('G001'));old.put(record('H001',edges=[('depends_on','G001')]));old.put(record('G001',2));old.close()
            for _ in range(2):
                new=LedgerV2(p)
                self.assertEqual(obligations(new),[('G001',2,'H001',1)])
                self.assertIsNone(new.review_events()[0]['recorded_at'])
                self.assertEqual(len(new.history('G001')),2)
                new.close()
    def test_differential_graphs(self):
        rng=random.Random(717)
        for cyclic in (False,True):
            old=Ledger(':memory:')
            try:
                ids=[f'G{i:03d}' for i in range(40)]
                for i,id in enumerate(ids):
                    pool=ids if cyclic else ids[:i]
                    old.put(record(id,edges=[('depends_on',x) for x in pool if x!=id and rng.random()<.12]))
                graph=reverse_index(old.current())
                for id in ids:
                    self.assertEqual(reachable(graph,id),old.affected(id))
            finally:
                old.close()


if __name__=='__main__':
    unittest.main()
