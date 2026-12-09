# Open blockers (Mandate 001)

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza`, PR #14 (draft, do not merge). Each item names who can unblock it and where its evidence is. Nothing here is resolved by this document.

| # | Blocker | Blocks | Needs | Evidence |
|---|---|---|---|---|
| B1 | **Oracle 003 intermittent stall** on the default runner: **2 INCONCLUSIVE in 40** memory executions (`01b8d82`…`3d73a23`), both on the default runner (`7284727` suite step, `4eab47f` report step). INCONCLUSIVE turned the job red only in the suite step: the report step stayed green (CX-REPORT-GREEN-INCONCLUSIVE, corrected). Exploratory observations, not a reliability estimate. | Oracle 003 passing both CI gates consistently (TASK 003) | Reviewer or founder decision on the next step. Changing criteria, deadlines or quotas to suppress it is ruled out. The discriminating experiment (a CPU-quota arm) waits for B2. | WEAVER_ORACLE_003.md §6.1–6.5 |
| B2 | Freeze and authorization of the 20-attempt containment protocol, with Amendment A | Any confirmatory containment claim | Founder | CONTAINMENT_QUALIFICATION_PROTOCOL_001.md |
| B3 | A second, separately administered host | Protocol campaign; cross-domain evidence | Founder | Protocol §Campaign |
| B4 | **Resolved at `7c53745`:** the diagnostic control passed on both runner types after the fsync change (one run each). Kept here for the record. | — | — | WEAVER_ORACLE_003.md §6.5–6.6 |
| B5 | Key custody for authenticated record identity, signed checkpoints and authenticated grants; approval for the `cryptography` dependency (Ed25519) | TASK 004 "authenticated record identity"; TASK 005 authenticated issuance; TASK 012 | Founder | CHRONICLE_CONTINUITY_004.md §6; GUARDIAN_AUTHORITY_005_006.md §5 |
| B6 | An independently controlled checkpoint and freshness store | Detecting C13 and authority resurrection in practice | Founder (infrastructure; no publication is authorized, per mandate rule 9) | CHRONICLE_CONTINUITY_004.md §4; GUARDIAN_AUTHORITY_005_006.md §4.1 |
| B7 | Locations of the Cathedral **Rust runtime**, GIE, Choir and Decision Memory | TASK 005 review scope; TASK 009 | Founder | GUARDIAN_AUTHORITY_005_006.md §1; REPOSITORY_AUDIT_001.md §6 |
| B8 | The seven reference documents (December 6 GIE Master Overview, Current State R001, R15-R2 Overview, Grand Convergence v21.1 Draft, Lumen Adversarial Validation, Proof-to-Runtime Research, Open Blockers) | Reconciliation and traceability deliverables | Founder | REPOSITORY_AUDIT_001.md §6 |
| B9 | Process-mode policy decision | Restricting plain process mode to trusted fixtures | Founder | PROCESS_MODE_POLICY_001.md (PROPOSED) |
| B10 | WX-CJSON-1 alignment of OMNIS serializers and the strict reader (this changes pinned digests) | Cross-runtime determinism | Founder | CHRONICLE_CONTINUITY_004.md §3.1 |
| B11 | Whether to file Cathedral review items C-F1 (caller-supplied time and epochs) and C-F2 (consumed grants share the state database) upstream | Cathedral hardening | Founder | GUARDIAN_AUTHORITY_005_006.md §3 |
| B12 | Whether executing sibling repositories' code (for example Cathedral's tests) is permitted under the rule against running model-generated code | Moving TASK 005 items from INSPECTED to TESTED | Founder | GUARDIAN_AUTHORITY_005_006.md §1 |
| B13 | Network and credential choice for PRAXIS Phase 0 | PRAXIS live runs (paused by "no live API expenditure") | Founder | PRAXIS_002_PHASE0.md |
| B14 | Merges of PRs #9–#14 | Everything downstream of integration | Founder only | INTEGRATION_DEPENDENCY_MAP.md |
| B15 | SENTINEL (#10) red job: root cause INCONCLUSIVE, and independence from SENTINEL not proven | Closing #10's CI record | Evidence that does not exist yet | REPOSITORY_AUDIT_001.md §5.1 |
| B16 | Oracle 002 (#13) never ran CI on its own PR; cause unknown | #13's own CI record (its code ran via PR #14) | Investigation of workflow triggers, or a founder re-run | REPOSITORY_AUDIT_001.md §5.2 |
| B17 | CI evidence artifacts cannot be downloaded from this session (artifact storage host not on the network allowlist) | Retaining artifact zips. Job logs carry the same suite output through `tee`. | Environment setting (optional) | WEAVER_ORACLE_003.md §6.1 |
| B18 | **Resolved:** `isolation_status.py` arithmetic is now a pure `tally()` with direct tests (`test_isolation_status.py`), and `exit_status()` fails on any executed-inconclusive case. Kept here for the record. | — | — | WEAVER_ORACLE_003.md §6.7 |
| B19 | Mutation testing covers only Tasks 004 and 006; vacuous or wrongly asserting tests elsewhere are undetected | Claims about test strength outside those modules | Founder: module order and time budget | VERIFICATION_OF_VERIFICATION_010.md §5 |
| B20 | SENTINEL `Scope` accepts `baseline_expected == trial_expected`, so a non-discriminating control conforms (S-F1). The fix (refuse, or label separately) changes PR #10's contract. | Trusting any SENTINEL baseline | Reviewer or founder | SENTINEL_CUSTODY_007.md §4 |
