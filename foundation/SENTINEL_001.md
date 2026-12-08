# SENTINEL 001 — Adversarial security assurance: evidence review

Status: **first standalone defensive prototype; review pending.** Based on the integrated foundation at 61879b9a026017372bd2e5c4c5caa50885b4c67c. No deployment, scanning, live provider use, attack tooling, changes to host policy, or autonomous remediation. This increment does not change PRAXIS 002, its manifests, or PR #9. Grand Convergence remains WEAVER OS × ForgeWorld × OMNIS.

## 1. Purpose and boundary

SENTINEL receives candidate security observations for accountable review. It is not an offensive agent, a scanner, or a grant issuer. GUARDIAN alone governs action; WEAVER governs execution; LOGOS evaluates evidence; CHRONICLE may later preserve approved review history; PRAXIS measures experimental outcomes. SENTINEL must never promote a finding or authorize remediation from its own classification.

The upstream CyberStrike README describes a baseline / test / comparative-confirmation pattern, provider normalization, security methodology organization and reporting. Those are useful design references, not evidence that its tools work securely. Source inspected: https://github.com/ryansctt1994-sudo/CyberStrike/blob/main/README.md (Git blob f25d9ee208855ff4c30ed982f99d5fb06d3f0cb9), LICENSE (AGPL-3.0), package.json (Bun/TypeScript), CODE_OF_CONDUCT.md (authorized testing only). No third-party code, skills, payloads, credentials or dependencies imported. Any later use requires an independent license, supply-chain, data-handling and scope review. No runtime integration is proposed.

## 2. Existing control coverage and open research

The following is a proposed evaluation map, not a new test result. Reuse the existing checks before inventing new controls. Keep security separate from intelligence quality.

| Domain | Existing foundation reference | Further evidence needed |
|---|---|---|
| Authority and access | governor.py; test_governor.py; test_execution.py | independently reviewed scope and authorization fixtures |
| Untrusted input | test_runtime.py; strict_json.py; test_foundation_integrity.py | normalized observation records with explicit negative controls |
| Memory and correction | ledger_v2.py; test_ledger_v2.py; test_reaudit.py | longitudinal evaluation, separate from PRAXIS primary score |
| Provenance | receipts.py; commitments.py; consistency.py; corresponding tests | externally retained trusted heads and custody review |
| Isolation and limits | test_isolation.py; test_containment.py; REFERENCE_HOST.md | second non-GitHub host; no claim of arbitrary-code safety |
| Financial governance | praxis.py; test_praxis.py | real provider accounting and reservation validation; PR #9 separately reviewed |
| Privacy | explicit Broker projection; reference-host isolation checks | review live transport, credentials, retention and actual egress controls |
| Supply chain | INTEGRITY_001.md and existing CI | repeat dependency review against pinned artifacts; report limitations |

## 3. Implemented review boundary

The standard-library-only module sentinel.py reuses strict_json.load_exact. The host supplies a frozen Scope with a case ID, exact subject commit, environment digest, protocol digest and two expected normalized outcomes. The external packet cannot define expected behavior, request a grant, specify a target URL, or supply a filesystem path.

The packet is canonical ASCII JSON, at most 8 KiB. It references exactly three distinct normalized observation records: baseline, trial, repeat. Each reference contains an opaque artifact ID and SHA-256 of the exact artifact bytes. The host supplies the artifact bytes in an in-memory dictionary. No path or network resolution takes place. Each observation repeats the scope and role, carries a distinct run ID, and records one of the fixed observed outcomes. Unknown fields, malformed records, repeated identifiers and scope/digest mismatches are refused. Missing or unknown evidence is incomplete rather than successful.

The expected outcomes in the host scope must be chosen in advance by a reviewer, not inferred from the submission. The first slice has no clock, signature, identity, authorization or persistence service.

| Result | Interpretation |
|---|---|
| candidate_conforms | baseline expected; trial and repeat agree with the specified expectation |
| candidate_deviation | baseline expected; trial and repeat agree with one another but differ from the specified expectation |
| inconclusive_baseline | the baseline does not meet its specified expectation |
| inconclusive_repeat | trial and repeat disagree |
| incomplete | referenced evidence missing or reports unknown |
| rejected_scope | packet does not match trusted scope |
| rejected_record | malformed, inconsistent, duplicate or altered record |

All classifications are provisional and grant no authority. Matching SHA-256 proves only correspondence to the referenced bytes. The module does not know whether an observation is true, whether two run IDs represent distinct executions, whether its author is independent, whether a complete artifact set was supplied, or whether the environment and protocol digests correspond to real conditions. Normalization itself can be biased. A hostile reporter can fabricate a consistent packet and artifacts. The host must retain trusted originals, bind normalized observations to them, verify actual execution and arrange independent adjudication before any finding is confirmed. The review plan also requires a separate authorization record before real assessments, which this prototype does not implement.

## 4. Synthetic acceptance plan

test_sentinel.py covers normal conformance/deviation, baseline failure, disagreement, missing/unknown evidence, scope replay, altered bytes, rehashed mismatched observations, duplicate roles/artifacts/runs, malformed/oversized records, unauthorized metadata and deterministic non-mutation. These tests validate the review contract only, not OMNIS containment or CyberStrike.

Run from repository root:
```
python -m unittest discover -s foundation -p test_sentinel.py -v
python -m unittest discover -s foundation -v
```

For future real evaluation: freeze the complete case registry and expected results before collection; retain all planned cases including skipped, failed and missing; measure separately by domain (false alerts, missed deviations, incomplete observations, reproducibility and review effort). Do not aggregate into a security score. Report disagreements and negative results. Keep no personal data or raw secrets in public artifacts. No selective reruns or self-confirmation. A change in the protocol or target commit invalidates reuse of the previous scope for the new assessment.

## 5. Next gates

1. Review this small prototype and CI on its own branch. No automatic merge.
2. Design a host-owned, signed or independently retained scope and observation custody scheme, with expiry/revocation and explicit permission boundaries.
3. Map existing synthetic checks to the contract using non-sensitive retained artifacts and independent expected-result definitions. Do not interpret test skips as passes.
4. Consider a manually mediated, sanitized report interchange only after the contract is reviewed; external tools remain untrusted and receive no OMNIS credentials, private memory, direct execution rights or network permissions from this component.
5. Any real security assessment requires separate written authorization, explicit targets, limits, a dedicated disposable environment and human oversight.

No live inference, provider contact, CyberStrike execution or deployment is part of this increment. No external sharing or partner commitments.
