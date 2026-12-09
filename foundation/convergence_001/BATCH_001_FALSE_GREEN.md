# PRAXIS-CONVERGENCE-001 — Batch 001: false-green summary controls

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Scoped research candidate.
Parent: 653742247d1df0f2df88a8c6a09a7305eb92f981. Original PR #14 remains untouched.

## Source correspondence

Weaver OS at f9b4a81c5b60ffbf8bd2a8732c5086c84872117f:
[tests/test_p0_010_false_green_gate.py](https://github.com/ryansctt1994-sudo/Weaver_Os/blob/f9b4a81c5b60ffbf8bd2a8732c5086c84872117f/tests/test_p0_010_false_green_gate.py).
Source was inspected in the previous sweep; its aggregate verifier rejects false-green and malformed outcomes. The eight new unittest methods are OMNIS-native adaptations, not a reproduction of the Weaver OS suite. No sibling code was executed or dependencies installed.

Property CONV-001: a nominally successful result cannot conceal an explicitly reported failure or error. The census parses synthetic verbose unittest logs. This is not log authentication or a claim about arbitrary forged logs.

## Counterexample CX-CONV-001

The baseline suite_census.py parsed failures/errors but did not include them among counts that cause a FAIL verdict when the summary status was OK. A log with two matching test identities and OK (failures=1), OK (errors=1), or OK (skipped=1, failures=1) was accepted. The last case uses a permitted isolation skip. All three regressions failed against the baseline: expected FAIL, observed PASS.

Correction: add failures and errors to the existing non-pass count loop. No new API, skip policy, containment limit or qualification rule. Honest passing and permitted-skip positive controls remain green. Existing false-green protection remains distinct from provenance of the log.

## Local reproduction

CPython 3.13.5, dependency-free temporary directory, exact baseline Git blob confirmed with git hash-object before execution. Commands run from that directory containing only suite_census.py and test_convergence_001.py:

    python -m unittest discover -s . -p test_convergence_001.py -v
    python -O -m unittest discover -s . -p test_convergence_001.py -v
    python suite_census.py ../normal.log --no-skips
    python suite_census.py ../optimized.log --no-skips

| Trial | Discovered | Passed | Failed | Errors | Skipped | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original baseline | 8 | 5 | 3 | 0 | 0 | 1 |
| Corrected normal | 8 | 8 | 0 | 0 | 0 | 0 |
| Corrected optimized | 8 | 8 | 0 | 0 | 0 | 0 |

Observed times 0.008 s baseline, 0.006 s normal, 0.004 s optimized. Both corrected logs passed the identity census with no skips. Reverting the change is the discriminating baseline control; not a broader mutation campaign. Full OMNIS suite and historical Weaver OS suite not run locally.

Locally validated Git blobs:
- baseline suite_census.py: 26dbfd03882b32442672cfd08ee7dde6787e9c61
- corrected suite_census.py: cb011583c45aecc49936f19bfc99eb3ec1908c3e
- test_convergence_001.py: 2129ef96b2bfea3823932fdc399fbf14e807d12d

Local log SHA-256:
- baseline.log: fdbda2959f165f1b4536f24cf416fb71538f3d57503a6d32a975b0a99f277940
- normal.log: 8d537698a29e074bfd073b144a37bcab6f9350711482c23c8f18d56fd4e704f4
- optimized.log: e818a5a13f59f1dd3f3b6fe973aa86fc70aadf21a9d32e2da827654e306d8c33

This report records local execution; raw logs are not included in this commit. The integration_001 evidence manifest is unchanged. Exact-head remote CI is a separate qualification step. No merge or operational promotion.

Next batches: canonical byte binding; checkpoint continuity; receipt replay; synthetic protected-effect state transitions; separately authorized historical SCUEL/Delta717 reproduction. Keep batches small and preserve counterexamples.
