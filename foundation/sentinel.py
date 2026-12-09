"""SENTINEL 001: offline review of bounded, normalized security observations.

No scanning, execution, network, filesystem access, ledger writes or authority.
A matching digest binds bytes, not the truth or independence of observations.
"""
from dataclasses import dataclass
import hashlib
import json
import re

from strict_json import load_exact

MAX_BYTES = 8192
VERSION = "sentinel-review-v1"
ROLES = ("baseline", "trial", "repeat")
OUTCOMES = frozenset({"allowed", "denied", "matched", "mismatched",
                      "within_limit", "exceeded", "absent", "present", "unknown"})


def canonical(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False,
                      sort_keys=True, separators=(",", ":"))


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def token(value):
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", value) is not None


def hex_digest(value, size=64):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{" + str(size) + "}", value) is not None


def parse(raw):
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("invalid record size")
    return load_exact(raw.decode("ascii"), canonical, "invalid record")


@dataclass(frozen=True)
class Scope:
    """Host-created review plan; never construct from a submitted packet."""
    case_id: str
    subject_commit: str
    environment_sha256: str
    protocol_sha256: str
    baseline_expected: str
    trial_expected: str

    def __post_init__(self):
        if not (token(self.case_id) and hex_digest(self.subject_commit, 40)
                and hex_digest(self.environment_sha256)
                and hex_digest(self.protocol_sha256)):
            raise ValueError("invalid scope identity")
        for outcome in (self.baseline_expected, self.trial_expected):
            if type(outcome) is not str or outcome not in OUTCOMES or outcome == "unknown":
                raise ValueError("invalid expected outcome")

    def binding(self):
        return {"case_id": self.case_id, "subject_commit": self.subject_commit,
                "environment_sha256": self.environment_sha256,
                "protocol_sha256": self.protocol_sha256}


def review(scope, packet_bytes, artifacts):
    """Return a candidate classification only.

    artifacts is a host-supplied dictionary of normalized observation bytes,
    never a directory, URL, or resolver supplied by the packet. The caller
    must separately establish custody, authorization and observation validity.
    No result constitutes verification, independence or permission to act.
    """
    if type(scope) is not Scope or type(artifacts) is not dict:
        raise TypeError("trusted Scope and local artifact dictionary required")
    binding = scope.binding()
    try:
        packet = parse(packet_bytes)
        if set(packet) != {"version", "scope", "evidence"} or packet["version"] != VERSION:
            raise ValueError("invalid packet shape")
        if packet["scope"] != binding:
            return "rejected_scope"
        entries = packet["evidence"]
        if type(entries) is not list or len(entries) != len(ROLES):
            raise ValueError("invalid evidence list")
        ids, seen_roles, runs, outcomes = set(), set(), set(), {}
        missing = False
        for entry in entries:
            if type(entry) is not dict or set(entry) != {"role", "artifact_id", "sha256"}:
                raise ValueError("invalid evidence entry")
            role, aid, claimed = entry["role"], entry["artifact_id"], entry["sha256"]
            if (type(role) is not str or role not in ROLES or role in seen_roles
                    or not token(aid) or aid in ids or not hex_digest(claimed)):
                raise ValueError("invalid or repeated evidence reference")
            seen_roles.add(role)
            ids.add(aid)
            if aid not in artifacts:
                missing = True
                continue
            raw = artifacts[aid]
            observation = parse(raw)
            if sha256(raw) != claimed:
                raise ValueError("artifact digest mismatch")
            if set(observation) != {"version", "scope", "role", "run_id", "observed"}:
                raise ValueError("invalid observation shape")
            if observation["version"] != VERSION or observation["scope"] != binding or observation["role"] != role:
                raise ValueError("observation binding mismatch")
            run, observed = observation["run_id"], observation["observed"]
            if (not token(run) or run in runs or type(observed) is not str
                    or observed not in OUTCOMES):
                raise ValueError("invalid or repeated run")
            runs.add(run)
            outcomes[role] = observed
        if missing or "unknown" in outcomes.values():
            return "incomplete"
        if outcomes["baseline"] != scope.baseline_expected:
            return "inconclusive_baseline"
        if outcomes["trial"] != outcomes["repeat"]:
            return "inconclusive_repeat"
        return ("candidate_conforms" if outcomes["trial"] == scope.trial_expected
                else "candidate_deviation")
    except (ValueError, TypeError, RecursionError):
        return "rejected_record"
