"""PRAXIS-CONVERGENCE-001: ZOREL golden-receipt discipline applied to CHRONICLE."""
from contextlib import closing
import hashlib
from pathlib import Path
import sqlite3
import tempfile
import unittest

import chronicle


GOLDEN = '7db9be0303c55be351dd30db0b640c3c5942df956ef9cad759855df9acd32d3a'
SCHEMA = '''
CREATE TABLE records(id TEXT, revision INTEGER, body TEXT NOT NULL, recorded_at TEXT NOT NULL, PRIMARY KEY(id, revision));
CREATE TABLE reviews(cause TEXT, cause_revision INTEGER, affected TEXT, affected_revision INTEGER, PRIMARY KEY(cause,cause_revision,affected,affected_revision));
CREATE TABLE imports(sha256 TEXT PRIMARY KEY, name TEXT NOT NULL, payload TEXT NOT NULL);
'''
ROW = ('G1', 1, '{"title":"synthetic"}', '2026-01-01T00:00:00Z')
ROW2 = ('G2', 1, '{"title":"second"}', '2026-01-01T00:00:01Z')


class SnapshotInheritanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'ledger.db'
        self.make(self.path, [ROW])

    def make(self, path, rows):
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript(SCHEMA)
            db.execute('BEGIN IMMEDIATE')
            chronicle.adopt(db, 0)
            db.executemany('INSERT INTO records VALUES(?,?,?,?)', rows)

    def write(self, sql, args=()):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(sql, args)

    def test_fixed_snapshot_golden(self):
        self.assertEqual(chronicle.snapshot(self.path), GOLDEN)
        self.assertTrue(chronicle.verify_snapshot(self.path, GOLDEN))

    def test_repeated_snapshot_does_not_modify_database(self):
        before = self.path.read_bytes()
        self.assertEqual(chronicle.snapshot(self.path), chronicle.snapshot(self.path))
        self.assertEqual(self.path.read_bytes(), before)

    def test_logical_snapshot_independent_of_insertion_order(self):
        self.write('INSERT INTO records VALUES(?,?,?,?)', ROW2)
        other = Path(self.tmp.name) / 'other.db'
        self.make(other, [ROW2, ROW])
        self.assertEqual(chronicle.snapshot(self.path), chronicle.snapshot(other))

    def test_append_invalidates_old_snapshot(self):
        self.write('INSERT INTO records VALUES(?,?,?,?)', ROW2)
        self.assertFalse(chronicle.verify_snapshot(self.path, GOLDEN))
        self.assertTrue(chronicle.verify_snapshot(self.path, chronicle.snapshot(self.path)))

    def test_independently_retained_digest_refuses_different_body(self):
        other = Path(self.tmp.name) / 'other.db'
        self.make(other, [(ROW[0], ROW[1], '{}', ROW[3])])
        self.assertFalse(chronicle.verify_snapshot(other, GOLDEN))

    def test_wrong_and_malformed_digests_refused(self):
        self.assertFalse(chronicle.verify_snapshot(self.path, '0' * 64))
        for bad in (None, '', GOLDEN.upper(), 'g' * 64, GOLDEN + '0'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                chronicle.verify_snapshot(self.path, bad)

    def test_missing_guard_refused(self):
        self.write('DROP TRIGGER chronicle_records_update')
        with self.assertRaisesRegex(ValueError, 'guard schema mismatch'):
            chronicle.snapshot(self.path)

    def test_bad_import_digest_refused(self):
        self.write('INSERT INTO imports VALUES(?,?,?)', ('0' * 64, 'synthetic', 'payload'))
        with self.assertRaisesRegex(ValueError, 'import digest mismatch'):
            chronicle.snapshot(self.path)

    def test_blob_and_text_payload_have_distinct_snapshot_identity(self):
        other = Path(self.tmp.name) / 'other.db'
        self.make(other, [ROW])
        key = hashlib.sha256(b'payload').hexdigest()
        self.write('INSERT INTO imports VALUES(?,?,?)', (key, 'synthetic', 'payload'))
        with closing(sqlite3.connect(other)) as db, db:
            db.execute('INSERT INTO imports VALUES(?,?,?)', (key, 'synthetic', b'payload'))
        self.assertNotEqual(chronicle.snapshot(self.path), chronicle.snapshot(other))

    def test_coordinated_rollback_remains_a_known_limit(self):
        old = Path(self.tmp.name) / 'old.db'
        old.write_bytes(self.path.read_bytes())
        self.write('INSERT INTO records VALUES(?,?,?,?)', ROW2)
        newer = chronicle.snapshot(self.path)
        self.path.write_bytes(old.read_bytes())
        self.assertFalse(chronicle.verify_snapshot(self.path, newer))
        # The old store plus the old reference agree. This does not prove freshness.
        self.assertTrue(chronicle.verify_snapshot(self.path, GOLDEN))


if __name__ == '__main__':
    unittest.main()
