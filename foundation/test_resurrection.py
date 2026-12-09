"""TASK 006: authority resurrection, synthetic regressions against resurrection_model.

Each threat runs against the three freshness sources. The expected outcomes are the finding:
they say which threats a local owner can resist and which need freshness infrastructure that
is controlled independently of whoever can roll the owner back. Legitimate commits must
succeed in every mode, so a reject-everything owner fails these tests.
"""
from datetime import datetime, timedelta, timezone
import tempfile
import unittest
from pathlib import Path

import sqlite3

from resurrection_model import Freshness, Owner, Rejected, _mac, backup, digest, issue

KEY = b'synthetic-issuer-key-for-tests-only'
T0 = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)

ACCEPTED = 'ACCEPTED'


def proposal(operation_id, amount=1, resource='counter-a'):
    return {'operation_id': operation_id, 'resource': resource, 'amount': amount}


class World:
    """One owner database, its backup point, an optional independent store and an effects log."""

    def __init__(self, directory, mode):
        self.dir = Path(directory)
        self.mode = mode
        self.freshness = Freshness(self.dir / 'independent.json') if mode == 'independent' else None
        self.owner = Owner(self.dir / 'owner.db', KEY, mode, self.freshness, effects=self.dir / 'effects.log')

    def commit(self, p, g, now, epoch=None):
        epoch = g['epoch'] if epoch is None else epoch
        try:
            return self.owner.commit(p, g, now, caller_epoch=epoch if self.mode == 'caller' else None)['status']
        except Rejected as exc:
            return exc.code

    def checkpoint(self, name='backup.db'):
        backup(self.owner.path, self.dir / name)
        return self.dir / name

    def restore(self, saved):
        backup(saved, self.owner.path)

    def grant(self, p, grant_id, epoch=0, start=T0, lifetime=5 * MIN):
        return issue(KEY, p, grant_id, epoch, start, start + lifetime)


class ResurrectionMatrix(unittest.TestCase):
    MODES = ('caller', 'local', 'independent')

    def run_threat(self, threat):
        results = {}
        for mode in self.MODES:
            with tempfile.TemporaryDirectory() as d:
                results[mode] = threat(World(d, mode))
        return results

    # Positive controls -----------------------------------------------------------------

    def test_legitimate_commit_and_exact_retry(self):
        def threat(w):
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            first = w.commit(p, g, T0 + MIN)
            retry = w.commit(p, g, T0 + 2 * MIN)
            return first, retry, w.owner.value('counter-a'), w.owner.effects_of('g-1')
        for mode, result in self.run_threat(threat).items():
            with self.subTest(mode):
                self.assertEqual(result, ('COMMITTED', 'ALREADY_COMMITTED', 1, 1))

    def test_ordinary_rejections_in_every_mode(self):
        def threat(w):
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            forged = dict(g, mac='0' * 64)
            other = proposal('op-2', amount=100)
            return (w.commit(p, forged, T0 + MIN),
                    w.commit(other, dict(g, operation_id='op-2'), T0 + MIN),   # MAC breaks
                    w.commit(other, w.grant(p, 'g-2'), T0 + MIN),               # bound to op-1
                    w.commit(p, w.grant(p, 'g-3'), T0 + 6 * MIN),               # expired
                    w.commit(p, w.grant(p, 'g-4', start=T0 + 10 * MIN), T0 + MIN))  # not yet valid
        for mode, result in self.run_threat(threat).items():
            with self.subTest(mode):
                self.assertEqual(result, ('grant_signature_invalid', 'grant_signature_invalid',
                                          'proposal_digest_mismatch', 'expired', 'not_yet_valid'))

    def test_single_use_without_rollback(self):
        def threat(w):
            p1, p2 = proposal('op-1'), proposal('op-2')
            g = w.grant(p1, 'g-1')
            w.commit(p1, g, T0 + MIN)
            # Same grant id, re-issued for another proposal: still single use.
            return w.commit(p2, w.grant(p2, 'g-1'), T0 + 2 * MIN)
        for mode, result in self.run_threat(threat).items():
            with self.subTest(mode):
                self.assertEqual(result, 'grant_consumed')

    def test_revocation_without_rollback(self):
        def threat(w):
            p = proposal('op-1')
            g = w.grant(p, 'g-1', epoch=0)
            w.owner.revoke()
            return w.commit(p, g, T0 + MIN, epoch=w.owner.epoch())
        for mode, result in self.run_threat(threat).items():
            with self.subTest(mode):
                self.assertEqual(result, 'revoked')

    # Threats ---------------------------------------------------------------------------

    def test_consumed_grant_restored_from_obsolete_state(self):
        def threat(w):
            saved = w.checkpoint()                       # before the grant was used
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            w.commit(p, g, T0 + MIN)                     # effect happens in the world
            w.restore(saved)                             # database rolled back
            outcome = w.commit(p, g, T0 + 2 * MIN)
            return outcome, w.owner.effects_of('g-1')
        self.assertEqual(self.run_threat(threat), {
            'caller': ('COMMITTED', 2),                  # resurrected: the effect happens twice
            'local': ('COMMITTED', 2),
            'independent': ('state_regressed', 1)})

    def test_consumed_grant_restored_then_journal_regrown(self):
        # The attacker rolls back, then appends unrelated operations until the journal is as
        # long as before, so a length check alone passes. Only a consumed-grant register held
        # outside the rollback domain still refuses the resurrected grant.
        def threat(w):
            saved = w.checkpoint()
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            w.commit(p, g, T0 + MIN)
            w.restore(saved)
            if w.freshness:
                w.freshness.update(journal_length=0)    # attacker cannot reach this store; see note
            filler = proposal('op-9')
            w.commit(filler, w.grant(filler, 'g-9'), T0 + 2 * MIN)
            return w.commit(p, g, T0 + 3 * MIN), w.owner.effects_of('g-1')
        # Note: the independent store is partly rolled back here (only its length) to isolate
        # the consumed register. A partial rollback is a weaker attacker than C13.
        self.assertEqual(self.run_threat(threat), {
            'caller': ('COMMITTED', 2),
            'local': ('COMMITTED', 2),
            'independent': ('grant_consumed', 1)})

    def test_operation_id_reuse_with_changed_semantics(self):
        def threat(w):
            p = proposal('op-1')
            w.commit(p, w.grant(p, 'g-1'), T0 + MIN)
            changed = proposal('op-1', amount=50)
            return w.commit(changed, w.grant(changed, 'g-2'), T0 + 2 * MIN), w.owner.value('counter-a')
        for mode, result in self.run_threat(threat).items():
            with self.subTest(mode):
                self.assertEqual(result, ('operation_conflict', 1))

    def test_revoked_grant_restored_from_backup(self):
        def threat(w):
            p = proposal('op-1')
            g = w.grant(p, 'g-1', epoch=0)
            saved = w.checkpoint()                       # backup taken before revocation
            w.owner.revoke()
            w.restore(saved)
            # 'caller' mode: whoever calls supplies the epoch; a caller holding the restored
            # value (or lying) supplies 0.
            return w.commit(p, g, T0 + MIN, epoch=0)
        self.assertEqual(self.run_threat(threat), {
            'caller': 'COMMITTED',
            'local': 'COMMITTED',
            'independent': 'revoked'})

    def test_expired_grant_after_clock_rollback(self):
        def threat(w):
            warm = proposal('op-0')
            w.commit(warm, w.grant(warm, 'g-0', lifetime=30 * MIN), T0 + 10 * MIN)  # time seen: T0+10
            p = proposal('op-1')
            g = w.grant(p, 'g-1')                        # valid T0 .. T0+5
            return w.commit(p, g, T0 + MIN)              # clock set back to T0+1
        self.assertEqual(self.run_threat(threat), {
            'caller': 'COMMITTED',                       # nothing remembers later time
            'local': 'clock_regressed',
            'independent': 'clock_regressed'})

    def test_expired_grant_after_clock_and_database_rollback(self):
        def threat(w):
            saved = w.checkpoint()
            warm = proposal('op-0')
            w.commit(warm, w.grant(warm, 'g-0', lifetime=30 * MIN), T0 + 10 * MIN)
            w.restore(saved)                             # the local time floor goes back too
            p = proposal('op-1')
            return w.commit(p, w.grant(p, 'g-1'), T0 + MIN)
        self.assertEqual(self.run_threat(threat), {
            'caller': 'COMMITTED',
            'local': 'COMMITTED',
            'independent': 'state_regressed'})

    def test_coordinated_database_and_checkpoint_rollback(self):
        # The independent store is rolled back with the database (C13 applied to authority).
        def threat(w):
            saved = w.checkpoint()
            independent = w.freshness.get() if w.freshness else None
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            w.commit(p, g, T0 + MIN)
            w.restore(saved)
            if w.freshness:
                w.freshness.update(**independent)
            return w.commit(p, g, T0 + 2 * MIN), w.owner.effects_of('g-1')
        self.assertEqual(self.run_threat(threat), {
            'caller': ('COMMITTED', 2),
            'local': ('COMMITTED', 2),
            'independent': ('COMMITTED', 2)})            # undetectable: pinned limit

    def test_stale_authorization_following_recovery(self):
        def threat(w):
            p = proposal('op-1')
            stale = w.grant(p, 'g-1', epoch=0)           # issued before the incident
            saved = w.checkpoint()
            w.owner.revoke()                             # the incident response revokes everything
            w.restore(saved)                             # recovery from the pre-incident backup
            stale_outcome = w.commit(p, stale, T0 + MIN, epoch=0)
            fresh = w.grant(proposal('op-2'), 'g-2', epoch=w.owner.epoch())
            fresh_outcome = w.commit(proposal('op-2'), fresh, T0 + MIN, epoch=w.owner.epoch())
            return stale_outcome, fresh_outcome
        self.assertEqual(self.run_threat(threat), {
            'caller': ('COMMITTED', 'COMMITTED'),
            'local': ('COMMITTED', 'COMMITTED'),
            'independent': ('revoked', 'COMMITTED')})   # recovery keeps working for new grants

    def test_interrupted_transaction_recovery(self):
        def threat(w):
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            try:
                w.owner.commit(p, g, T0 + MIN, caller_epoch=0 if w.mode == 'caller' else None,
                               crash_before_commit=True)
            except RuntimeError:
                pass
            state_after_crash = (w.owner.value('counter-a'), w.owner.effects_of('g-1'))
            retry = w.commit(p, g, T0 + 2 * MIN)
            other = proposal('op-2')
            unrelated = w.commit(other, w.grant(other, 'g-2'), T0 + 2 * MIN)
            return state_after_crash, retry, unrelated, w.owner.value('counter-a'), w.owner.effects_of('g-1')
        self.assertEqual(self.run_threat(threat), {
            # Atomic local transaction: nothing applied by the crash; the retry applies once.
            'caller': ((0, 0), 'COMMITTED', 'COMMITTED', 2, 1),
            'local': ((0, 0), 'COMMITTED', 'COMMITTED', 2, 1),
            # The independent store was advanced before the local COMMIT that never happened, so
            # the owner now sees its own state as regressed and refuses everything: safe (no
            # double effect) but not live. Recovery needs a governed reconciliation step that
            # this model does not have.
            'independent': ((0, 0), 'state_regressed', 'state_regressed', 0, 0)})



class SpecificationGapTests(unittest.TestCase):
    """TASK 012 characterisation: how the synthetic model behaves today on negative controls that
    PROTECTED_EFFECT_SPEC_012.md marked "to write".

    These pin observed behaviour; they are not conformance tests. A test named ``*_gap`` records a
    divergence from the specification (the PE requirement is named) and is expected to FAIL once the
    model is upgraded, at which point it must be rewritten as a conformance test, not deleted.
    """

    def each_mode(self, threat):
        results = {}
        for mode in ResurrectionMatrix.MODES:
            with tempfile.TemporaryDirectory() as d:
                results[mode] = threat(World(d, mode), Path(d))
        return results

    def assertAllModes(self, results, expected):
        self.assertEqual(results, {mode: expected for mode in ResurrectionMatrix.MODES})

    # NC-3 (conforms): a validly MACed grant whose resource differs from the proposal's.
    def test_resource_binding_mismatch_refused(self):
        def threat(w, d):
            p = proposal('op-1')
            g = {'grant_id': 'g-1', 'proposal_digest': digest(p), 'operation_id': 'op-1',
                 'resource': 'counter-b', 'epoch': 0,
                 'not_before': T0.isoformat(), 'expires_at': (T0 + 5 * MIN).isoformat()}
            return w.commit(p, dict(g, mac=_mac(KEY, g)), T0 + MIN), w.owner.value('counter-a')
        self.assertAllModes(self.each_mode(threat), ('binding_mismatch', 0))

    # NC-3 (gap, PE-2): the model has no owner identity, so one grant commits on every owner that
    # shares the issuer key.
    def test_grant_replays_across_owners_gap(self):
        def threat(w, d):
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            (d / 'second').mkdir()
            other = World(d / 'second', w.mode)
            return w.commit(p, g, T0 + MIN), other.commit(p, g, T0 + MIN)
        self.assertAllModes(self.each_mode(threat), ('COMMITTED', 'COMMITTED'))

    # NC-13 (gap, PE-6 / D3): an exact retry is answered from the stored result before any grant
    # check, so a forged MAC after expiry still receives ALREADY_COMMITTED (as Cathedral C-F3).
    # No second effect occurs; what leaks is the stored result to an unauthenticated caller.
    def test_exact_retry_answered_before_signature_check_gap(self):
        def threat(w, d):
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            first = w.commit(p, g, T0 + MIN)
            retry = w.commit(p, dict(g, mac='0' * 64), T0 + 60 * MIN)
            return first, retry, w.owner.effects_of('g-1')
        self.assertAllModes(self.each_mode(threat), ('COMMITTED', 'ALREADY_COMMITTED', 1))

    # NC-16 (conforms on safety, not on form): an unreachable independent store stops the commit
    # with no state change or effect, but as an uncontrolled exception rather than a refusal code.
    def test_missing_authority_refuses_without_effect(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d, 'independent')
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            w.freshness.path.unlink()
            with self.assertRaises(FileNotFoundError):
                w.owner.commit(p, g, T0 + MIN)
            self.assertEqual((w.owner.value('counter-a'), w.owner.effects_of('g-1')), (0, 0))

    # New (gap, PE-5): a missing authority is silently re-created as genesis by Freshness(), so
    # deleting one file and reconstructing the host resurrects a consumed grant: the effect
    # happens twice. Cheaper than C13: no consistent old authority state is needed.
    def test_missing_authority_recreated_as_genesis_gap(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d, 'independent')
            p = proposal('op-1')
            g = w.grant(p, 'g-1')
            saved = w.checkpoint()
            self.assertEqual(w.commit(p, g, T0 + MIN), 'COMMITTED')
            w.restore(saved)
            self.assertEqual(w.commit(p, g, T0 + 2 * MIN), 'state_regressed')   # restore alone: refused
            w.freshness.path.unlink()
            rebuilt = World(d, 'independent')
            self.assertEqual(rebuilt.freshness.get(),
                             {'consumed': [], 'epoch': 0, 'journal_length': 0, 'time_floor': None})
            self.assertEqual(rebuilt.commit(p, g, T0 + 3 * MIN), 'COMMITTED')
            self.assertEqual(rebuilt.owner.effects_of('g-1'), 2)

    # NC-6 (gap, PE-4): proposal field types are not validated; bool and float amounts commit.
    def test_proposal_field_types_unvalidated_gap(self):
        def threat(w, d, amount):
            p = proposal('op-1', amount=amount)
            return w.commit(p, w.grant(p, 'g-1'), T0 + MIN), w.owner.value('counter-a')
        for amount, value in ((True, 1), (1.5, 1.5)):
            with self.subTest(amount=amount):
                self.assertAllModes(self.each_mode(lambda w, d: threat(w, d, amount)), ('COMMITTED', value))

    # NC-6 (conforms on safety, not on form): NaN and lone surrogates escape as uncontrolled
    # exceptions, after the grant check, with no state change, burn or effect.
    def test_malformed_values_escape_as_uncontrolled_exceptions(self):
        cases = ((proposal('op-1', amount=float('nan')), sqlite3.IntegrityError),
                 (proposal('op-\ud800'), UnicodeEncodeError))
        for p, error in cases:
            for mode in ResurrectionMatrix.MODES:
                with self.subTest(error=error.__name__, mode=mode), tempfile.TemporaryDirectory() as d:
                    w = World(d, mode)
                    g = w.grant(p, 'g-1')
                    with self.assertRaises(error):
                        w.owner.commit(p, g, T0 + MIN, caller_epoch=0 if mode == 'caller' else None)
                    self.assertEqual((w.owner.value('counter-a'), w.owner.effects_of('g-1')), (0, 0))
                    if w.freshness:
                        self.assertEqual(w.freshness.get()['consumed'], [])

if __name__ == '__main__':
    unittest.main()
