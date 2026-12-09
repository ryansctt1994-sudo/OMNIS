# GUARDIAN authority (Mandate TASK 005) and authority resurrection (TASK 006)

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza` (PR #14, draft, do not merge). Labels: TESTED (executed here), INSPECTED (code read, not executed), REPORTED (a source's own claim), BLOCKED, MODELED.

## 1. Sources

| Source | Where | State |
|---|---|---|
| OMNIS GUARDIAN | `governor.py` (`Grant`, `Broker`), `execution.py` (`Execution`) | TESTED (existing suite) |
| Cathedral authority spine | `ryansctt1994-sudo/Weaver--Cathedral-` @ `c78b90b098085b97baeecdb2cf5058b67d5836b5` (MIT): `ADR/0001-protected-effect-boundary.md`, `core/authority/protected_commit.py`, `forge/demos/*` | INSPECTED. **Not executed:** much of the code was written by other agents, and the standing rule forbids running model-generated code. Its tests were not run here. |
| Cathedral **Rust runtime** | Not found: no `.rs` or `Cargo.toml` on the default branch or on any of the 25 branch tips of Weaver--Cathedral-, nor in `cathedral-verified` (`f33260f`) or `Weaver_Os` (`f9b4a81`) | **BLOCKED.** The founder needs to say where it lives. |
| GIE, Choir | Not located (REPOSITORY_AUDIT_001 §6) | **BLOCKED** |

## 2. TASK 005: OMNIS GUARDIAN against the list

OMNIS GUARDIAN today is a **read-only query broker** inside one trusted host process. It has no protected effects, so most of the list asks for mechanisms it does not have.

| Property | OMNIS GUARDIAN | Label |
|---|---|---|
| Authenticated grant issuance | **Absent.** A `Grant` is a frozen dataclass built by the host; `Execution` accepts only `type(g) is Grant`. Grants never cross the worker boundary, and the worker cannot supply one (existing `self_grant` / `forged_standing` worker tests). Authenticity therefore equals the host process boundary. There is no cryptographic issuance. | TESTED (existing) |
| Exact proposal-to-grant binding | **Absent.** Grants are per-track capability sets (IDs, actions, budgets), not bound to a proposal digest. | INSPECTED |
| Scope and resource ownership | **Present for reads.** An ID allowlist, an action set and budgets are enforced by the `Broker`, which owns its frozen snapshot. | TESTED (existing) |
| Expiration and revocation | **Absent.** There are budgets (steps, results, depth, session), but no time and no revocation. | INSPECTED |
| Single-use consumption | **Partial.** Each operation is charged to a budget. That is exhaustion, not single-use grants. | TESTED (existing) |
| Replay prevention | **Not applicable to reads.** `receipts.verify` replays a journal deterministically, which is verification, not replay prevention. | TESTED (existing) |
| Commit-time authorization | **Present.** Every request is validated by `Broker._validate` at execution time, with no prior advisory decision. | TESTED (existing) |
| Atomic local transactions | **Not applicable** (no writes under authority). `LedgerV2` writes are transactional but carry no authority model. | INSPECTED |
| Owner enforces, advisory does not decide | **Holds for reads.** The `Broker` is the resource side and enforces. SENTINEL is advisory and holds no authority (SENTINEL_001). | TESTED (existing) |

**Conclusion.** No OMNIS component performs a protected effect under authenticated authority yet. That is the subject of TASK 012 (the integrated protected-effect specimen), which is not started.

## 3. TASK 005: Cathedral ADR-0001 (INSPECTED)

What the design has, read from `protected_commit.py`:
- Ed25519 grants, with the issuer key outside the owner.
- An exact proposal digest (JCS), and owner, resource, verb and operation binding.
- Policy and revocation epochs and a time window.
- A `grants_consumed` table for single use, and operation-ID idempotency.
- One SQLite transaction for state, consumption, journal, outbox and result.
- Fault-injection and process-crash tests; `PREPARED`, kept distinct from external confirmation.
- ADR-0001 names its own limits: privileged host, multi-host, external witness and "external freshness anchoring".

Findings:

| # | Finding | Evidence | Consequence |
|---|---|---|---|
| C-F1 | `commit_increment(now=, current_policy_epoch=, current_revocation_epoch=)`: **the current time and both epochs are caller arguments.** The owner holds no epoch or time state of its own. | `protected_commit.py:408–416, 396–406`. Every caller passes constants (`forge/demos/protected_effect_001/run.py:72–74`, `os_roles.py:70`, `external_effect_001/run.py:96`). | Revocation and expiry are only as strong as whoever calls the owner. This is mode `caller` in §4: a revoked or expired grant is accepted whenever the caller supplies the old epoch or an earlier time. It conflicts with "never accept caller-supplied verification flags as proof". |
| C-F2 | Consumed grants live in the same database as the protected state. | `protected_commit.py:276` (`grants_consumed`), `:456`. | Restoring the database from a backup resurrects consumed grants. For an external effect already dispatched from the outbox, the effect can happen twice. This is mode `local` in §4. |
| C-F3 | An exact retry returns the stored result before grant validation, even after expiry. | `protected_commit.py:429–441`; their test `test_exact_retry_is_idempotent_even_after_original_grant_expires`. | Intended. Noted so it is not mistaken for a bypass. |

These findings come from reading the code, not from running it. They should go to the Cathedral repository as review items. That requires the founder's decision, and nothing was filed.

## 4. TASK 006: resurrection regressions (TESTED on a synthetic model)

`resurrection_model.py` is a **test specimen**: not runtime authority, and not Cathedral's code. It follows ADR-0001's shape: exact binding, epochs, a time window, single use, one local transaction, and an effects log standing in for the outside world. Its freshness source is one of three modes:
- **`caller`:** epoch and time are arguments (as in C-F1);
- **`local`:** the epoch, a persisted time floor and consumed grants live in the owner's own database (as in C-F2);
- **`independent`:** the epoch, time floor, consumed register and journal length are also kept in a separately controlled store that rolling back the owner's database does not roll back.

HMAC stands in for signatures; rollback threats do not depend on the scheme. `test_resurrection.py` has 13 tests. Every mode passes the positive controls: commit, exact retry, ordinary rejections, single use and revocation without rollback. So a reject-everything owner fails.

| Threat | `caller` | `local` | `independent` |
|---|---|---|---|
| Consumed grant restored from obsolete state | **resurrected** (effect twice) | **resurrected** | refused (`state_regressed`) |
| … then the journal regrown to its old length | **resurrected** | **resurrected** | refused (`grant_consumed`) |
| Revoked grant restored from backup | **accepted** | **accepted** | refused (`revoked`) |
| Expired grant after a clock rollback | **accepted** | refused (`clock_regressed`) | refused |
| Expired grant after clock **and** database rollback | **accepted** | **accepted** | refused (`state_regressed`) |
| Coordinated rollback of database and checkpoint, the independent store included (C13) | **resurrected** | **resurrected** | **resurrected** (pinned limit) |
| Stale authorization after recovery from a pre-incident backup | **accepted** | **accepted** | refused; a new post-recovery grant commits |
| Interrupted transaction (crash before COMMIT) | atomic; retry applies once | atomic; retry applies once | **safe but wedged:** the independent store advanced, so the owner refuses everything (`state_regressed`) until a governed reconciliation, which the model does not have |
| Operation ID reused with changed semantics | refused | refused | refused |

Mutation check (`integration_001/task006_mutations.py`; `evidence/task006-mutations.txt`): **10 of 10 mutants killed**. The first run had 2 survivors: the independent consumed register and the operation-conflict branch. Both exposed missing tests, which were added (the regrown-journal threat and the semantics-reuse case).

### 4.1 Which threat models need independently controlled freshness infrastructure

| Threat model | What suffices | Label |
|---|---|---|
| The caller can choose the epoch or the time | Nothing in the owner. The owner must hold or fetch freshness itself (C-F1). | TESTED (model) |
| Clock set back, owner state intact | A time floor persisted in the owner's own store | TESTED (model) |
| Owner database restored (backup, snapshot, VM rollback), external world not rolled back | **Independently controlled freshness**: revocation epoch, consumed register, time floor and state length held outside the owner's rollback domain | TESTED (model) |
| Recovery from a pre-incident backup | Independent freshness, plus a governed recovery step that bumps the epoch | TESTED (model) |
| The database **and** every freshness source rolled back together (C13) | **Nothing local.** Freshness held by a party the roller-back does not control, and that custody cannot be verified by this code. | TESTED (pinned limit) |
| A crash between the independent write and the local commit | Independent freshness makes this safe but not live. A two-phase or reconciliation protocol is needed for liveness. | TESTED (model); protocol PROPOSED |

## 5. Not done, and why

- **Authenticated issuance in OMNIS.** Ed25519 needs the `cryptography` package, which is a new dependency and needs approval. Key custody is a founder decision (also CHRONICLE_CONTINUITY_004 §6).
- **Running Cathedral's tests:** see §1.
- **Filing C-F1 and C-F2 upstream:** founder decision.
- **TASK 012** (integrated protected-effect specimen): not started. This model would be its rollback test bed.
