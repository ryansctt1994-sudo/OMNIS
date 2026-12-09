# APO-F01 · APO-F04 · APO-F08 — standalone research package

**Standing: CANDIDATE_UNRATIFIED · METAPHYSICALLY OPEN · for human review.**
This package is separate from the LUX ORDO application and from the sacred corpus. It modifies nothing there, imports
nothing into it, and promotes no theological conclusion. Its results are formal: they say what follows from stated
assumptions in stated models. Which model (if any) describes reality is a metaphysical premise these checks cannot supply.

## Questions

| ID | Question |
| --- | --- |
| APO-F01 | Does universal opportunity entail universal acceptance? |
| APO-F04 | Can an infinite sequence of refusals remain admissible? |
| APO-F08 | Which conclusions change when the underlying logical semantics change? |

Not attempted: **APO-F03** (to be undertaken only with the complete published Sijuwade article in hand). Not used or
examined: LogiKEy, DeityDB, Eriugena, Sijuwade/Kane, Moltmann/Castelo. Nothing here represents those sources.

## Run

```
python3 -I selftest.py     # cross-checks the exact temporal evaluator against a naive one (76,440 evaluations)
python3 -I run_all.py      # every check; each reported result is asserted; writes RESULTS.json
```

Python 3 standard library only; no network; deterministic (two runs give byte-identical RESULTS.json). Under a second
on this machine. Verified with Python 3.13.18. `run.log` is the recorded output.

## Files

```
apo/core.py      kernel: exact evaluation of temporal formulas on ultimately periodic histories; finite transition systems
                 with an optional Büchi (fairness) constraint; exhaustive families of small structures; exact probability
run_all.py       the F01, F04 and F08 checks, with an assertion for every reported result
selftest.py      independent check of the evaluator
RESULTS.json     machine-readable results (claims, semantics table, every result with its kind and scope)
run.log          recorded output of run_all.py
FINDINGS.md      the findings, assumptions, proofs of the general results, counterexamples, limitations
RECONCILIATION.md  the artifact-reconciliation report (the three uploaded archives)
SHA256SUMS       checksums of every file above
```

## Claim kinds

Every result is tagged with what kind of evidence supports it. A bounded check is never presented as a general result.

| Kind | Meaning |
| --- | --- |
| EXACT-MODEL | An exact infinite model or countermodel (an ultimately periodic history u·v^ω, or a finite structure), evaluated exactly. One countermodel refutes an entailment outright. |
| PROOF | A general result. The proof is written in FINDINGS.md; the code checks instances, listed under *scope*. |
| BOUNDED | Exhaustive verification over a stated finite family only. Evidence for, not proof of, the general claim. |
| EXACT-ARITH | Exact rational arithmetic, together with a closed form proved in FINDINGS.md. |
| DEFINITIONAL | True by the definitions adopted; reported so the assumption doing the work is visible. |
