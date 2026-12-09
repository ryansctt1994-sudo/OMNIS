"""SENTINEL 001 synthetic data tests. No external tool or live target."""
import copy
import unittest

from sentinel import MAX_BYTES, VERSION, Scope, canonical, review, sha256


def encode(value):
    return canonical(value).encode("ascii")


def fixture(baseline="allowed", trial="denied", repeat="denied"):
    scope = Scope("S001", "a" * 40, "b" * 64, "c" * 64, "allowed", "denied")
    artifacts = {}
    packet = {"version": VERSION, "scope": scope.binding(), "evidence": []}
    for index, (role, outcome) in enumerate(zip(("baseline", "trial", "repeat"),
                                                 (baseline, trial, repeat))):
        aid = "artifact-" + str(index)
        raw = encode({"version": VERSION, "scope": scope.binding(), "role": role,
                      "run_id": "run-" + str(index), "observed": outcome})
        artifacts[aid] = raw
        packet["evidence"].append({"role": role, "artifact_id": aid, "sha256": sha256(raw)})
    return scope, packet, artifacts


class SentinelReviewTests(unittest.TestCase):
    def check(self, expected, s, p, a):
        self.assertEqual(review(s, encode(p), a), expected)

    def test_conforms_is_candidate_only(self):
        self.check("candidate_conforms", *fixture())

    def test_repeatable_deviation(self):
        self.check("candidate_deviation", *fixture(trial="allowed", repeat="allowed"))

    def test_disagreement(self):
        self.check("inconclusive_repeat", *fixture(repeat="allowed"))

    def test_bad_baseline(self):
        self.check("inconclusive_baseline", *fixture(baseline="denied"))

    def test_unknown_is_incomplete(self):
        self.check("incomplete", *fixture(trial="unknown"))

    def test_missing_artifact(self):
        s, p, a = fixture()
        del a["artifact-1"]
        self.check("incomplete", s, p, a)

    def test_wrong_scope(self):
        s, p, a = fixture()
        p["scope"]["subject_commit"] = "d" * 40
        self.check("rejected_scope", s, p, a)

    def test_scope_reuse_with_other_protocol(self):
        s, p, a = fixture()
        other = Scope(s.case_id, s.subject_commit, s.environment_sha256, "d" * 64,
                      s.baseline_expected, s.trial_expected)
        self.check("rejected_scope", other, p, a)

    def test_tampered_bytes(self):
        s, p, a = fixture()
        a["artifact-1"] = a["artifact-1"].replace(b'"denied"', b'"allowed"')
        self.check("rejected_record", s, p, a)

    def test_rehashed_wrong_scope_observation(self):
        s, p, a = fixture()
        a["artifact-1"] = a["artifact-1"].replace(b'"S001"', b'"S002"')
        p["evidence"][1]["sha256"] = sha256(a["artifact-1"])
        self.check("rejected_record", s, p, a)

    def test_duplicate_run(self):
        s, p, a = fixture()
        a["artifact-2"] = a["artifact-2"].replace(b'"run-2"', b'"run-1"')
        p["evidence"][2]["sha256"] = sha256(a["artifact-2"])
        self.check("rejected_record", s, p, a)

    def test_duplicate_role_and_artifact(self):
        for field in ("role", "artifact_id"):
            with self.subTest(field=field):
                s, p, a = fixture()
                p["evidence"][2][field] = p["evidence"][1][field]
                self.check("rejected_record", s, p, a)

    def test_untrusted_authority_field_refused(self):
        s, p, a = fixture()
        p["authorization"] = True
        self.check("rejected_record", s, p, a)

    def test_malformed_and_oversized(self):
        s, p, a = fixture()
        for raw in (b'{"x":1,"x":2}', b'[]', b'{"x":NaN}', b'\xff',
                    b' ' + encode(p), b'x' * (MAX_BYTES + 1)):
            with self.subTest(raw=raw[:20]):
                self.assertEqual(review(s, raw, a), "rejected_record")

    def test_unknown_role_type_and_digest(self):
        for field, value in (("role", []), ("sha256", True), ("artifact_id", "../x")):
            with self.subTest(field=field):
                s, p, a = fixture()
                p["evidence"][1][field] = value
                self.check("rejected_record", s, p, a)

    def test_missing_does_not_hide_invalid_record(self):
        s, p, a = fixture()
        del a["artifact-0"]
        a["artifact-1"] = b'{}'
        self.check("rejected_record", s, p, a)

    def test_deterministic_no_mutation(self):
        s, p, a = fixture()
        original = copy.deepcopy((p, a))
        for _ in range(3):
            self.check("candidate_conforms", s, p, a)
        self.assertEqual((p, a), original)

    def test_invalid_scope_cannot_be_used(self):
        with self.assertRaises(ValueError):
            Scope("S001", "a" * 40, "b" * 64, "c" * 64, "unknown", "denied")
        with self.assertRaises(TypeError):
            review({}, b'{}', {})
