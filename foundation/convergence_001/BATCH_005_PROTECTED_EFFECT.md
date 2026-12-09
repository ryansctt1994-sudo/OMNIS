# PRAXIS-CONVERGENCE-001 — Batch 005: protected-effect correspondence

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Parent 48d5d29ccc917d5fdc5678235cc19f2d861862ce.
Synthetic model only; no external effects, new dependencies or sibling code execution.

## Source and acceptance
[Cathedral protected-commit tests](https://github.com/ryansctt1994-sudo/Weaver--Cathedral-/blob/c78b90b098085b97baeecdb2cf5058b67d5836b5/core/authority/tests/test_protected_commit.py) and [external-effect tests](https://github.com/ryansctt1994-sudo/Weaver--Cathedral-/blob/c78b90b098085b97baeecdb2cf5058b67d5836b5/core/authority/tests/test_external_effects.py) were inspected in the earlier sweep. This is OMNIS-native adaptation, not original-suite reproduction. Reopened target specification PE-2, PE-6, PE-7, PE-8, PE-9 and PE-10.
Exact original protected_effect_model.py blob 65d627be55381710974e9edd5f06b9f81e6b53b5 and strict_json.py blob 2b1e9421fb224a0fbc2d2eee8445089f95161a87 verified locally with git hash-object. Local acceptance file written before implementation/execution, SHA256 91695b5511420ad039519f554d4173affbf051cac835d567913d346c56d48a0f. First publication in this commit; no independent pre-execution timestamp.

## CX-CONV-005-RETRY (PE-F source correspondence)
Baseline returns ALREADY_COMMITTED on a separately signed grant with the same grant ID but a different proposal digest, and on a signed inconsistent owner field. Direct follow-up observed both returning ALREADY_COMMITTED with local, authority and target state unchanged. This is receipt-binding failure, not a demonstrated duplicate effect or signature forgery. Two conformance tests failed against original model.
Narrow fix: factor existing digest/field checks into _check_binding; invoke on the authenticated retry path after stored proposal/grant identity conflict check, and on the existing fresh-commit path. Preserve genuine retry after expiry and original operation_conflict precedence. Corrected model blob a4cfa3fd70ca990dae837c5fe779e45cde839e05. Test blob 98cedbfa45841d3aa27fdbc13bb37dc53450a099. No change to freshness, dispatch, reconciliation, serialization or authority policy.

## Open counterexamples, reproduced and pinned, NOT passed conformance
- PE-F3: pending outbox with two target effects yields Observer DIVERGED but reconcile RECONCILED and marks dispatched.
- PE-F2: restore an owner checkpoint with one pending op and a later missing-but-observed burn; reconcile dispatches the pending op before reporting DIVERGED for the later burn. Local target effect occurred despite divergent report.
- CX-CONV-005-OBS-BIND: target record with correct operation ID but different grant and amount is reported CONFIRMED; audit returns no unrecorded/unobserved/duplicated IDs. Observer/audit check operation identity/count, not full effect semantics.
These three tests are in ProtectedEffectKnownGapTests; passing pins observed defects. Reconciliation corrections and stronger observer contracts require a separate batch. HMAC cannot establish NC-4; caller time, authority concurrency/custody, C13 and other limitations remain open. Simulated crash exceptions are not process-death tests.

## Local results
CPython 3.13.5, 10-second timeout per execution, standard library.
- Baseline: 11 methods, 9 pass (including 3 gap characterizations), 2 fail, exit 1, 0.143 s.
- Corrected: normal 11/11 (0.161 s), optimized 11/11 (0.132 s), zero errors/failures/skips, exit 0. 8 conformance methods and 3 known-gap methods. Both targeted identity censuses PASS.
- Combined all five convergence batches: normal 55/55 (0.176 s), optimized 55/55 (0.235 s), exit 0, zero errors/failures/skips; both identity censuses PASS.
- Mutant omit retry binding call (remove "                    self._check_binding(proposal, digest, grant)" on retry path only): 2 assertion failures, exit 1, 0.164 s.
- Mutant unconditional redispatch (replace "self._dispatch(operation_id, apply=operation_id not in seen)" with "self._dispatch(operation_id, apply=True)"): 2 assertion failures, exit 1, 0.129 s, including the lost-ack conformance test. No errors. Both targeted mutants killed. Cumulative batches 002–005: 14/14 selected mutants; not whole-program mutation coverage.

SHA256 of retained local logs:
- baseline.log 91979bdf5aebeb1e5d37fc82f2a21513b52e5da4bb4f015742c0bcd72eaab3f3
- normal.log ce9128145c67103d7b47ee55e47500eaa4ab0b944576d5f2ea0b2e27f04e4d54
- optimized.log ebf09ab373403dd8219b7bdc5db694c50aec10a9571b6e47a56ccaac52d16387
- combined/normal.log 0e3ffcc1040e3ebe14caf0925fcd7c34ca912ddc519771903b91a0f0f6e34cd7
- combined/optimized.log c4b0385861b9ae3c35a6ff725b4d0ba22bb6ab539b9caa98e1fbce6932013080
- mutants/omit_retry_binding/run.log 51e18958dee75ab005c7af83bf2cd8a2c2b532817dcdef4fc93dd5d10307e059
- mutants/redispatch_seen/run.log 9a2662327222249dfc3021d3b8587171bec973329092f92732c7fe6a2be4f5b4

## Qualification boundary
Full prospective suite 491 methods (436 original reference-host population plus 55 convergence methods); NOT executed together. Original 27-method protected-effect suite not re-executed in this batch. Remote CI trigger blocker remains unchanged. Raw logs in separate evidence archive. No merge, no status promotion. Next: fail-closed reconciliation plan, duplicate detection and full semantic observation before any dispatch, subject to explicit design constraints and preservation of these counterexamples.
