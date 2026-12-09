"""TASK 012 step 2: the TASK 006 threats and the PROTECTED_EFFECT_SPEC_012 negative controls,
run against protected_effect_model (a synthetic specimen, not runtime authority).

Expected values were derived from the specification before the first run. Legitimate commits must
succeed, so a reject-everything owner fails. The C13 tests pin the stated limit (PE-10): the
owner cannot prevent a coordinated rollback; only an independent observer can detect it, and only
when the target does not absorb the duplicate.
"""
from datetime import datetime, timedelta, timezone
import inspect
import shutil
import tempfile
import unittest
from pathlib import Path

import protected_effect_model as m
from protected_effect_model import Authority, Issuer, Observer, Owner, Rejected, Target, audit, backup, canonical

T0 = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)
OWNER = 'owner-a'


def proposal(operation_id, precondition=0, amount=1, owner=OWNER, resource='counter-a', **override):
    value = {'profile': m.PROFILE, 'operation_id': operation_id, 'owner_id': owner, 'resource': resource,
             'verb': m.VERB, 'amount': amount, 'precondition': precondition}
    value.update(override)
    return canonical(value)


class World:
    def __init__(self, directory, idempotent=True, owner_id=OWNER, issuer=None, authority=None, target=None):
        self.dir = Path(directory)
        self.issuer = issuer or Issuer('issuer-1', b'synthetic-issuer-key-for-tests-only')
        self.authority = authority or Authority.genesis(self.dir / 'authority.json')
        self.target = target or Target(self.dir / 'target.log', idempotent=idempotent)
        self.observer = Observer(self.target)
        self.owner = Owner(self.dir / f'{owner_id}.db', owner_id, {'issuer-1': self.issuer.verifier()},
                           self.authority, self.target)

    def grant(self, p, grant_id, epoch=0, start=T0, lifetime=5 * MIN):
        return self.issuer.issue(p, grant_id, epoch, start, start + lifetime)

    def commit(self, p, g, now, crash=None):
        try:
            return self.owner.commit(p, g, now, crash=crash)['status']
        except Rejected as exc:
            return exc.code

    def effects(self, operation_id='op-1'):
        return self.observer.count(operation_id)

    def checkpoint(self, name='backup.db'):
        backup(self.owner.path, self.dir / name)
        return self.dir / name

    def restore(self, saved):
        backup(saved, self.owner.path)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def world(self, **kw):
        return World(self.dir, **kw)


class PositiveControls(Base):
    def test_legitimate_commit_confirmed_and_exact_retry(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        self.assertEqual(w.commit(p, g, T0 + MIN), 'DISPATCHED')
        self.assertEqual(w.commit(p, g, T0 + 60 * MIN), 'ALREADY_COMMITTED')   # after expiry: still answered
        self.assertEqual((w.owner.value('counter-a'), w.effects(), w.observer.confirm('op-1')), (1, 1, 'CONFIRMED'))
        self.assertEqual(audit(w.owner.journal(), w.target.entries()),
                         {'unrecorded': [], 'unobserved': [], 'duplicated': []})

    def test_sequence_of_operations(self):
        w = self.world()
        for i in range(3):
            p = proposal(f'op-{i}', precondition=i)
            self.assertEqual(w.commit(p, w.grant(p, f'g-{i}'), T0 + MIN), 'DISPATCHED')
        self.assertEqual(w.owner.value('counter-a'), 3)


class BindingAndSignature(Base):
    # PE-1, PE-2, PE-3/4; NC-1 to NC-6
    def test_ordinary_rejections(self):
        w = self.world()
        p, other = proposal('op-1'), proposal('op-2', amount=100)
        g = w.grant(p, 'g-1')
        self.assertEqual([w.commit(p, dict(g, mac='0' * 64), T0 + MIN),
                          w.commit(other, dict(g, operation_id='op-2'), T0 + MIN),
                          w.commit(other, w.grant(p, 'g-2'), T0 + MIN),
                          w.commit(p, w.grant(p, 'g-3'), T0 + 6 * MIN),
                          w.commit(p, w.grant(p, 'g-4', start=T0 + 10 * MIN), T0 + MIN)],
                         ['grant_signature_invalid', 'grant_signature_invalid', 'proposal_digest_mismatch',
                          'expired', 'not_yet_valid'])
        self.assertEqual(w.effects(), 0)

    def test_nc1_reserialised_proposal_is_a_different_proposal(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        spaced = p.replace(b',', b', ')                  # same JSON value, different bytes
        self.assertEqual(w.commit(spaced, g, T0 + MIN), 'malformed_proposal')
        reordered = b'{"verb":"increment",' + p[1:].replace(b',"verb":"increment"', b'')
        self.assertNotEqual(reordered, p)
        self.assertEqual(w.commit(reordered, g, T0 + MIN), 'malformed_proposal')
        self.assertEqual(w.commit(p, g, T0 + MIN), 'DISPATCHED')

    def test_nc2_no_caller_supplied_digest_epoch_time_floor_or_flag(self):
        params = set(inspect.signature(Owner.commit).parameters)
        self.assertEqual(params, {'self', 'proposal_bytes', 'grant', 'now', 'crash'})

    def test_nc3_binding_owner_resource(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        (self.dir / 'b').mkdir()
        other = World(self.dir / 'b', owner_id='owner-b', issuer=w.issuer)
        self.assertEqual(other.commit(p, g, T0 + MIN), 'binding_mismatch')         # NC-3 owner (was a gap)
        q = proposal('op-1', resource='counter-b')
        self.assertEqual(w.commit(q, dict(w.grant(q, 'g-2'), resource='counter-a'), T0 + MIN),
                         'grant_signature_invalid')       # cannot re-bind without breaking the MAC
        self.assertEqual(w.commit(p, g, T0 + MIN), 'DISPATCHED')

    def test_nc3_grant_owner_field_must_match_this_owner(self):
        # A validly signed grant whose owner_id disagrees with the proposal it digests (an issuer-side
        # inconsistency). Both the grant field and the proposal field must name this owner.
        (self.dir / 'b').mkdir()
        w = World(self.dir / 'b', owner_id='owner-b')
        p = proposal('op-1', owner='owner-b')
        g = w.grant(p, 'g-1')
        body = dict({k: v for k, v in g.items() if k != 'mac'}, owner_id='owner-a')
        forged_field = dict(body, mac=__import__('hmac').new(b'synthetic-issuer-key-for-tests-only',
                                                             canonical(body), 'sha256').hexdigest())
        self.assertEqual(w.commit(p, forged_field, T0 + MIN), 'binding_mismatch')
        self.assertEqual(w.commit(p, g, T0 + MIN), 'DISPATCHED')

    def test_nc5_unknown_issuer_key(self):
        w = self.world()
        stranger = Issuer('issuer-9', b'another-key')
        p = proposal('op-1')
        self.assertEqual(w.commit(p, stranger.issue(p, 'g-1', 0, T0, T0 + 5 * MIN), T0 + MIN), 'unknown_issuer_key')

    def test_nc6_malformed_and_wrongly_typed_input_is_refused_by_code(self):
        w = self.world()
        good = proposal('op-1')
        cases = {
            'bool amount': proposal('op-1', amount=True),
            'float amount': proposal('op-1', amount=1.5),
            'zero amount': proposal('op-1', amount=0),
            'NaN': good.replace(b'"amount":1', b'"amount":NaN'),
            'escaped lone surrogate': good.replace(b'"op-1"', b'"op-\\ud800"'),
            'invalid UTF-8': good.replace(b'op-1', b'op-\xff'),
            'duplicate key': good[:-1] + b',"amount":2}',
            'extra field': proposal('op-1', note='x'),
            'wrong profile': proposal('op-1', profile='wx-cjson-1'),
            'not bytes': good.decode(),
        }
        for name, data in cases.items():
            with self.subTest(name):
                with self.assertRaises(Rejected) as caught:
                    w.owner.commit(data, w.grant(good, 'g-1'), T0 + MIN)
                self.assertEqual(caught.exception.code, 'malformed_proposal')
        g = w.grant(good, 'g-1')
        for name, bad in {'missing field': {k: v for k, v in g.items() if k != 'max_uses'},
                          'bool epoch': dict(g, revocation_epoch=False),
                          'two uses': dict(g, max_uses=2)}.items():
            with self.subTest(name):
                self.assertEqual(w.commit(good, bad, T0 + MIN), 'malformed_grant')
        self.assertEqual((w.commit(good, g, T0 + MIN), w.effects()), ('DISPATCHED', 1))

    def test_nc13_exact_retry_requires_a_valid_grant(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        w.commit(p, g, T0 + MIN)
        self.assertEqual(w.commit(p, dict(g, mac='0' * 64), T0 + 60 * MIN), 'grant_signature_invalid')
        self.assertEqual(w.commit(p, g, T0 + 60 * MIN), 'ALREADY_COMMITTED')

    def test_nc12_operation_id_reuse_with_changed_semantics(self):
        w = self.world()
        p = proposal('op-1')
        w.commit(p, w.grant(p, 'g-1'), T0 + MIN)
        changed = proposal('op-1', amount=50, precondition=1)
        self.assertEqual(w.commit(changed, w.grant(changed, 'g-2'), T0 + 2 * MIN), 'operation_conflict')
        self.assertEqual(w.owner.value('counter-a'), 1)

    def test_nc17_stale_precondition(self):
        w = self.world()
        p = proposal('op-1')
        w.commit(p, w.grant(p, 'g-1'), T0 + MIN)
        stale = proposal('op-2', precondition=0)
        self.assertEqual(w.commit(stale, w.grant(stale, 'g-2'), T0 + MIN), 'precondition_mismatch')


class FreshnessAndSingleUse(Base):
    # PE-5, PE-6; the TASK 006 threats, independent-authority column
    def test_single_use_and_revocation(self):
        w = self.world()
        p1, p2 = proposal('op-1'), proposal('op-2', precondition=1)
        w.commit(p1, w.grant(p1, 'g-1'), T0 + MIN)
        self.assertEqual(w.commit(p2, w.grant(p2, 'g-1'), T0 + 2 * MIN), 'grant_consumed')
        stale = w.grant(p2, 'g-2', epoch=0)
        w.authority.revoke()
        self.assertEqual(w.commit(p2, stale, T0 + 2 * MIN), 'revoked')
        self.assertEqual(w.commit(p2, w.grant(p2, 'g-3', epoch=1), T0 + 2 * MIN), 'DISPATCHED')

    def test_local_mirror_refuses_when_authority_burns_are_lost(self):
        # The authority's burn list is wiped but the owner's database is intact: the local
        # consumed mirror is the last refusal for a grant id re-issued for another proposal.
        w = self.world()
        p1, p2 = proposal('op-1'), proposal('op-2', precondition=1)
        w.commit(p1, w.grant(p1, 'g-1'), T0 + MIN)
        w.authority.update(burns=[])
        self.assertEqual(w.commit(p2, w.grant(p2, 'g-1'), T0 + 2 * MIN), 'grant_consumed')

    def test_consumed_grant_restored_from_obsolete_state(self):
        w = self.world()
        saved = w.checkpoint()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        w.commit(p, g, T0 + MIN)
        w.restore(saved)
        self.assertEqual((w.commit(p, g, T0 + 2 * MIN), w.effects()), ('state_regressed', 1))
        # Reconciliation must not legitimise the restore: the effect was observed, so DIVERGED.
        report = w.owner.reconcile(w.observer)
        self.assertEqual((report['status'], report['diverged']), ('DIVERGED', ['g-1']))
        self.assertEqual(w.commit(p, g, T0 + 3 * MIN), 'state_regressed')

    def test_restore_then_partial_authority_rollback_and_regrowth(self):
        w = self.world()
        saved = w.checkpoint()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        w.commit(p, g, T0 + MIN)
        w.restore(saved)
        w.authority.update(journal_length=0)             # weaker than C13: burns kept
        filler = proposal('op-9')
        self.assertEqual(w.commit(filler, w.grant(filler, 'g-9'), T0 + 2 * MIN), 'DISPATCHED')
        p_again = proposal('op-1', precondition=1)
        self.assertEqual(w.commit(p, g, T0 + 3 * MIN), 'grant_consumed')
        self.assertEqual(w.commit(p_again, g, T0 + 3 * MIN), 'proposal_digest_mismatch')
        self.assertEqual(w.effects(), 1)

    def test_revoked_grant_restored_from_backup_and_stale_after_recovery(self):
        w = self.world()
        p = proposal('op-1')
        stale = w.grant(p, 'g-1', epoch=0)
        saved = w.checkpoint()
        w.authority.revoke()
        w.restore(saved)
        self.assertEqual(w.commit(p, stale, T0 + MIN), 'revoked')
        self.assertEqual(w.commit(p, w.grant(p, 'g-2', epoch=1), T0 + MIN), 'DISPATCHED')

    def test_clock_rollback_with_and_without_database_rollback(self):
        w = self.world()
        saved = w.checkpoint()
        warm = proposal('op-0')
        w.commit(warm, w.grant(warm, 'g-0', lifetime=30 * MIN), T0 + 10 * MIN)
        p = proposal('op-1', precondition=1)
        self.assertEqual(w.commit(p, w.grant(p, 'g-1'), T0 + MIN), 'clock_regressed')
        w.restore(saved)
        q = proposal('op-1')
        self.assertEqual(w.commit(q, w.grant(q, 'g-2'), T0 + MIN), 'state_regressed')

    def test_nc16_authority_unreachable_is_refused_by_code(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        w.authority.path.unlink()
        self.assertEqual((w.commit(p, g, T0 + MIN), w.owner.value('counter-a'), w.effects()),
                         ('authority_unreachable', 0, 0))

    def test_nc21_deleted_authority_is_not_recreated_as_genesis(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        saved = w.checkpoint()
        w.commit(p, g, T0 + MIN)
        w.restore(saved)
        w.authority.path.unlink()
        self.assertEqual(w.commit(p, g, T0 + 2 * MIN), 'authority_unreachable')
        with self.assertRaises(FileExistsError):
            Authority.genesis(saved)                     # genesis refuses any existing path
        fresh = Authority.genesis(w.authority.path)      # an operator re-creates it anyway
        self.assertEqual(w.commit(p, g, T0 + 2 * MIN), 'authority_mismatch')
        self.assertEqual(w.effects(), 1)
        self.assertEqual(fresh.get()['burns'], [])


class CrashAndReconciliation(Base):
    # PE-7, PE-9; NC-14, NC-19
    def test_nc14_crash_after_burn_then_reconcile_restores_liveness(self):
        w = self.world()
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        with self.assertRaises(RuntimeError):
            w.owner.commit(p, g, T0 + MIN, crash='after_burn')
        self.assertEqual((w.owner.value('counter-a'), w.effects()), (0, 0))
        other = proposal('op-2')
        self.assertEqual(w.commit(other, w.grant(other, 'g-2'), T0 + MIN), 'state_regressed')   # not live yet
        report = w.owner.reconcile(w.observer)
        self.assertEqual((report['status'], report['spent_no_effect']), ('RECONCILED', ['g-1']))
        self.assertEqual(w.commit(p, g, T0 + 2 * MIN), 'grant_consumed')                     # never reused
        self.assertEqual(w.commit(other, w.grant(other, 'g-3'), T0 + 2 * MIN), 'DISPATCHED')  # live again
        self.assertEqual((w.effects('op-1'), w.effects('op-2')), (0, 1))

    def test_crash_after_commit_dispatched_by_reconcile(self):
        w = self.world()
        p = proposal('op-1')
        self.assertEqual(w.commit(p, w.grant(p, 'g-1'), T0 + MIN, crash='after_commit'), 'COMMITTED_LOCAL')
        self.assertEqual(w.observer.confirm('op-1'), 'UNCONFIRMED')
        self.assertEqual(audit(w.owner.journal(), w.target.entries())['unobserved'], ['op-1'])
        report = w.owner.reconcile(w.observer)
        self.assertEqual((report['status'], report['dispatched']), ('RECONCILED', ['op-1']))
        self.assertEqual(w.observer.confirm('op-1'), 'CONFIRMED')

    def test_nc19_lost_acknowledgement_is_not_redispatched_even_without_target_idempotency(self):
        w = self.world(idempotent=False)
        p = proposal('op-1')
        with self.assertRaises(RuntimeError):
            w.owner.commit(p, w.grant(p, 'g-1'), T0 + MIN, crash='after_apply')
        report = w.owner.reconcile(w.observer)
        self.assertEqual((report['already_observed'], report['dispatched']), (['op-1'], []))
        self.assertEqual(w.observer.confirm('op-1'), 'CONFIRMED')

    def test_nc19_observer_detects_a_duplicate(self):
        w = self.world(idempotent=False)
        p = proposal('op-1')
        w.commit(p, w.grant(p, 'g-1'), T0 + MIN)
        w.target.apply('op-1', 'g-1', 1)                 # a naive re-dispatch elsewhere
        self.assertEqual(w.observer.confirm('op-1'), 'DIVERGED')
        self.assertEqual(audit(w.owner.journal(), w.target.entries())['duplicated'], ['op-1'])

    def test_nc18_h6_effect_without_journal_entry_and_journal_without_effect(self):
        w = self.world()
        p = proposal('op-1')
        w.commit(p, w.grant(p, 'g-1'), T0 + MIN)
        w.target.apply('op-x', 'g-x', 5)                 # an effect nobody recorded
        q = proposal('op-2', precondition=1)
        w.commit(q, w.grant(q, 'g-2'), T0 + MIN, crash='after_commit')
        self.assertEqual(audit(w.owner.journal(), w.target.entries()),
                         {'unrecorded': ['op-x'], 'unobserved': ['op-2'], 'duplicated': []})


class CoordinatedRollback(Base):
    # PE-10 / C13 / NC-20: stated limit, not prevented
    def c13(self, idempotent):
        w = self.world(idempotent=idempotent)
        saved = w.checkpoint()
        shutil.copy(w.authority.path, self.dir / 'authority.bak')
        p = proposal('op-1')
        g = w.grant(p, 'g-1')
        w.commit(p, g, T0 + MIN)
        w.restore(saved)
        shutil.copy(self.dir / 'authority.bak', w.authority.path)
        return w, w.commit(p, g, T0 + 2 * MIN)

    def test_c13_not_prevented_but_absorbed_by_an_idempotent_target(self):
        w, outcome = self.c13(idempotent=True)
        self.assertEqual(outcome, 'DISPATCHED')          # the owner is fooled: pinned limit
        self.assertEqual((w.effects(), w.observer.confirm('op-1')), (1, 'CONFIRMED'))

    def test_c13_detected_only_by_the_observer_when_the_target_is_not_idempotent(self):
        w, outcome = self.c13(idempotent=False)
        self.assertEqual(outcome, 'DISPATCHED')
        self.assertEqual((w.effects(), w.observer.confirm('op-1')), (2, 'DIVERGED'))


if __name__ == '__main__':
    unittest.main()
