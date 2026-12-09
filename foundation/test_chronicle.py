import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from contextlib import closing

import chronicle
from omnis import Ledger
from ledger_v2 import LedgerV2


def record(id='G001', revision=1, **extra):
    return dict(id=id, revision=revision, title='synthetic', status='provisional',
                provenance={'branch': 'test'}, **extra)


class ChronicleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'ledger.db'

    def populate(self, cls=LedgerV2):
        with closing(cls(self.path)) as ledger:
            ledger.put(record())
            ledger.put(record('H001', relations=[{'type': 'depends_on', 'target': 'G001'}]))
            ledger.put(record(revision=2))
            p = self.path.with_suffix('.json')
            p.write_text(json.dumps([record('G002')]))
            ledger.ingest(p)

    def test_legacy_guards_and_migration(self):
        self.populate(Ledger)
        with closing(sqlite3.connect(self.path)) as db:
            for table in ('records', 'reviews', 'imports', 'chronicle_guard'):
                for sql in (f'UPDATE {table} SET rowid=rowid', f'DELETE FROM {table}',
                            f'INSERT OR REPLACE INTO {table} SELECT * FROM {table}'):
                    with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError):
                        db.execute(sql)
        with closing(LedgerV2(self.path)) as ledger:
            self.assertEqual(len(ledger.history('G001')), 2)
            self.assertEqual(len(ledger.review_events()), 1)
            self.assertIsNone(ledger.review_events()[0]['recorded_at'])
            ledger.decide(ledger.review_events()[0]['event_id'], 'resolved', 'test', 'checked')
            self.assertFalse(ledger.review_queue())

    def test_v2_guards_all_conflict_modes(self):
        self.populate()
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('PRAGMA recursive_triggers=OFF')
            for table in ('records', 'imports', 'review_events', 'chronicle_guard'):
                for sql in (f'UPDATE {table} SET rowid=rowid', f'DELETE FROM {table}',
                            f'INSERT OR REPLACE INTO {table} SELECT * FROM {table}',
                            f'INSERT OR IGNORE INTO {table} SELECT * FROM {table}'):
                    with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError):
                        db.execute(sql)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute('INSERT OR REPLACE INTO records(rowid,id,revision,body,recorded_at) SELECT rowid,\'X001\',1,body,recorded_at FROM records LIMIT 1')
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute('INSERT OR REPLACE INTO review_events SELECT event_id+100,cause,cause_revision,affected,affected_revision,disposition,reviewer,rationale,recorded_at,policy FROM review_events LIMIT 1')

    def test_revisions_temporal_and_atomic(self):
        self.populate()
        with closing(LedgerV2(self.path)) as ledger:
            stamp = ledger.db.execute('SELECT recorded_at FROM records WHERE id=? AND revision=2', ('G001',)).fetchone()[0]
            self.assertEqual(len(ledger.history('G001')), 2)
            self.assertEqual(next(r for r in ledger.as_of(stamp) if r['id']=='G001')['revision'], 2)
            self.assertFalse(ledger.put(record(revision=2)))
            with self.assertRaises(ValueError):
                ledger.put_batch([record('G003'), record('G004', 2)])
            self.assertIsNone(ledger.get('G003'))
            self.assertTrue(ledger.put(record(revision=3)))

    def test_snapshot_and_privileged_rewrite(self):
        self.populate()
        expected = chronicle.snapshot(self.path)
        self.assertTrue(chronicle.verify_snapshot(self.path, expected))
        with closing(sqlite3.connect(self.path)) as db, db:
            name, sql = next(iter(chronicle.definitions('records')))
            db.execute('DROP TRIGGER ' + name)
            db.execute("UPDATE records SET body=replace(body,'synthetic','altered')")
            db.execute(sql)
        self.assertFalse(chronicle.verify_snapshot(self.path, expected))

    def test_missing_guard_refused(self):
        self.populate()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('DROP TRIGGER chronicle_records_update')
        with self.assertRaises(ValueError):
            LedgerV2(self.path)
        with self.assertRaises(ValueError):
            chronicle.snapshot(self.path)

    def test_import_corruption_refused(self):
        self.populate()
        with closing(sqlite3.connect(self.path)) as db, db:
            name, sql = next(iter(chronicle.definitions('imports')))
            db.execute('DROP TRIGGER ' + name)
            db.execute("UPDATE imports SET payload='changed'")
            db.execute(sql)
        with self.assertRaisesRegex(ValueError, 'import digest mismatch'):
            chronicle.snapshot(self.path)

    def test_snapshot_changes_on_append(self):
        self.populate()
        before = chronicle.snapshot(self.path)
        with closing(LedgerV2(self.path)) as ledger:
            ledger.put(record('G003'))
        self.assertFalse(chronicle.verify_snapshot(self.path, before))

    def test_concurrent_first_open(self):
        def worker(i):
            with closing(LedgerV2(self.path)) as ledger:
                return ledger.put(record(f'G{i:03}'))
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertTrue(all(pool.map(worker, range(1, 17))))
        with closing(LedgerV2(self.path)) as ledger:
            self.assertEqual(len(ledger.current()), 16)

    def test_adopt_pre_guard_v0(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('CREATE TABLE records(id TEXT, revision INTEGER, body TEXT NOT NULL, recorded_at TEXT NOT NULL, PRIMARY KEY(id,revision))')
            db.execute('INSERT INTO records VALUES(?,?,?,?)', ('G001',1,json.dumps(record()),'2020-01-01T00:00:00+00:00'))
        with closing(LedgerV2(self.path)) as ledger:
            self.assertEqual(ledger.get('G001')['title'], 'synthetic')
            self.assertTrue(ledger.put(record('G002')))


if __name__ == '__main__':
    unittest.main()
