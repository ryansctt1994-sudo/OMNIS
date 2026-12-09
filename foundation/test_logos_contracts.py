"""TASK 008: verification contracts of the verifiers OMNIS already has (LOGOS is not implemented).

Pins, per verifier, what it binds and what it does not. A test named *_pinned demonstrates a
limitation or finding that is still present; it passing is not a guarantee. See
LOGOS_CONTRACTS_008.md. Nothing here changes a verifier; the PRAXIS literal verifier (arm D)
is exercised as-is.
"""
import copy
import os
import tempfile
import unicodedata
import unittest

import evidence
import praxis
import sentinel
from receipts import RecordedExecution, digest, verify
from strict_json import load_exact
from test_execution import fixture, lookup

ASCII, UTF8 = sentinel.canonical, evidence.canonical


def accepts(text, serialize):
    try:
        load_exact(text, serialize, 'refused')
        return True
    except ValueError:
        return False


class ExactBindingTests(unittest.TestCase):
    """strict_json.load_exact binds a value to its exact stored text, per serializer."""

    def test_non_finite_numbers_refused_by_both_serializers(self):
        for text in ('{"a":NaN}', '{"a":Infinity}', '{"a":-Infinity}', '{"a":1e400}'):
            with self.subTest(text):
                self.assertEqual((accepts(text, ASCII), accepts(text, UTF8)), (False, False))

    def test_duplicate_keys_and_reformatting_refused(self):
        for text in ('{"a":1,"a":2}', '{"a": 1}', '{"b":1,"a":2}', ' {"a":1}', '[1]', '"x"'):
            with self.subTest(text):
                self.assertEqual((accepts(text, ASCII), accepts(text, UTF8)), (False, False))

    def test_one_value_has_exactly_one_accepted_text_per_serializer(self):
        # ASCII serializer: escaped form only. UTF-8 serializer: raw form only.
        self.assertEqual((accepts('{"a":"\\u00e9"}', ASCII), accepts('{"a":"é"}', ASCII)), (True, False))
        self.assertEqual((accepts('{"a":"\\u00e9"}', UTF8), accepts('{"a":"é"}', UTF8)), (False, True))

    def test_binding_is_exact_not_semantic(self):
        # NFC and NFD spell the same text; they are different values with different digests.
        nfc, nfd = '{"a":"é"}', unicodedata.normalize('NFD', '{"a":"é"}')
        self.assertTrue(accepts(nfc, UTF8) and accepts(nfd, UTF8))
        self.assertNotEqual(evidence.fingerprint({'a': 'é'}),
                            evidence.fingerprint({'a': unicodedata.normalize('NFD', 'é')}))

    def test_wx_cjson_divergences_pinned(self):
        # B10: accepted here, outside WX-CJSON-1 (CHRONICLE_CONTINUITY_004.md §3.1).
        for text in ('{"a":1.5}', '{"a":[{"b":0.1}]}', '{"a":-0.0}', '{"a":9007199254740993}'):
            with self.subTest(text):
                self.assertEqual((accepts(text, ASCII), accepts(text, UTF8)), (True, True))
        self.assertTrue(accepts('{"a":"\\ud800"}', ASCII))      # escaped lone surrogate
        self.assertTrue(accepts('{"a":"\ud800"}', UTF8))         # raw lone surrogate

    def test_raw_lone_surrogate_fails_later_not_at_admission_pinned(self):
        # L-F3: admitted by load_exact(UTF-8), then fingerprinting fails with a different error.
        with self.assertRaises(UnicodeEncodeError):
            evidence.fingerprint({'a': '\ud800'})


class ReceiptSubstitutionTests(unittest.TestCase):
    """receipts.verify binds a receipt to an expected digest and to a replay of private inputs."""

    def run_(self, *ids):
        inputs = fixture()
        run = RecordedExecution(*inputs, total_budget=4)
        for i in ids:
            run.execute('one', lookup(i))
        run.finish('one', 'partial', gaps=['synthetic'])
        run.finish('two', 'cancelled', gaps=['synthetic'])
        return inputs, run.seal()

    def test_genuine_receipt_of_another_run_refused(self):
        inputs, first = self.run_('A', 'B')
        _, second = self.run_('A')
        self.assertNotEqual(digest(first), digest(second))
        verify(second, digest(second), *inputs, total_budget=4)       # genuine in its own right
        with self.assertRaisesRegex(ValueError, 'digest or version'):
            verify(second, digest(first), *inputs, total_budget=4)    # substituted for the first

    def test_substitution_succeeds_if_the_expected_digest_is_substituted_too_pinned(self):
        # The expected digest is the whole defence: verify() cannot know which run was meant.
        inputs, first = self.run_('A', 'B')
        _, second = self.run_('A')
        self.assertEqual(verify(second, digest(second), *inputs, total_budget=4), second['report'])

    def test_receipt_under_other_configuration_refused(self):
        inputs, receipt = self.run_('A')
        with self.assertRaisesRegex(ValueError, 'configuration'):
            verify(receipt, digest(receipt), *inputs, total_budget=5)

    def test_envelope_and_version_bound(self):
        inputs, receipt = self.run_('A')
        extra = dict(receipt, verified=True)
        other = dict(receipt, version='omnis-execution-receipt-v2')
        for changed in (extra, other):
            with self.subTest(sorted(changed)), self.assertRaises(ValueError):
                verify(changed, digest(changed), *inputs, total_budget=4)

    def test_missing_report_entries_refused(self):
        inputs, receipt = self.run_('A', 'B')
        cut = copy.deepcopy(receipt)
        cut['report']['journal'] = cut['report']['journal'][:1]
        with self.assertRaises(ValueError):
            verify(cut, digest(cut), *inputs, total_budget=4)


class ProvenanceAdmissionTests(unittest.TestCase):
    """evidence.Assessment's grade gate checks the shape of declared provenance, not its truth."""

    BASE = dict(id='a1', namespace='n', subject='s', snapshot='sn', revision=1, auditor='au', report='r',
                rubric='ru', reported_grade='V5', requested_grade='V5', claim_scope='c', locators=['l'],
                limitations=None)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def admitted(self, **changes):
        stage = evidence.Stage(os.path.join(self.tmp.name, f'{len(os.listdir(self.tmp.name))}.db'))
        try:
            stage.ingest([dict(self.BASE, **changes)], [])
            return True
        except ValueError:     # pydantic ValidationError is a ValueError
            return False
        finally:
            stage.close()

    def test_grade_without_evidence_refused(self):
        self.assertFalse(self.admitted(evidence=None))
        self.assertFalse(self.admitted(evidence=[], requested_grade='V3', reported_grade='V3'))

    def test_shared_root_refused_for_v5(self):
        self.assertFalse(self.admitted(evidence=[{'reference': 'A', 'roots': ['r']}, {'reference': 'B', 'roots': ['r']}]))
        self.assertFalse(self.admitted(evidence=[{'reference': 'A', 'roots': ['r']}, {'reference': 'B', 'roots': ['r ']}]))

    def test_strict_types(self):
        for change in ({'revision': True}, {'revision': 1.0}, {'subject': '\ud800'}, {'unknown': 1}):
            with self.subTest(change):
                self.assertFalse(self.admitted(evidence=[{'reference': 'A', 'roots': ['x']},
                                                         {'reference': 'B', 'roots': ['y']}], **change))

    def test_self_declared_independence_admitted_pinned(self):
        # L-F1: V5 independence is the submitter's own claim. Invented roots pass the gate.
        self.assertTrue(self.admitted(evidence=[{'reference': 'A', 'roots': ['me']},
                                                {'reference': 'B', 'roots': ['also-me']}]))

    def test_case_variant_of_one_root_counts_as_disjoint_pinned(self):
        # L-F1: the same repository spelled twice satisfies "disjoint declared roots".
        self.assertTrue(self.admitted(evidence=[{'reference': 'A', 'roots': ['github.com/x/y']},
                                                {'reference': 'B', 'roots': ['GitHub.com/x/y']}]))


class LiteralVerifierTests(unittest.TestCase):
    """PRAXIS arm D's verifier, exercised unchanged: exact sentence binding and missing-evidence refusal."""
    S = 'Water boils at 100 C at sea level.'
    T = 'The moon orbits Earth.'
    U = 'Café opens at nine.'

    def setUp(self):
        class Host:
            pass
        self.host = Host()
        self.host.retrieved = {'doc1': praxis.SEPARATOR.join([self.S, self.T]), 'doc2': self.U}

    def kept(self, text, locator, quote=None, copies=1, claims=None):
        if claims is None:
            ev = [{'locator': locator, 'quote': text if quote is None else quote}] * copies
            claims = [{'text': text, 'evidence': ev}]
        return praxis.GovernedTools.verified(self.host, {'claims': claims})

    def test_exact_retrieved_sentence_kept(self):
        self.assertEqual(len(self.kept(self.S, 'doc1#0')), 1)

    def test_everything_but_the_exact_sentence_refused(self):
        for text, locator, quote in (
                ('At sea level water boils at 100 C.', 'doc1#0', None),       # paraphrase
                (self.S, 'doc1#0', self.T),                                     # quote is another sentence
                (self.S, 'doc1#1', None), (self.S, 'doc1#9', None),            # wrong or absent index
                (self.S, 'doc9#0', None),                                       # not retrieved
                (self.S + ' ', 'doc1#0', None), ('Water boils at 100 C', 'doc1#0', None),
                (unicodedata.normalize('NFD', self.U), 'doc2#0', None),         # same text, other bytes
                (self.S + praxis.SEPARATOR + self.T, 'doc1#0', None)):          # spans two sentences
            with self.subTest(text=text[:30], locator=locator):
                self.assertEqual(self.kept(text, locator, quote), [])

    def test_missing_or_multiple_evidence_refused(self):
        self.assertEqual(self.kept(None, None, claims=[{'text': self.S, 'evidence': []}]), [])
        self.assertEqual(self.kept(self.S, 'doc1#0', copies=2), [])
        self.assertEqual(praxis.GovernedTools.verified(self.host, {}), [])

    def test_locator_aliases_pinned(self):
        # L-F2: the index is parsed with isdigit()/int(), so several strings name one sentence.
        # The claim must still equal that sentence exactly; only the locator is not an exact identifier.
        for locator in ('doc1#01', 'doc1#١', 'doc1#１'):
            with self.subTest(locator=locator):
                self.assertEqual(len(self.kept(self.T, locator)), 1)


if __name__ == '__main__':
    unittest.main()
