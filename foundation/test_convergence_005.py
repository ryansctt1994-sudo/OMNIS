"""PRAXIS-CONVERGENCE-001: protected-effect correspondence, synthetic only."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
import hmac
from pathlib import Path
import sqlite3
import tempfile
import unittest

import protected_effect_model as m

NOW = datetime(2026, 12, 8, tzinfo=timezone.utc)
LATER = NOW + timedelta(hours=1)
KEY = b'convergence-synthetic-key-only'


class World:
    def __init__(self, path):
        self.authority = m.Authority.genesis(path / 'authority.json')
        self.target = m.Target(path / 'target.log', idempotent=False)
        self.observer = m.Observer(self.target)
        self.issuer = m.Issuer('test-issuer', KEY)
        self.owner = m.Owner(path / 'owner.db', 'owner-a',
                             {'test-issuer': self.issuer.verifier()}, self.authority, self.target)

    def proposal(self, op='op-a', amount=2, pre=0):
        return m.canonical(dict(profile=m.PROFILE, operation_id=op, owner_id='owner-a',
                                resource='counter-a', verb=m.VERB, amount=amount, precondition=pre))

    def grant(self, proposal, gid='grant-a'):
        return self.issuer.issue(proposal, gid, 0, NOW, NOW + timedelta(minutes=5))

    def rows(self):
        with closing(sqlite3.connect(self.owner.path)) as db:
            return {name: db.execute('SELECT * FROM ' + name + ' ORDER BY rowid').fetchall()
                    for name in ('counter', 'consumed', 'journal', 'outbox', 'operations')}

    def state(self):
        return self.rows(), self.authority.get(), self.target.entries()

    def committed(self, crash=None):
        p = self.proposal()
        g = self.grant(p)
        return p, g, self.owner.commit(p, g, NOW, crash=crash)


def resign(grant, **changes):
    body = {k: v for k, v in grant.items() if k != 'mac'}
    body.update(changes)
    return dict(body, mac=hmac.new(KEY, m.canonical(body), 'sha256').hexdigest())


class ProtectedEffectConformanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.w = World(Path(self.tmp.name))

    def refuse_without_change(self, p, g, code, now=LATER):
        before = self.w.state()
        with self.assertRaises(m.Rejected) as caught:
            self.w.owner.commit(p, g, now)
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(self.w.state(), before)

    def test_local_commit_records_all_components_without_observation(self):
        w = self.w
        _, _, receipt = w.committed(crash='after_commit')
        self.assertEqual(receipt['status'], 'COMMITTED_LOCAL')
        rows = w.rows()
        self.assertEqual({name: len(r) for name, r in rows.items()}, dict.fromkeys(rows, 1))
        self.assertEqual(rows['outbox'], [('op-a', 'grant-a', 2, 0)])
        self.assertEqual(w.observer.confirm('op-a'), 'UNCONFIRMED')
        self.assertEqual(w.target.entries(), [])

    def test_genuine_retry_after_expiry_returns_receipt_without_change(self):
        p, g, first = self.w.committed()
        before = self.w.state()
        self.assertEqual(self.w.owner.commit(p, g, LATER), dict(first, status='ALREADY_COMMITTED'))
        self.assertEqual(self.w.state(), before)

    def test_signed_other_proposal_same_grant_id_refused_on_retry(self):
        p, _, _ = self.w.committed()
        wrong = self.w.grant(self.w.proposal(amount=3))
        self.assertTrue(self.w.issuer.verifier()(wrong))
        self.refuse_without_change(p, wrong, 'proposal_digest_mismatch')

    def test_signed_inconsistent_owner_field_refused_on_retry(self):
        p, g, _ = self.w.committed()
        wrong = resign(g, owner_id='owner-b')
        self.assertTrue(self.w.issuer.verifier()(wrong))
        self.refuse_without_change(p, wrong, 'binding_mismatch')

    def test_changed_proposal_conflict_preserved(self):
        self.w.committed()
        p = self.w.proposal(amount=3, pre=2)
        self.refuse_without_change(p, self.w.grant(p, 'grant-b'), 'operation_conflict')

    def test_burn_crash_rolls_back_every_local_component(self):
        w = self.w
        before = w.rows()
        p = w.proposal()
        with self.assertRaisesRegex(RuntimeError, 'after burn'):
            w.owner.commit(p, w.grant(p), NOW, crash='after_burn')
        self.assertEqual(w.rows(), before)
        self.assertEqual(w.target.entries(), [])
        self.assertEqual(w.authority.get()['burns'], [dict(grant_id='grant-a', operation_id='op-a', journal_index=1)])

    def test_lost_ack_reconcile_does_not_duplicate_nonidempotent_effect(self):
        w = self.w
        with self.assertRaisesRegex(RuntimeError, 'after the effect'):
            w.committed(crash='after_apply')
        self.assertEqual(w.rows()['outbox'][0][-1], 0)
        self.assertEqual(w.observer.count('op-a'), 1)
        result = w.owner.reconcile(w.observer)
        self.assertEqual((result['status'], result['already_observed']), ('RECONCILED', ['op-a']))
        self.assertEqual(w.observer.count('op-a'), 1)
        self.assertEqual(w.rows()['outbox'][0][-1], 1)

    def test_observer_classifies_duplicate_as_diverged(self):
        self.w.committed()
        self.w.target.apply('op-a', 'grant-a', 2)
        self.assertEqual(self.w.observer.confirm('op-a'), 'DIVERGED')
        self.assertEqual(m.audit(self.w.owner.journal(), self.w.target.entries())['duplicated'], ['op-a'])


class ProtectedEffectKnownGapTests(unittest.TestCase):
    """Passing pins a counterexample; it does NOT establish the desired property."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.w = World(self.path)

    def test_duplicate_pending_reconciliation_gap_pinned(self):
        w = self.w
        w.committed(crash='after_commit')
        w.target.apply('op-a', 'grant-a', 2)
        w.target.apply('op-a', 'grant-a', 2)
        self.assertEqual(w.observer.confirm('op-a'), 'DIVERGED')
        report = w.owner.reconcile(w.observer)
        self.assertEqual(report['status'], 'RECONCILED')  # PE-F3, not conformance
        self.assertEqual(w.rows()['outbox'][0][-1], 1)
        self.assertEqual(w.observer.count('op-a'), 2)

    def test_dispatch_before_divergence_gap_pinned(self):
        w = self.w
        w.committed(crash='after_commit')
        saved = self.path / 'before-b.db'
        m.backup(w.owner.path, saved)
        p = w.proposal(op='op-b', pre=2)
        w.owner.commit(p, w.grant(p, 'grant-b'), NOW)
        m.backup(saved, w.owner.path)
        self.assertEqual(w.observer.count('op-a'), 0)
        report = w.owner.reconcile(w.observer)
        self.assertEqual((report['status'], report['diverged']), ('DIVERGED', ['grant-b']))
        self.assertEqual(report['dispatched'], ['op-a'])  # PE-F2: effect before divergence
        self.assertEqual(w.observer.count('op-a'), 1)

    def test_operation_id_only_audit_gap_pinned(self):
        w = self.w
        w.committed(crash='after_commit')
        w.target.apply('op-a', 'different-grant', 999)
        self.assertEqual(w.observer.confirm('op-a'), 'CONFIRMED')
        self.assertEqual(m.audit(w.owner.journal(), w.target.entries()),
                         {'unrecorded': [], 'unobserved': [], 'duplicated': []})


if __name__ == '__main__':
    unittest.main()
