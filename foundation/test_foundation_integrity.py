"""Increment 001 regression tests: stored-byte binding, temporal prefix, schema gating."""
from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from commitments import journal_hashes
from evidence import Stage
from ledger_v2 import LedgerV2
from omnis import Ledger
from reaudit import Journal, digest
from test_evidence import sample
from test_omnis import record


def proposal(**changes):
    target = {'subject': 'X1'}
    return dict(dict(id='P1', namespace='demo', correction_id='C1', staged_digest=digest(target),
                     subject='X1', historical_revision=None, candidate_snapshot='S1',
                     source='synthetic', locator='p2', observation='original observation',
                     recommendation='reconsider', actor='reported reviewer',
                     source_access='synthetic excerpt'), **changes)


class JournalBodyBindingTests(unittest.TestCase):
    """I-001: a verified chain must bind the stored bytes, not only a parsed value."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        source, self.path = Path(self.tmp.name) / 'stage.db', Path(self.tmp.name) / 'journal.db'
        with closing(sqlite3.connect(source)) as db, db:
            db.execute('CREATE TABLE staged(kind,namespace,id,digest,body)')
            db.execute('INSERT INTO staged VALUES(?,?,?,?,?)', ('correction', 'demo', 'C1',
                       digest({'subject': 'X1'}), json.dumps({'subject': 'X1'})))
        self.j = Journal(source, self.path)
        self.j.propose(proposal())
        self.head = self.j.verify()
        self.body = self.j.db.execute('SELECT body FROM proposals').fetchone()[0]
        self.j.db.execute('DROP TRIGGER no_update')

    def tearDown(self):
        self.j.close()
        self.tmp.cleanup()

    def rewrite(self, body):
        self.j.db.execute('UPDATE proposals SET body=?', (body,))
        self.j.db.commit()

    def test_untouched_journal_still_verifies(self):
        self.assertEqual(self.j.verify(self.head), self.head)
        self.assertEqual(len(journal_hashes(self.path, self.head)), 1)

    def test_duplicate_key_shadowing_rejected(self):
        # Python keeps the last duplicate, so the digest still matches; a first-wins
        # reader or a person inspecting the row would see the forged text.
        self.rewrite('{"observation": "FORGED", ' + self.body[1:])
        with self.assertRaises(ValueError): self.j.verify(self.head)
        with self.assertRaises(ValueError): journal_hashes(self.path, self.head)

    def test_reformatted_body_rejected(self):
        self.rewrite(json.dumps(json.loads(self.body), indent=1))
        with self.assertRaises(ValueError): self.j.verify(self.head)
        with self.assertRaises(ValueError): journal_hashes(self.path, self.head)

    def test_malformed_bodies_fail_as_integrity_errors(self):
        for body in ('[]', 'null', '"x"', '{}', '{'):
            with self.subTest(body=body):
                self.rewrite(body)
                with self.assertRaises(ValueError): self.j.verify(self.head)
                with self.assertRaises(ValueError): journal_hashes(self.path, self.head)


class StageBodyBindingTests(unittest.TestCase):
    def test_duplicate_key_and_reformatting_rejected(self):
        s = Stage(':memory:')
        try:
            s.ingest([sample()], [])
            body = s.db.execute('SELECT body FROM staged').fetchone()[0]
            s.db.execute('DROP TRIGGER staged_no_update')
            for forged in ('{"report":"FORGED",' + body[1:], json.dumps(json.loads(body), indent=1), '[]'):
                with self.subTest(forged=forged[:20]):
                    s.db.execute('UPDATE staged SET body=?', (forged,))
                    s.db.commit()
                    with self.assertRaises(ValueError): s.export()
                    with self.assertRaises(ValueError): s.ingest([sample()], [])
        finally:
            s.close()


class TemporalPrefixTests(unittest.TestCase):
    """I-002: as_of must never expose a revision whose predecessors were unknown."""

    def test_backdated_write_rejected(self):
        ledger = LedgerV2(':memory:')
        try:
            with patch('ledger_v2.now', return_value='2025-06-01T00:00:00+00:00'):
                ledger.put(record('G001'))
            with patch('ledger_v2.now', return_value='2025-01-01T00:00:00+00:00'):
                with self.assertRaises(ValueError): ledger.put(record('G001', 2))
                with self.assertRaises(ValueError): ledger.put(record('G002'))
            self.assertEqual(len(ledger.history('G001')), 1)
            self.assertIsNone(ledger.get('G002'))
            with patch('ledger_v2.now', return_value='2025-06-01T00:00:00+00:00'):
                self.assertTrue(ledger.put(record('G001', 2)))  # equal instant is allowed
        finally:
            ledger.close()

    def test_existing_regressed_rows_not_leaked(self):
        # Rows written before this check (or by direct SQL) may already be regressed.
        ledger = LedgerV2(':memory:')
        try:
            body = lambda r: json.dumps(r, sort_keys=True)
            ledger.db.execute('INSERT INTO records VALUES(?,?,?,?)', ('G001', 1, body(record('G001')), '2025-06-01T00:00:00+00:00'))
            ledger.db.execute('INSERT INTO records VALUES(?,?,?,?)', ('G001', 2, body(record('G001', 2)), '2025-01-01T00:00:00+00:00'))
            ledger.db.commit()
            self.assertEqual(ledger.as_of('2025-03-01T00:00:00Z'), [])
            self.assertEqual([r['revision'] for r in ledger.as_of('2025-07-01T00:00:00Z')], [2])
        finally:
            ledger.close()


class SchemaGateTests(unittest.TestCase):
    """I-003: refusing an unsupported database must not modify it first."""

    def test_unsupported_database_left_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'foreign.db'
            with closing(sqlite3.connect(path)) as db, db:
                db.execute('PRAGMA user_version=7')
                db.execute('CREATE TABLE other(x)')
            before = path.read_bytes()
            for opener in (LedgerV2, Ledger):
                with self.subTest(opener=opener.__name__):
                    with self.assertRaises(ValueError): opener(path)
                    self.assertEqual(path.read_bytes(), before)



class CrossReviewFollowUpTests(unittest.TestCase):
    """Cross-review 001: non-finite JSON, deep nesting, unrelated version-0 databases."""

    def test_non_finite_and_deep_json_fail_as_integrity_errors(self):
        from reaudit import parse_body
        from receipts import load
        for body in ('{"id": "P1", "x": NaN}', '{"id": "P1", "x": Infinity}', '{"id": "P1", "x": -Infinity}'):
            with self.subTest(body=body):
                with self.assertRaises(ValueError): parse_body(body)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'receipt.json'
            path.write_bytes(b'[' * 200000 + b']' * 200000)
            with self.assertRaises(ValueError): load(path)

    def test_unrelated_version_zero_database_refused_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            for name, sql in (('foreign', 'CREATE TABLE invoices(id, amount)'),
                              ('shape', 'CREATE TABLE records(x)')):
                path = Path(d) / (name + '.db')
                with closing(sqlite3.connect(path)) as db, db:
                    db.execute(sql)
                before = path.read_bytes()
                for opener in (LedgerV2, Ledger):
                    with self.subTest(db=name, opener=opener.__name__):
                        with self.assertRaises(ValueError): opener(path)
                        self.assertEqual(path.read_bytes(), before)

    def test_legacy_version_zero_ledger_still_migrates(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'legacy.db'
            old = Ledger(path)
            old.put(record('G001'))
            old.close()
            new = LedgerV2(path)
            try:
                self.assertEqual(new.db.execute('PRAGMA user_version').fetchone()[0], 2)
                self.assertEqual(len(new.history('G001')), 1)
            finally:
                new.close()

    def test_concurrent_first_open_of_new_file(self):
        import threading
        with tempfile.TemporaryDirectory() as d:
            for round_ in range(10):
                path, errors = Path(d) / f'new{round_}.db', []
                def attempt():
                    try: LedgerV2(path).close()
                    except Exception as exc: errors.append(repr(exc))
                threads = [threading.Thread(target=attempt) for _ in range(8)]
                for t in threads: t.start()
                for t in threads: t.join()
                self.assertEqual(errors, [])


if __name__ == '__main__': unittest.main()
