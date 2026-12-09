"""TASK 007: SENTINEL evidence custody.

Two kinds of test:
- GapTests close checks the TASK 007 mutation campaign showed test_sentinel did not exercise.
- CustodyLimitTests pin what review() CANNOT establish. A passing limit test means the
  limitation is still present and still documented. It is not a guarantee, and a
  candidate_conforms result there is the defect being demonstrated, not a success.
"""
import unittest

from sentinel import MAX_BYTES, VERSION, Scope, canonical, parse, review, sha256
from test_sentinel import encode, fixture


def observation(scope, role, run, observed, **extra):
    return encode({"version": VERSION, "scope": scope.binding(), "role": role,
                   "run_id": run, "observed": observed, **extra})


def rebind(packet, artifacts, index, raw):
    """Replace one referenced artifact and make the packet's digest agree (a consistent forger)."""
    aid = packet["evidence"][index]["artifact_id"]
    artifacts[aid] = raw
    packet["evidence"][index]["sha256"] = sha256(raw)


class GapTests(unittest.TestCase):
    def check(self, expected, s, p, a):
        self.assertEqual(review(s, encode(p), a), expected)

    def test_parse_refuses_well_formed_oversized_record(self):
        raw = encode({"pad": "x" * MAX_BYTES})
        self.assertGreater(len(raw), MAX_BYTES)
        with self.assertRaises(ValueError):
            parse(raw)

    def test_wrong_number_of_entries(self):
        for keep in (0, 1, 2):
            with self.subTest(keep=keep):
                s, p, a = fixture()
                p["evidence"] = p["evidence"][:keep]
                self.check("rejected_record", s, p, a)

    def test_entry_with_extra_or_missing_field(self):
        for change in ({"note": "x"}, None):
            with self.subTest(change=change):
                s, p, a = fixture()
                if change:
                    p["evidence"][1].update(change)
                else:
                    del p["evidence"][1]["role"]
                self.check("rejected_record", s, p, a)

    def test_repeated_role_with_matching_observation(self):
        # The duplicated entry's observation is rewritten to agree, so only the role check can refuse.
        s, p, a = fixture()
        p["evidence"][2]["role"] = "trial"
        rebind(p, a, 2, observation(s, "trial", "run-2", "denied"))
        self.check("rejected_record", s, p, a)

    def test_repeated_artifact_id_is_refused_even_when_absent(self):
        # With the artifact present the role binding also refuses; absent, only the ID check does.
        s, p, a = fixture()
        p["evidence"][2]["artifact_id"] = p["evidence"][1]["artifact_id"]
        del a[p["evidence"][1]["artifact_id"]]
        self.check("rejected_record", s, p, a)

    def test_observation_with_extra_field(self):
        for extra in ({"verified": True}, {"authorization": "granted"}, {"note": "x"}):
            with self.subTest(extra=extra):
                s, p, a = fixture()
                rebind(p, a, 1, observation(s, "trial", "run-1", "denied", **extra))
                self.check("rejected_record", s, p, a)

    def test_observation_role_must_match_entry_role(self):
        # A failing baseline relabelled from a trial run must not stand in for the control.
        s, p, a = fixture(baseline="denied")
        rebind(p, a, 0, observation(s, "trial", "run-0", "allowed"))
        self.check("rejected_record", s, p, a)


class CustodyLimitTests(unittest.TestCase):
    """Each test pins a limitation SENTINEL_001.md §3 states. See SENTINEL_CUSTODY_007.md."""

    def test_fabricated_consistent_evidence_is_indistinguishable(self):
        # Whoever writes both the packet and the artifacts decides the classification:
        # nothing here was observed, and the result is still candidate_conforms.
        scope = Scope("S001", "a" * 40, "b" * 64, "c" * 64, "allowed", "denied")
        artifacts, evidence = {}, []
        for role, observed in (("baseline", "allowed"), ("trial", "denied"), ("repeat", "denied")):
            raw = observation(scope, role, "invented-" + role, observed)
            artifacts["forged-" + role] = raw
            evidence.append({"role": role, "artifact_id": "forged-" + role, "sha256": sha256(raw)})
        packet = {"version": VERSION, "scope": scope.binding(), "evidence": evidence}
        result = review(scope, encode(packet), artifacts)
        self.assertEqual(result, "candidate_conforms")
        self.assertIs(type(result), str)   # a label only: no custody, signer, time or verification

    def test_selective_reporting_is_undetectable(self):
        # A contradicting run held by the host but not referenced changes nothing.
        s, p, a = fixture()
        a["artifact-3"] = observation(s, "repeat", "run-3", "allowed")
        self.assertEqual(review(s, encode(p), a), "candidate_conforms")

    def test_replay_of_the_same_packet_is_accepted(self):
        # No clock, nonce or consumption record: the same submission classifies again, forever.
        s, p, a = fixture()
        self.assertEqual([review(s, encode(p), a) for _ in range(2)], ["candidate_conforms"] * 2)

    def test_distinct_run_ids_do_not_show_distinct_executions(self):
        # Trial and repeat with identical content except the self-asserted run ID.
        s, p, a = fixture()
        rebind(p, a, 1, observation(s, "trial", "same-process-a", "denied"))
        rebind(p, a, 2, observation(s, "repeat", "same-process-b", "denied"))
        self.assertEqual(review(s, encode(p), a), "candidate_conforms")

    def test_non_discriminating_control_is_accepted(self):
        # S-F1: the scope allows baseline_expected == trial_expected. An instrument stuck on one
        # value then "conforms": the baseline cannot show the instrument could see a difference.
        scope = Scope("S001", "a" * 40, "b" * 64, "c" * 64, "denied", "denied")
        artifacts, evidence = {}, []
        for role in ("baseline", "trial", "repeat"):
            raw = observation(scope, role, "run-" + role, "denied")
            artifacts[role] = raw
            evidence.append({"role": role, "artifact_id": role, "sha256": sha256(raw)})
        packet = {"version": VERSION, "scope": scope.binding(), "evidence": evidence}
        self.assertEqual(review(scope, encode(packet), artifacts), "candidate_conforms")

    def test_environment_and_protocol_digests_are_not_checked_against_anything(self):
        # Any 64 hex characters are accepted; the scope does not know what they describe.
        scope = Scope("S001", "0" * 40, "0" * 64, "0" * 64, "allowed", "denied")
        self.assertEqual(scope.binding()["environment_sha256"], "0" * 64)


if __name__ == '__main__':
    unittest.main()
