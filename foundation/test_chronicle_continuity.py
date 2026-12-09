"""TASK 004: CHRONICLE historical continuity, with C13 coordinated rollback as mandatory regression.

C13 (Mandate 001, TASK 004): a database and its corresponding anchor are rolled back together.
Hashes agreeing is not rollback resistance, so these tests pin both what is detected and what
is not.
"""
from contextlib import closing
import copy
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

import chronicle
import chronicle_continuity as cc
from omnis import Ledger
from ledger_v2 import LedgerV2


def record(id='G001', revision=1, **extra):
    return {'id': id, 'revision': revision, 'title': 'synthetic', 'status': 'provisional',
            'provenance': {'branch': 'test'}, **extra}


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Store:
    """A ledger file plus a 'local anchor' kept next to it, both under the operator's control."""

    def __init__(self, directory, name='ledger.db'):
        self.path = Path(directory) / name

    def put(self, *records):
        with closing(LedgerV2(self.path)) as ledger:
            for r in records:
                ledger.put(r)

    def backup(self, target):
        with closing(sqlite3.connect(self.path)) as src, closing(sqlite3.connect(target)) as dst:
            src.backup(dst)

    def restore(self, source):
        with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(self.path)) as dst:
            src.backup(dst)

    def privileged(self, *statements):
        """A writer who bypasses the application and removes the guards (outside any API)."""
        with closing(sqlite3.connect(self.path)) as db:
            names = [n for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND name GLOB 'chronicle_*'")]
            sql = dict(db.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'"))
            for n in names:
                db.execute(f'DROP TRIGGER {n}')
            for s in statements:
                db.execute(*s) if isinstance(s, tuple) else db.execute(s)
            for n in names:  # reinstall, so the guard check alone cannot see the edit
                db.execute(sql[n])
            db.commit()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.store = Store(self.dir)
        # History H1, its checkpoint A1, and a backup of both (the operator's rollback point).
        self.store.put(record('G001'), record('H001', relations=[{'type': 'depends_on', 'target': 'G001'}]))
        self.a1 = cc.checkpoint(self.store.path)
        self.s1 = chronicle.snapshot(self.store.path)
        self.h1_backup = self.dir / 'h1-backup.db'
        self.store.backup(self.h1_backup)
        # History H2 extends H1. A2 is the newer checkpoint.
        self.store.put(record('G001', 2), record('G002'))
        self.a2 = cc.checkpoint(self.store.path)

    def assertNoFreshnessClaim(self, report):
        for key in ('freshness', 'rollback_resistance', 'checkpoint_custody', 'authenticity'):
            self.assertEqual(report[key], 'NOT_ESTABLISHED', key)
        text = json.dumps(report).lower()
        for word in ('fresh"', 'current_state', 'rollback_free', 'witnessed', 'authentic"'):
            self.assertNotIn(word, text)


class HonestHistory(Base):
    """Positive controls: a reject-everything verifier must fail these."""

    def test_extension_is_prefix_consistent(self):
        report = cc.verify(self.store.path, self.a1)
        self.assertEqual(report['status'], 'PREFIX_CONSISTENT')
        self.assertEqual(report['appended_since_checkpoint']['records'], 2)
        self.assertNoFreshnessClaim(report)

    def test_same_state_is_prefix_consistent_with_nothing_appended(self):
        report = cc.verify(self.store.path, self.a2)
        self.assertEqual(report['status'], 'PREFIX_CONSISTENT')
        self.assertEqual(set(report['appended_since_checkpoint'].values()), {0})

    def test_checkpoint_is_deterministic_and_append_sensitive(self):
        self.assertEqual(cc.checkpoint(self.store.path), self.a2)
        self.assertNotEqual(self.a1['tables']['records'], self.a2['tables']['records'])
        self.assertEqual(self.a1['tables']['imports'], self.a2['tables']['imports'])

    def test_empty_prefix(self):
        empty = Store(self.dir, 'empty.db')
        with closing(LedgerV2(empty.path)):
            pass
        a0 = cc.checkpoint(empty.path)
        self.assertEqual(a0['tables']['records']['length'], 0)
        empty.put(record('G009'))
        self.assertEqual(cc.verify(empty.path, a0)['status'], 'PREFIX_CONSISTENT')

    def test_verifier_does_not_modify_the_store(self):
        before = file_digest(self.store.path)
        cc.verify(self.store.path, self.a1)
        cc.checkpoint(self.store.path)
        self.assertEqual(file_digest(self.store.path), before)

    def test_vacuum_keeps_order_on_this_sqlite(self):
        with closing(sqlite3.connect(self.store.path)) as db:
            db.execute('VACUUM')
        self.assertEqual(cc.verify(self.store.path, self.a2)['status'], 'PREFIX_CONSISTENT')

    def test_v0_to_v2_migration_keeps_the_prefix(self):
        legacy = Store(self.dir, 'legacy.db')
        with closing(Ledger(legacy.path)) as ledger:
            ledger.put(record('G001'))
        a0 = cc.checkpoint(legacy.path)
        self.assertEqual(a0['user_version'], 0)
        legacy.put(record('G002'))  # LedgerV2 migrates v0 to v2, then appends
        report = cc.verify(legacy.path, a0)
        self.assertEqual(report['status'], 'PREFIX_CONSISTENT')
        self.assertEqual(report['tables_not_covered'], ['review_events'])


class C13CoordinatedRollback(Base):
    """MANDATORY REGRESSION. The store and its anchor are rolled back together."""

    def rollback_store_and_local_anchor(self):
        self.store.restore(self.h1_backup)
        return copy.deepcopy(self.a1)  # the anchor kept with the store is restored with it

    def test_c13_local_verification_cannot_see_the_rollback(self):
        local_anchor = self.rollback_store_and_local_anchor()
        report = cc.verify(self.store.path, local_anchor)
        # Known limit, pinned: the older history is self-consistent and matches its own anchor.
        self.assertEqual(report['status'], 'PREFIX_CONSISTENT')
        self.assertEqual(set(report['appended_since_checkpoint'].values()), {0})
        # ...and nothing in the report may read as evidence that no rollback happened.
        self.assertNoFreshnessClaim(report)
        self.assertTrue(any('C13' in a for a in report['assumptions']))

    def test_c13_snapshot_digest_agrees_after_rollback(self):
        self.rollback_store_and_local_anchor()
        # CHRONICLE 001's exact snapshot also agrees: hashes agreeing is not rollback resistance.
        self.assertTrue(chronicle.verify_snapshot(self.store.path, self.s1))

    def test_c13_detected_only_by_a_newer_checkpoint_held_elsewhere(self):
        self.rollback_store_and_local_anchor()
        report = cc.verify(self.store.path, self.a2)  # A2 retained outside the rollback domain
        self.assertEqual(report['status'], 'REFUSED')
        self.assertEqual(report['reason'], 'REGRESSED')
        self.assertNoFreshnessClaim(report)

    def test_c13_rollback_then_divergent_regrowth_is_forked(self):
        self.rollback_store_and_local_anchor()
        self.store.put(record('G001', 2, title='rewritten'), record('G777'))
        self.assertEqual(cc.checkpoint(self.store.path)['tables']['records']['length'],
                         self.a2['tables']['records']['length'])
        report = cc.verify(self.store.path, self.a2)
        self.assertEqual((report['status'], report['reason']), ('REFUSED', 'FORKED'))

    def test_c13_rollback_then_same_content_reappended_is_forked(self):
        # recorded_at is part of each chained row, so re-appending the same records later
        # through the API does not reproduce H2's chain.
        self.rollback_store_and_local_anchor()
        self.store.put(record('G001', 2), record('G002'))
        report = cc.verify(self.store.path, self.a2)
        self.assertEqual((report['status'], report['reason']), ('REFUSED', 'FORKED'))

    def test_c13_rollback_of_every_checkpoint_is_undetectable(self):
        # If the external checkpoint is rolled back too, nothing here can detect it. Pinned.
        external = self.rollback_store_and_local_anchor()
        report = cc.verify(self.store.path, external)
        self.assertEqual(report['status'], 'PREFIX_CONSISTENT')
        self.assertNoFreshnessClaim(report)


class C13EvidenceCommitments(unittest.TestCase):
    """C13 for the Evidence 005/006 Merkle commitments (commitments.py, consistency.py)."""

    def setUp(self):
        import consistency
        from commitments import checkpoint
        self.consistency = consistency
        hashes = [hashlib.sha256(str(i).encode()).hexdigest() for i in range(9)]
        self.m1 = checkpoint(hashes[:3])                        # manifest kept with the journal
        self.m2, self.p12 = consistency.extend(self.m1, self.m1['commitment'], hashes)
        self.c2 = self.m2['commitment']                        # retained outside the rollback domain

    def test_honest_extension_verifies(self):
        self.assertTrue(self.consistency.verify(self.m1['descriptor'], self.m1['commitment'],
                                                self.m2['descriptor'], self.c2, self.p12))

    def test_c13_rolled_back_manifest_agrees_with_itself(self):
        # Journal and manifest rolled back to M1 together: the only proof available is M1 to M1,
        # which verifies. Agreement again says nothing about rollback.
        rolled = copy.deepcopy(self.m1)
        self.assertTrue(self.consistency.verify(rolled['descriptor'], rolled['commitment'],
                                                rolled['descriptor'], rolled['commitment'], []))

    def test_c13_detected_against_a_retained_newer_commitment(self):
        rolled = copy.deepcopy(self.m1)
        # No proof can show the newer committed tree is a prefix of the rolled-back one.
        for siblings in ([], self.p12, self.consistency.proof(
                [bytes.fromhex('00' * 32)] * 3, 3)):
            self.assertFalse(self.consistency.verify(self.m2['descriptor'], self.c2,
                                                     rolled['descriptor'], rolled['commitment'], siblings))


class Tampering(Base):
    def test_privileged_truncation_regressed(self):
        self.store.privileged("DELETE FROM records WHERE rowid = (SELECT max(rowid) FROM records)")
        self.assertEqual(cc.verify(self.store.path, self.a2)['reason'], 'REGRESSED')

    def test_privileged_edit_forked(self):
        self.store.privileged("UPDATE records SET body = replace(body, 'synthetic', 'edited') WHERE id = 'G001' AND revision = 1")
        self.assertEqual(cc.verify(self.store.path, self.a1)['reason'], 'FORKED')

    def test_backdated_low_rowid_insert_forked(self):
        self.store.privileged(("INSERT INTO records(rowid, id, revision, body, recorded_at) VALUES (-1, 'G000', 1, '{}', '2000-01-01T00:00:00+00:00')",))
        self.assertEqual(cc.verify(self.store.path, self.a1)['reason'], 'FORKED')

    def test_reorder_forked(self):
        self.store.privileged("UPDATE records SET rowid = rowid + 1000 WHERE id = 'G001' AND revision = 1")
        self.assertEqual(cc.verify(self.store.path, self.a1)['reason'], 'FORKED')

    def test_missing_guard_refused(self):
        with closing(sqlite3.connect(self.store.path)) as db:
            db.execute('DROP TRIGGER chronicle_records_update')
            db.commit()
        report = cc.verify(self.store.path, self.a2)
        self.assertEqual((report['status'], report['reason']), ('REFUSED', 'GUARD_SCHEMA'))
        with self.assertRaises(ValueError):
            cc.checkpoint(self.store.path)

    def test_schema_version_regression(self):
        newer = copy.deepcopy(self.a2)
        newer['user_version'] = 3
        self.assertEqual(cc.verify(self.store.path, newer)['reason'], 'REGRESSED')

    def test_unknown_table_in_checkpoint_forked(self):
        foreign = copy.deepcopy(self.a2)
        foreign['tables']['other'] = {'length': 0, 'head': '0' * 64}
        self.assertEqual(cc.verify(self.store.path, foreign)['reason'], 'FORKED')

    def test_malformed_checkpoints_refused(self):
        def mutate(f):
            c = copy.deepcopy(self.a2)
            f(c)
            return c
        cases = {
            'not a dict': [],
            'extra key': mutate(lambda c: c.update(extra=1)),
            'wrong format': mutate(lambda c: c.update(format='other')),
            'bool version': mutate(lambda c: c.update(user_version=True)),
            'no tables': mutate(lambda c: c.update(tables={})),
            'bool length': mutate(lambda c: c['tables']['records'].update(length=True)),
            'float length': mutate(lambda c: c['tables']['records'].update(length=2.0)),
            'negative length': mutate(lambda c: c['tables']['records'].update(length=-1)),
            'uppercase head': mutate(lambda c: c['tables']['records'].update(head=c['tables']['records']['head'].upper())),
            'short head': mutate(lambda c: c['tables']['records'].update(head='ab')),
            'extra entry key': mutate(lambda c: c['tables']['records'].update(fresh=True)),
        }
        for name, bad in cases.items():
            with self.subTest(name):
                report = cc.verify(self.store.path, bad)
                self.assertEqual((report['status'], report['reason']), ('REFUSED', 'MALFORMED'))
                self.assertNoFreshnessClaim(report)


if __name__ == '__main__':
    unittest.main()
