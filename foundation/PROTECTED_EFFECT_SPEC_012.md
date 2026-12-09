# TASK 012: protected-effect specification (design preparation)

Mandate 001, P1. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza`, PR #14 (draft, DO NOT MERGE).

**Status: PROPOSED design; decisions D1–D8 RATIFIED by Ryan as recommended (2026-12-09, "I ratify"; see §9). Step 2 (synthetic specimen) approved and done.**
- This document authorises nothing.
- It adds no production code and grants no operational authority.
- It does not start PRAXIS Phase 1 or 2.
- Nothing below may be implemented as live authority until the decisions in §8 are ratified by Ryan.

The only executable artifact in this area is still the synthetic test specimen `resurrection_model.py`, together with `test_resurrection.py` (TASK 006). It uses HMAC in place of signatures and is not runtime authority.

**Sources:**
- `resurrection_model.py` and `test_resurrection.py`;
- GUARDIAN_AUTHORITY_005_006.md (Cathedral ADR-0001 INSPECTED; findings C-F1 to C-F3);
- LOGOS_CONTRACTS_008.md (binding, profiles, H6);
- CHRONICLE_CONTINUITY_004.md (C13);
- PROOF_RUNTIME_CORRESPONDENCE.md (R17).

## 1. Problem statement

A *protected effect* is a state change on a resource. It happens only if all of these hold:
1. an authorised party approved it;
2. the approval covers exactly that proposal;
3. the approval has not been revoked, has not expired and has not been used before;
4. the change happens at most once, even across crashes, retries and restores;
5. whether it happened is established by someone other than the party that performed it.

TASK 006 showed where the inspected design and simple variants fail. A caller-supplied epoch or time defeats revocation and expiry (C-F1). A restore from backup resurrects consumed grants (C-F2). A coordinated rollback of every local freshness source is undetectable locally (C13).

## 2. Parties and trust boundaries

| Party | Holds | Must not hold or do | Trusted for |
|---|---|---|---|
| **Proposer** (agent, model, user) | the proposal text | any key; any epoch, time or verification flag the owner would accept | nothing |
| **Issuer** | the grant-signing key | the resource; write access to the owner's database | deciding *whether* a proposal is authorised |
| **Resource owner** | the resource, its database and the pinned issuer public key(s) | **any signing key** (it must not be able to mint grants); trust in caller-supplied epochs, times or digests | applying exactly the authorised change, at most once |
| **Freshness authority** | revocation epochs, the consumed-grant set, the time floor and the journal-length high-water mark | control by the same party that can roll back the owner (§6.7) | refusing stale or replayed authority |
| **Effect observer** | read access to the effect's target | write access to the owner, or reliance on the owner's own log | establishing that the effect occurred, once |
| **Host** | process construction and configuration (key pins, store locations) | — | wiring the parties correctly. The specification states this assumption; it cannot enforce it. |

**Separation requirement:** issuer ≠ owner ≠ freshness authority ≠ observer, as *control domains*, not merely as processes.

A design in which one operator controls all four can satisfy every check in §4 and still give no protection against that operator. §6.7 states the consequence.

## 3. Objects

**Proposal.**
- Bytes under a named canonical profile. The candidate is WX-CJSON-1 (LOGOS_CONTRACTS_008.md §5, unratified, B10). Until it is ratified, `omnis-utf8-v0`.
- Fields: `profile`, `operation_id`, `owner_id`, `resource`, `verb`, `arguments`, `precondition` (digest of the resource state the proposal was written against), `proposer`.
- `proposal_digest` = SHA-256 of **the exact bytes**.

**Grant.**
- Fields: `grant_id`, `issuer_key_id`, `owner_id`, `profile`, `proposal_digest`, `operation_id`, `resource`, `verb`, `policy_epoch`, `revocation_epoch`, `not_before`, `expires_at`, `max_uses` (= 1), `signature`.
- The signature covers the canonical bytes of every other field.
- No algorithm field: the algorithm is fixed by the owner's configuration, not negotiated by the grant.

**Receipt.**
- Fields: `operation_id`, `grant_id`, `proposal_digest`, `status`, `owner_journal_index`, `observer_attestation` (absent until §4.8).
- `status` is one of `REFUSED(code)`, `PREPARED`, `COMMITTED_LOCAL`, `DISPATCHED`, `CONFIRMED`, `UNCONFIRMED`, `DIVERGED`.
- Only the observer moves a receipt to `CONFIRMED` or `DIVERGED`.

## 4. Requirements

Each requirement names the failure it prevents. Negative controls are listed in §5.

**PE-1. Exact proposal binding.**
- The owner computes `proposal_digest` itself, from the proposal bytes it received, under the profile named in the grant.
- It compares that to the grant's digest **by bytes**.
- It never accepts a caller-supplied digest, an "expected digest", or a semantic-equivalence verdict.
- The PRAXIS literal stance is preserved: a re-serialised but "equivalent" proposal is a different proposal.
- *Prevents:* CX-RECEIPT-EXPECTED-DIGEST, profile confusion (H-class canonicalisation drift) and argument substitution.

**PE-2. Field binding.**
- `owner_id`, `resource`, `verb` and `operation_id` in the grant equal those in the proposal, and the owner's own identity.
- A grant for another owner is refused even if its signature is valid.
- *Prevents:* cross-owner and cross-resource replay.

**PE-3. Separate issuer and owner.**
- The owner holds only public keys, pinned by the host, selected by `issuer_key_id` from the pin set.
- An unknown key id is refused.
- The owner has no code path that produces a signature.
- *Prevents:* owner self-authorisation. This is the HMAC limit of `resurrection_model.py`, which ADR-0001 also rejects.

**PE-4. Signature verification.**
- Verify with the pinned key over the canonical grant bytes before any state-changing step.
- Use a scheme with no malleability that matters here. Ed25519 is the candidate (decision D1, B5).
- Refuse on any parse, profile or encoding error (malformed Unicode, NaN or infinity, duplicate keys) **before** verification, using the strict parser (`strict_json`).
- Validate proposal field types against a schema: integers are integers, and `bool` is not an integer. A refusal is a refusal code, not an uncontrolled exception. The synthetic model commits `True` and `1.5` as amounts, and lets NaN and lone surrogates escape as `IntegrityError` and `UnicodeEncodeError` (characterised; no state change results).
- *Prevents:* forged and altered grants, and parser-differential grants.

**PE-5. Freshness and revocation.**
- The current `revocation_epoch`, `policy_epoch` and time floor come from the freshness authority, read inside the commit.
- They are **never** arguments supplied by the caller (C-F1).
- Rules:
  - `grant.revocation_epoch ≠ current` → refuse;
  - `now < time floor` → refuse (`clock_regressed`);
  - outside `[not_before, expires_at)` → refuse;
  - the owner's journal length below the authority's high-water mark → refuse (`state_regressed`).
- If the authority is unreachable, the commit is **refused**: fail closed. The liveness cost is accepted (D4).
- **Genesis is explicit.** Creating an authority is a distinct, recorded operation. After genesis, a missing or empty authority is *unreachable* (refuse), never *new*. An owner whose journal is non-empty must refuse to pair with a genesis-state authority. *Prevents:* CX-AUTHORITY-GENESIS-ON-MISSING. In the synthetic model, deleting the authority's file and reconstructing the host resurrects a consumed grant, so the effect happens twice. This needs no consistent old state, unlike C13 (`test_resurrection.SpecificationGapTests.test_missing_authority_recreated_as_genesis_gap`).
- *Prevents:* revoked or expired grants via caller argument (C-F1), clock rollback, and database-only restores.

**PE-6. Single-use consumption.**
- `grant_id` is added to the authority's consumed set **before** the local commit.
- A crash between the two leaves the grant spent with no effect. That costs liveness, never safety. This ordering is the one `resurrection_model.Owner.commit` already tests.
- A local `consumed` table is kept as a mirror, never as the authority (C-F2).
- `operation_id` is idempotent. An exact retry (same proposal digest, same grant id) returns the stored receipt. Any other reuse of an `operation_id` is refused (`operation_conflict`).
- **Retry ordering (D3):** the stored receipt is returned only after the grant's signature verifies. This is stricter than C-F3, where the exact retry is answered before any validation.
- *Prevents:* double spend, operation-id reuse with changed semantics, and replay after restore.

**PE-7. Atomic local commitment.**
- One local transaction holds the precondition check, state change, consumed mirror, journal append, outbox entry and receipt.
- If the precondition digest does not match the current state, the result is `REFUSED(precondition_mismatch)`.
- Commit produces `COMMITTED_LOCAL`.
- External effects are dispatched **only** from the outbox, after commit, with `operation_id` as the external idempotency key.
- *Prevents:* partial local state, and effects without a journal record.

**PE-8. Independent effect observation.**
- After dispatch, the observer reads the effect target, never the owner's journal or outbox.
- It attests one of:
  - **observed exactly once** → `CONFIRMED`;
  - **not observed** within the observation window → `UNCONFIRMED`;
  - **observed more than once, or observed without a journal entry** → `DIVERGED`.
- The owner's own report of an effect is labelled REPORTED, never CONFIRMED.
- *Prevents:* an experimental component grading its own effect. It also addresses H6 (an effect declared complete without a recorded event).

**PE-9. Crash reconciliation.** On restart, the owner reconciles every operation that is not terminal. The decision depends on where the crash occurred:

| Crash point | Authority state | Local state | Observer | Action |
|---|---|---|---|---|
| before burn | not consumed | none | — | none. The grant is still usable before expiry. |
| after burn, before local commit | consumed; journal high-water mark advanced | none; local journal one short | nothing | **governed reconciliation step:** append a local journal entry `grant_spent_no_effect(grant_id)` so the local journal reaches the authority's mark, and record the receipt as `REFUSED(grant_spent_no_effect)`. **Never** re-commit with the same grant; the issuer may issue a new one. Without this step the owner refuses *every* later operation as `state_regressed` (TASK 006, independent mode). |
| after local commit, before dispatch | consumed | `COMMITTED_LOCAL`, outbox pending | nothing | dispatch from the outbox (idempotent key) |
| after dispatch, before confirmation | consumed | `DISPATCHED` | ask the observer | `CONFIRMED`, or `UNCONFIRMED`. Re-dispatch **only** if the observer reports not-observed **and** the target honours the idempotency key. Otherwise escalate. |
| any | consumed | any | effect seen twice, or with no journal entry | `DIVERGED`. Escalate to a human. No automatic compensation. |

*Prevents:* lost effects, duplicated effects, and silent recovery from an inconsistent state.

**Known gap carried from TASK 006.** In `test_interrupted_transaction_recovery`, independent mode is safe but permanently not live after a crash between burn and commit, because the model has no reconciliation step. The first row of the table above is the specified fix. The reconciliation entry is itself a state change, so it must be authorised: either by the freshness authority's record of the burn, or by a human (D8). Otherwise it becomes a path by which a caller can advance the journal at will.

**PE-10. C13 coordinated rollback (stated limit, not a claim).**
- If the owner's database, its local freshness mirror **and** the freshness authority are all rolled back together, no check in PE-1 to PE-9 can detect it. TASK 006 shows this as `test_coordinated_database_and_checkpoint_rollback`, which is resurrected in every mode.
- The specification therefore requires two things:
  - the freshness authority is under a control domain distinct from whoever can restore the owner (§2);
  - the authority's state is itself anchored in a party that can show append-only history, such as an external witness or transparency log (B6).
- **Rollback resistance is NOT CLAIMED** for any deployment in which one party controls all of these (matrix R19).
- The residual mitigation is detective, not preventive. PE-8's observer, if independent, sees a resurrected effect as a second occurrence (`DIVERGED`).

## 5. Negative controls (mandatory before any implementation is called TESTED)

"Existing" means a test in `test_resurrection.py` against the synthetic model. Each must be re-targeted at any real implementation. "To write" means no control exists yet.

| # | Attack or fault | Expected | Control |
|---|---|---|---|
| NC-1 | Proposal re-serialised (semantically equal, different bytes) | `proposal_digest_mismatch` | to write (`test_logos_contracts.ExactBindingTests` covers PRAXIS, not effects) |
| NC-2 | Caller supplies an "expected digest" or verified flag | ignored; owner recomputes | to write |
| NC-3 | Grant for another owner or resource, validly signed | `binding_mismatch` | resource: `SpecificationGapTests.test_resource_binding_mismatch_refused` (conforms). Owner: `test_grant_replays_across_owners_gap`, a **gap**: the model has no owner identity, so the grant commits on both owners. |
| NC-4 | Owner attempts to mint a grant | impossible: no signing path, no private key | to write (structural: the key material is absent) |
| NC-5 | Forged or altered signature; unknown key id | `grant_signature_invalid` | `test_ordinary_rejections_in_every_mode` (HMAC stand-in); key id to write |
| NC-6 | Malformed Unicode, NaN, duplicate keys, wrong types | refused before verification, with a refusal code | characterised: `test_malformed_values_escape_as_uncontrolled_exceptions` (safe, but not a refusal code) and `test_proposal_field_types_unvalidated_gap` (**gap**: `bool` and `float` commit). Duplicate keys do not arise in the model's in-memory input. |
| NC-7 | Revoked grant, no rollback | `revoked` | `test_revocation_without_rollback` |
| NC-8 | Revoked grant after the database is restored from backup | `revoked` (independent mode) | `test_revoked_grant_restored_from_backup` |
| NC-9 | Old epoch or time passed by the caller | refused: no such parameter exists | `caller` mode in `test_revoked_grant_restored_from_backup` and `test_expired_grant_after_clock_rollback` shows the failure. The design removes the parameter. |
| NC-10 | Clock set back; clock and database rolled back | `clock_regressed` / `expired` | `test_expired_grant_after_clock_rollback`, `test_expired_grant_after_clock_and_database_rollback` |
| NC-11 | Consumed grant restored from obsolete state | `grant_consumed` / `state_regressed` | `test_consumed_grant_restored_from_obsolete_state`, `test_consumed_grant_restored_then_journal_regrown` |
| NC-12 | `operation_id` reused with changed semantics | `operation_conflict` | `test_operation_id_reuse_with_changed_semantics` |
| NC-13 | Exact retry after expiry, with an invalid signature | refused (D3) | `test_exact_retry_answered_before_signature_check_gap`, a **gap**: `ALREADY_COMMITTED` is returned to a forged MAC. No second effect. |
| NC-14 | Crash after burn, before commit | no effect; grant spent; no reuse; **later operations still live after reconciliation** | partial: `test_interrupted_transaction_recovery` shows safety (no effect, no reuse), and in independent mode also the liveness failure (`state_regressed` for everything). The reconciliation control: to write. |
| NC-15 | Stale authorisation after recovery | refused | `test_stale_authorization_following_recovery` |
| NC-16 | Freshness authority unreachable | refused (fail closed) | `test_missing_authority_refuses_without_effect`: safe, no effect, but an uncontrolled `FileNotFoundError` rather than a refusal code |
| NC-21 | Authority deleted, then host reconstructed | refused: the authority is missing, not new | `test_missing_authority_recreated_as_genesis_gap`, a **gap**: genesis is re-created silently, and **the effect happens twice** |
| NC-17 | Precondition digest stale | `precondition_mismatch` | to write |
| NC-18 (**H6**) | Effect occurs with no journal entry; journal entry with no effect | observer → `DIVERGED`; `UNCONFIRMED` | to write. **Mandatory:** carried from LOGOS_CONTRACTS_008.md §4. |
| NC-19 | Effect dispatched twice (lost acknowledgement, retried without idempotency) | observer → `DIVERGED` | to write |
| NC-20 (**C13**) | Database, mirror and authority rolled back together | **resurrected**: documented limit; only the observer detects | `test_coordinated_database_and_checkpoint_rollback` (pinned limit). Detection control to write. |

Count, all on a synthetic model, 21 controls:
- **9 pre-existing:** NC-5, 7–12, 15 and 20. NC-5 (key id) and NC-20 (detection) each also have a part still to write.
- **5 characterised in the follow-up** (`SpecificationGapTests`): NC-3, 6, 13, 16 and 21. Of these, NC-3 (owner), NC-6 (types), NC-13 and NC-21 are pinned **gaps**.
- **1 partial:** NC-14 (reconciliation).
- **6 to write:** NC-1, 2, 4, 17, 18 and 19. NC-2, NC-4, NC-17, NC-18 and NC-19 need structures the model does not have: a digest parameter, key separation, a precondition, an observer.

**Negative control on the gap tests (follow-up).** Two faithful fixes were applied to a scratch copy of the model, never to the repository:
- genesis recorded by a marker, refusing when the store goes missing afterwards;
- a MAC-only check before an exact retry.

Each fix was detected by exactly its own gap test, and by nothing else in `test_resurrection.py`.

## 6. What a conforming implementation would still not establish

1. **Authenticity of the issuer's decision.** A valid signature shows key possession, not that the decision was right (B5).
2. **Freshness against a colluding operator** (PE-10, R19).
3. **Observer honesty.** The observer is trusted for `CONFIRMED`. If it is a component of the system under test, that violates "do not allow an experimental architecture to grade its own performance".
4. **Refinement.** No formal model of this protocol exists (B23). §4 is prose. Model-checking PE-5, PE-6 and PE-10 first, with C13 expressed and expected to violate freshness, is the recommended order (PROOF_RUNTIME_CORRESPONDENCE.md §4).

## 7. Proposed bounded increments (none started)

1. **Specification review** of this document by a reviewer other than its author.
2. **Synthetic-model upgrade (test specimen only, no authority).** Extend `resurrection_model.py` to:
   - remove the caller-epoch path from the default;
   - add the D3 retry ordering, the precondition digest, and an outbox plus a fake observer;
   - add the PE-9 reconciliation step;
   - write NC-1, NC-2, NC-4, NC-6, NC-13 and NC-16 to NC-19, and complete NC-3 and NC-14.
   Standard library only. HMAC stays as the stand-in and remains labelled as one.
3. **Signature scheme.** Only after D1, and only with approval of the dependency, because Ed25519 needs a non-stdlib package or `cryptography`.
4. **Independent freshness authority design** after D2 (B6), including how its custody is evidenced.
5. **TLA+ model of PE-5, PE-6 and PE-10** after B23.

## 8. Decisions required (Ryan)

| # | Decision | Recommendation (not authorisation) | Blocks |
|---|---|---|---|
| D1 | Signature scheme and dependency | Ed25519, as in Cathedral ADR-0001; review before adoption (B5) | PE-3, PE-4 |
| D2 | Who controls the freshness authority, and how its history is anchored | A separate control domain with external append-only anchoring (B6) | PE-5, PE-6, PE-10 |
| D3 | Exact-retry ordering | Verify the signature before returning the stored receipt | PE-6 |
| D4 | Behaviour when the authority is unreachable | Fail closed | PE-5 |
| D5 | Canonical profile for proposal and grant bytes | WX-CJSON-1 once ratified (B10); `omnis-utf8-v0` until then | PE-1, PE-4 |
| D6 | Observer identity and independence | Not a component of the system under test | PE-8 |
| D7 | Whether to file C-F1 and C-F2 as review items on the Cathedral repository | Founder's call. Nothing has been filed. | — |
| D8 | Who authorises a crash-reconciliation entry (PE-9) | The freshness authority's burn record; a human for `DIVERGED` | PE-9 |

## 9. Ratification and step 2 result

**Ratification (2026-12-09).** Ryan replied "I ratify" to a request to ratify D1–D8 or B20. It is recorded as ratifying **D1–D8 as recommended in §8**. Three limits on that reading:
- **B20 is not treated as ratified.** It changes PR #10's interface, which the mandate requires to be explicit.
- **D7** carries no recommendation and **authorises no filing** on the Cathedral repository.
- **D1** ratifies the *choice* of Ed25519. Installing a dependency for it is a separate approval, not given.

**Step 2 (approved the same day).**
- The specimen is a **new** module, `protected_effect_model.py`, with tests in `test_protected_effect_model.py`.
- `resurrection_model.py` was not extended, contrary to the wording of §7. It stays unchanged as the TASK 006 baseline: its three-mode threat table and its `SpecificationGapTests` are the record the specification argues from.
- The new specimen is standard library only, uses HMAC as the stand-in, and holds **no authority**.

| Control | TASK 006 baseline | Step 2 specimen |
|---|---|---|
| NC-1 re-serialised proposal | not modelled (dict input) | refused: `malformed_proposal` (exact canonical bytes) |
| NC-2 caller digest, epoch, time or flag | caller epoch accepted in `caller` mode | no such parameter; the signature is pinned by test |
| NC-3 owner binding | **gap**: commits on both owners | `binding_mismatch`, for both the grant field and the proposal field |
| NC-4 owner cannot mint | not demonstrable | **still not demonstrable**: HMAC (D1 dependency pending) |
| NC-5 unknown key id | n/a | `unknown_issuer_key` |
| NC-6 malformed or wrong types | **gap**: `bool` and `float` commit; uncontrolled exceptions | all refused with `malformed_proposal` / `malformed_grant` |
| NC-13 forged exact retry | **gap**: `ALREADY_COMMITTED` | `grant_signature_invalid` |
| NC-14 crash after burn | safe but permanently not live | `reconcile()` → `spent_no_effect`; grant never reused; **live again** |
| NC-16 authority unreachable | uncontrolled `FileNotFoundError` | `authority_unreachable` |
| NC-17 stale precondition | not modelled | `precondition_mismatch` |
| NC-18 H6 | not modelled | `audit()` reports unrecorded and unobserved effects |
| NC-19 lost acknowledgement | not modelled | not re-dispatched even on a non-idempotent target; the Observer detects a duplicate |
| NC-20 C13 | resurrected, effect twice | **still not prevented** (PE-10). Absorbed by an idempotent target; on a non-idempotent target, detected only by the Observer (`DIVERGED`) |
| NC-21 authority deleted, then genesis | **gap**: effect twice | `authority_unreachable`, then `authority_mismatch` after re-genesis |
| Restore + reconcile | n/a | `DIVERGED`: reconciliation does not legitimise a restore after a real effect |

**Tests and mutation.** 27 tests. 20 mutants, each removing one protection: **18 of 20 killed at first**. The two survivors exposed missing tests:
- **M3:** the owner binding via the grant field;
- **M9:** the local consumed mirror when the authority's burns are lost.

Both were added; **20 of 20 killed** (`integration_001/task012_mutations.py`, `evidence/task012-mutations.txt`).

**Defect found in my own first draft and fixed before any test ran.** `reconcile()` re-dispatched pending outbox rows without asking the Observer, which PE-9 forbids. A crash between the effect and the outbox update would then have doubled the effect on a non-idempotent target. The M16 mutant reinstates that code and is killed.

**What remains unestablished.**
- NC-4 (HMAC, D1).
- Any custody property of the Authority or the Observer (B6, D2, D6).
- C13 prevention.
- Refinement against a formal model (B23, in progress).

### 9.1 Defects in the step 2 specimen found by independent review (PR #15)

PR #15 (`research/praxis-convergence-001` at `f48c434`, based on `6537422`) was **inspected, not executed** here. It reports four defects in `protected_effect_model.py`. Each was checked against the code at `6537422` by reading it, and **each is genuine**:

| # | Defect | Contradicts |
|---|---|---|
| PE-F1 | An exact retry verifies the MAC and matches the stored `(digest, grant_id)`, but never checks that the grant **binds this proposal**. A validly signed grant for another proposal with the same `grant_id` gets the stored receipt. No effect repeats. | D3 |
| PE-F2 | `reconcile()` dispatches pending outbox rows **before** examining burns, so it releases an effect in the same call that then reports `DIVERGED` | PE-9 ("DIVERGED changes nothing") |
| PE-F3 | A pending row the Observer sees **twice** is marked dispatched, and the result is `RECONCILED` | PE-8 and PE-9 |
| PE-F4 | The Observer and `audit()` key on `operation_id` only. A target entry with a different grant or amount counts as `CONFIRMED`, and the audit is clean. | PE-8, H6 |

The step 2 summary above ("every pinned gap in the baseline is closed in the specimen except NC-4") was **overstated**. It held for the gaps then pinned, but the specimen had these four further defects. My 20 mutants did not target retry-time binding, reconciliation ordering, multiplicity or effect identity, so 20/20 killed said nothing about them. This is the "passing tests ≠ comprehensive assurance" limit, shown on my own work.

PR #15 fixes PE-F1 in its branch (binding checked on retry) and pins PE-F2 to PE-F4 as gaps. A correction for PE-F2 to PE-F4 is reported as local "Batch 006" work, which is **not in the repository** and not counted here. No fix was made on this branch, to avoid diverging from PR #15, which edits the same file. Merging PR #15 is Ryan's decision (B24).

