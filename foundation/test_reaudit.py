import sqlite3
import tempfile
import unittest
from pathlib import Path
from reaudit import Journal, digest, ZERO
import json


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.source = Path(self.tmp.name)/'stage.db'
        self.dest = Path(self.tmp.name)/'journal.db'
        self.target = {'subject':'X1'}
        self.d = digest(self.target)
        with sqlite3.connect(self.source) as db:
            db.execute('CREATE TABLE staged(kind,namespace,id,digest,body)')
            db.execute('INSERT INTO staged VALUES(?,?,?,?,?)',('correction','demo','C1',self.d,json.dumps(self.target)))
        self.j = Journal(self.source,self.dest)
        self.p = dict(id='P1',namespace='demo',correction_id='C1',staged_digest=self.d,subject='X1',historical_revision=None,candidate_snapshot='S1',source='synthetic',locator='paragraph 2',observation='New observation',recommendation='reconsider',actor='reported reviewer',source_access='text excerpt')
    def tearDown(self):
        self.j.close()
        self.tmp.cleanup()
    def test_replay_and_chain(self):
        self.assertEqual(self.j.verify(),ZERO)
        self.assertTrue(self.j.propose(self.p)); head=self.j.verify()
        self.assertFalse(self.j.propose(self.p)); self.assertEqual(self.j.verify(head),head)
        self.j.propose(dict(self.p,id='P2'))
        with self.assertRaises(ValueError): self.j.verify(head)
    def test_collision(self):
        self.j.propose(self.p)
        with self.assertRaises(ValueError): self.j.propose(dict(self.p,observation='other'))
        self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM proposals').fetchone()[0],1)
    def test_bad_binding(self):
        for p in [dict(self.p,subject='X2'),dict(self.p,staged_digest=ZERO),dict(self.p,correction_id='C2')]:
            with self.assertRaises(ValueError): self.j.propose(p)
    def test_no_promotion(self):
        for p in [dict(self.p,recommendation='accepted'),dict(self.p,historical_revision=1),dict(self.p,grade='V5')]:
            with self.assertRaises(ValueError): self.j.propose(p)
    def test_append_only_and_read_only(self):
        self.j.propose(self.p)
        for q in ['DELETE FROM proposals','UPDATE proposals SET body=\'{}\'']:
            with self.assertRaises(sqlite3.DatabaseError): self.j.db.execute(q)
        with self.assertRaises(sqlite3.DatabaseError): self.j.stage.execute('DELETE FROM staged')
        with self.assertRaises(ValueError): Journal(self.source,self.source)
    def test_tamper_detection(self):
        self.j.propose(self.p); head=self.j.verify()
        self.j.db.execute('DROP TRIGGER no_update')
        self.j.db.execute("UPDATE proposals SET body='{}'"); self.j.db.commit()
        with self.assertRaises((ValueError,KeyError)): self.j.verify(head)

if __name__=='__main__': unittest.main()
