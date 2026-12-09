"""PRAXIS-CONVERGENCE-001: exact byte intake, legacy ASCII profile."""
import hashlib
import unittest

import sentinel


class CanonicalIntakeTests(unittest.TestCase):
    def test_nested_golden_bytes(self):
        value = {'z': ['é', {'b': False, 'a': 7}], 'a': None}
        expected = b'{"a":null,"z":["\\u00e9",{"a":7,"b":false}]}'
        self.assertEqual(sentinel.canonical(value).encode('ascii'), expected)
        self.assertEqual(sentinel.parse(expected), value)

    def test_nested_duplicate_key_refused(self):
        with self.assertRaises(ValueError):
            sentinel.parse(b'{"a":[{"b":1,"b":2}]}')

    def test_escaped_alias_duplicate_refused(self):
        with self.assertRaises(ValueError):
            sentinel.parse(b'{"a":1,"\\u0061":2}')

    def test_nested_key_order_refused(self):
        with self.assertRaises(ValueError):
            sentinel.parse(b'{"a":{"z":0,"b":1}}')

    def test_nonfinite_nested_numbers_refused(self):
        for number in (b'NaN', b'Infinity', b'-Infinity', b'1e400', b'-1e400'):
            with self.subTest(number=number), self.assertRaises(ValueError):
                sentinel.parse(b'{"a":[' + number + b']}')

    def test_invalid_byte_encoding_refused(self):
        for raw in (b'{"a":"\xff"}', b'\xef\xbb\xbf{}', '{"a":"é"}'.encode('utf-8')):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                sentinel.parse(raw)

    def test_nul_trailing_bytes_refused(self):
        for raw in (b'{}\x00', b'{}{}', b'{}\n'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                sentinel.parse(raw)

    def test_exact_size_boundary(self):
        raw = b'{"a":"' + b'x' * (sentinel.MAX_BYTES - 8) + b'"}'
        self.assertEqual(len(raw), 8192)
        self.assertEqual(sentinel.parse(raw), {'a': 'x' * 8184})
        with self.assertRaises(ValueError):
            sentinel.parse(raw[:-2] + b'x"}')

    def test_non_bytes_refused(self):
        for raw in ('{}', bytearray(b'{}'), memoryview(b'{}'), None):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                sentinel.parse(raw)

    def test_legacy_profile_differences_retained(self):
        # B10 remains open; these are compatibility observations, not WX-CJSON-1 conformance.
        for raw in (b'{"a":-0.0}', b'{"a":9007199254740993}', b'{"a":"\\ud800"}'):
            with self.subTest(raw=raw):
                self.assertEqual(sentinel.canonical(sentinel.parse(raw)).encode('ascii'), raw)


class ObservationIntakeTests(unittest.TestCase):
    def fixture(self):
        scope = sentinel.Scope('case', 'a' * 40, 'b' * 64, 'c' * 64, 'allowed', 'denied')
        entries, artifacts = [], {}
        for role in sentinel.ROLES:
            raw = sentinel.canonical({'version': sentinel.VERSION, 'scope': scope.binding(),
                                      'role': role, 'run_id': role,
                                      'observed': 'allowed' if role == 'baseline' else 'denied'}).encode('ascii')
            artifacts[role] = raw
            entries.append({'role': role, 'artifact_id': role,
                            'sha256': hashlib.sha256(raw).hexdigest()})
        packet = {'version': sentinel.VERSION, 'scope': scope.binding(), 'evidence': entries}
        return scope, packet, artifacts

    def classify(self, scope, packet, artifacts):
        return sentinel.review(scope, sentinel.canonical(packet).encode('ascii'), artifacts)

    def test_positive_control(self):
        self.assertEqual(self.classify(*self.fixture()), 'candidate_conforms')

    def test_rehashed_duplicate_observation_refused(self):
        scope, packet, artifacts = self.fixture()
        raw = artifacts['trial'].replace(b'"observed":"denied"', b'"observed":"allowed","observed":"denied"')
        self.assertNotEqual(raw, artifacts['trial'])
        artifacts['trial'] = raw
        packet['evidence'][1]['sha256'] = hashlib.sha256(raw).hexdigest()
        self.assertEqual(self.classify(scope, packet, artifacts), 'rejected_record')

    def test_rehashed_noncanonical_observation_refused(self):
        scope, packet, artifacts = self.fixture()
        raw = artifacts['trial'] + b'\n'
        artifacts['trial'] = raw
        packet['evidence'][1]['sha256'] = hashlib.sha256(raw).hexdigest()
        self.assertEqual(self.classify(scope, packet, artifacts), 'rejected_record')

    def test_valid_but_unbound_observation_refused(self):
        scope, packet, artifacts = self.fixture()
        value = sentinel.parse(artifacts['trial'])
        value['run_id'] = 'changed-trial'
        artifacts['trial'] = sentinel.canonical(value).encode('ascii')
        self.assertEqual(self.classify(scope, packet, artifacts), 'rejected_record')


if __name__ == '__main__':
    unittest.main()
