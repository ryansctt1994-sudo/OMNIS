import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from omnis import Ledger
from ledger_v2 import LedgerV2
from evidence import Stage
from reaudit import Journal
from test_evidence import sample
from test_omnis import record


class HardeningTests(unittest.TestCase):
    def test_legacy_writer_after_migration(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'ledger.db'
            old = Ledger(path)
            try:
                old.put(record('G001'))
                new = LedgerV2(path)
                try:
                    with self.assertRaises(ValueError): Ledger(path)
                    with self.assertRaises(ValueError): old.put(record('G001', 2))
                    fixture = Path(d) / 'batch.json'
                    fixture.write_text(json.dumps([record('G002')]))
                    with self.assertRaises(ValueError): old.ingest(fixture)
                    self.assertIsNone(new.get('G002'))
                    self.assertEqual(len(new.history('G001')), 1)
                    self.assertTrue(new.put(record('G001', 2)))
                finally: new.close()
            finally: old.close()

    def test_stage_direct_mutation_rejected(self):
        s = Stage(':memory:')
        try:
            s.ingest([sample()], [])
            for sql in ('UPDATE staged SET body=\'{}\'', 'DELETE FROM staged', 'INSERT OR REPLACE INTO staged SELECT * FROM staged'):
                with self.assertRaises(sqlite3.DatabaseError): s.db.execute(sql)
                s.db.rollback()
            self.assertEqual(len(s.export()), 1)
        finally: s.close()

    def test_stage_tampered_replay_and_export(self):
        s = Stage(':memory:')
        try:
            s.ingest([sample()], [])
            s.db.execute('DROP TRIGGER staged_no_update')
            s.db.execute("UPDATE staged SET body='{}'")
            s.db.commit()
            with self.assertRaises(ValueError): s.ingest([sample()], [])
            with self.assertRaises(ValueError): s.export()
        finally: s.close()

    def test_journal_replace_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            source, dest = Path(d)/'stage.db', Path(d)/'journal.db'
            s = Stage(source); s.close()
            j = Journal(source, dest)
            try:
                # Synthetic SQL fixture isolates the trigger from proposal validation.
                j.db.execute('INSERT INTO proposals VALUES(?,?,?,?,?,?)', (1,'P1','{}','t','p','h'))
                j.db.commit()
                with self.assertRaises(sqlite3.DatabaseError):
                    j.db.execute('INSERT OR REPLACE INTO proposals SELECT * FROM proposals')
                j.db.rollback()
                self.assertEqual(j.db.execute('SELECT COUNT(*) FROM proposals').fetchone()[0], 1)
            finally: j.close()


if __name__ == '__main__': unittest.main()
