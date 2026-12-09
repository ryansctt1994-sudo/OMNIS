# TASK 011: proof-to-runtime correspondence

Mandate 001, P1. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza`, PR #14 (draft, DO NOT MERGE).

**Rule applied throughout:** correctness of an implementation is never inferred from the existence, number or checked status of theorems. A property counts as corresponding only where a named specification, a named implementation function, a runtime enforcement point and controls are all present and linked. Where any link is missing, the gap is stated.

**Deliverables:**
- `REQUIREMENTS_TRACEABILITY_MATRIX.csv`: 20 properties. For each:
  - its specification and assumptions;
  - the implementation function and runtime enforcement point;
  - positive controls, negative controls and counterexamples;
  - the evidence source and the remaining correspondence gaps.
- `test_traceability_matrix.py`: every code object the matrix names (48 references) must exist. Properties that are not established may not be labelled TESTED. A renamed test was confirmed to fail the check (negative control run locally).

## 1. The central finding (INSPECTED)

**OMNIS has no formal specification of any property.** No TLA+, Lean, SMT, Alloy or Dafny artifact exists in this repository. Every TESTED row in the matrix rests on example-based tests over finite corpora (VERIFICATION_OF_VERIFICATION_010 §5), not on proof.

The formal artifacts that exist in Ryan's other repositories were read, not executed (B12):

| Artifact (read-only clone) | What it is | Status it claims | Correspondence to OMNIS |
|---|---|---|---|
| `weaver_os` `audit-package/formal/tla+/WitnessBoundary.tla` (@`f9b4a81`) | Bounded model: one counter, one command, three ledger blocks. Six actions; invariants `TypeOK`, `RejectedPreservesState`, `AcceptedOnlyAfterAction`, `VerifiedRequiresIntact`. | TLC: 917 states, 254 distinct, zero errors. One negative control is reported. | **None.** Its own README says it does not prove the Python implementation refines the model. See §2. |
| `weaver_os` `audit-package/formal/ccs/` (TLA+ schema, 12 proof obligations, counterexample suite) | An abstract governance model. It states `THEOREM Spec => []StateSafety`. | **All 12 obligations MODELED, evidence pending.** The theorem is stated without proof. | **None.** PO-005 (Chronicle append-only) and PO-008 (permission non-expansion) are analogues of matrix rows R10 and R07 only. |
| `lumen` `docs/FORMAL_VERIFICATION_TARGETS.md` | Targets and an ordering rule | "TLA+ / Lean / SMT authority: NONE; runtime binding: NOT ESTABLISHED" | None |
| `weaver_os` `formal/lean`, `formal/apalache` | Directories | **Empty** at this commit | — |

Ryan's Drive holds reports of further formal work: 21 SMT obligations replayed under Z3, and Lean audits and campaigns. Those are REPORTED only. They were not fetched into this public repository and not checked here.

## 2. Reading of the one model-checked artifact (INSPECTED)

WitnessBoundary is honest about its scope. Reading it closely gives three correspondence limits that apply to any attempt to cite it for OMNIS:

1. **`VerifiedRequiresIntact` holds by construction.**
   - `Verify` assigns `VERIFIED` exactly when `tampered = {} ∧ trustedKey ∧ pinnedHead`.
   - Every tampering action resets `decision` to `UNKNOWN`.
   - So the invariant restates the definition. It checks that the abstraction is self-consistent, not that any verifier is correct. This is the same class as the "A6 true by construction" note in Ryan's SMT records.
2. **`InvalidNeverMutates` is defined but not in the checked configuration,** and it is implied by `TypeOK` (`protected ∈ 0..1`) anyway.
3. **There is no coordinated rollback.**
   - `Truncate` falsifies `pinnedHead`, but nothing rolls back the pinned head *together with* the blocks.
   - That is OMNIS's C13. The model cannot express it, so it says nothing about the case OMNIS actually fails.

These are statements about the model as written. None is a claim that its TLC result is wrong.

## 3. Correspondence by property (summary of the matrix)

| Class | Rows | Formal spec | Runtime enforcement | Main gap |
|---|---|---|---|---|
| Kernel-enforced resource bounds | R01–R04 | none | **kernel** cgroup controllers. OMNIS checks the effective limits and observes outcomes. | The bound is the kernel's. OMNIS's claim is only that it configured and observed it, on two runner types (exploratory), with 4 INCONCLUSIVE of 76 (one on the reference host; one an early exit, not a stall). |
| Isolation and fail-closed | R05–R06 | none | bubblewrap namespaces; OMNIS refusal before launch | Preflight checks a fixed list of exposures. Reference host only. |
| Governed access | R07 | none (CCS PO-008 analogue, MODELED) | `governor.Broker` | No authenticated grant holder (B5) |
| Evidence binding and history | R08–R13 | none (WitnessBoundary and CCS PO-005 analogues, not bound) | OMNIS verifiers, **not** writers | Freshness, custody and authenticity are not established (B5, B6). C13 is undetectable locally. |
| Advisory classifiers | R14–R16 | none | OMNIS code | Inputs are self-asserted (L-F1, CX-SENTINEL-FABRICATION) |
| Protected effects | R17 | none; the TASK 012 specification is the first step | **none: no OMNIS effect exists** | Model only |
| Reporting honesty | R18 | none | CI steps | Vacuous tests; partial mutation coverage |
| Not claimed | R19–R20 | — | — | Rollback resistance and authenticated identity |

## 4. What a correspondence claim would require (PROPOSED order)

This adopts the ordering in Lumen's targets document, which is sound, for the one property where it is closest to feasible: R10 and R11, prefix-consistent history.

1. **Freeze the executable schema.** `chronicle_continuity` checkpoint format v1 is fixed, with tests.
2. **Write the model against that schema.** That means TLA+ variables named after the checkpoint fields, including an action that rolls back database and checkpoint *together*, so C13 is expressible and is **expected to violate** freshness.
3. **Model-check with pinned tool bytes.** The tool and its output are receipted (WitnessBoundary's pinning practice is a good template). That needs Ryan's approval to download and run TLC (B12-like).
4. **Bind model to code by refinement tests.** Generate traces from the model and replay them against `chronicle_continuity.verify`, and the reverse. Until that exists the status is "MODELED, not bound".
5. **Independent reproduction** by a non-originating operator before any promotion past MODEL_CHECKED.

### 4.1 Progress on R10 (B23 approved 2026-12-09)

| Step | Status |
|---|---|
| 1 Freeze schema | format `omnis-chronicle-continuity-v1` is the target; it was not formally frozen by a separate decision |
| 2 Model with C13 expressible | **done**: `formal/tla/ChronicleContinuity.tla` |
| 3 Model-check with pinned tool | **done**: TLC 2.19 (rev `5a47802`), jar SHA-256 recorded (trust on first use). No C13: no error, 27,297 distinct states. C13: violated, as expected. Negative-control verifier: violated. |
| 4 Bind by replay | **partly done**: `test_chronicle_model_replay.py` replays seeded random walks of the model on real stores. The verdicts agree at every step, and the C13 counterexample reproduces on real code. Two verifier mutants were caught. Not done: exhaustive trace replay, the reverse direction, and mechanical `.tla`-to-Python correspondence. |
| 5 Independent reproduction | **not done**. Promotion past MODEL_CHECKED needs a non-originating operator. |

R10's status is now **MODEL_CHECKED (bounded) and replay-bound (sampled)**. It is not refined and not reproduced. R11 is not modelled.

The first statement in §1, "no formal specification of any property", is superseded for R10 only.

## 5. Blockers

- **B23** (new, Ryan): whether to start formal modelling of R10 and R11 per §4. That needs a TLA+ toolchain download and its execution in this container.
- B5 and B6 bound everything in rows R08–R17.
- B12 limits sibling artifacts to INSPECTED.
