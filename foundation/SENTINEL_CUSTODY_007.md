# TASK 007: SENTINEL evidence custody

Mandate 001, P1. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Branch `ccr-77f80940-w53vza`, PR #14 (draft, DO NOT MERGE). SENTINEL entered the candidate from PR #10; its original branch is untouched.

**Questions:**
1. What does `sentinel.review()` actually establish about the evidence it classifies?
2. Can fabricated evidence pass it?
3. How strong are its tests?
4. Separately, what custody does OMNIS's own retained test evidence have?

**Constraints observed:**
- Synthetic data only; no scanning, no targets.
- `sentinel.py` is unchanged; only tests and tooling were added.

## 1. Method

| Check | Tool | Evidence |
|---|---|---|
| Test strength | `integration_001/task007_mutations.py`: 19 hand-written mutants, each removing or weakening one check in `sentinel.py` | `evidence/task007-mutations-before-custody-tests.txt`, `evidence/task007-mutations.txt` |
| Robustness | `integration_001/task007_fuzz.py`: 20,000 structural mutations of the conforming fixture, seed 7007. Each mutation is a deletion, duplication, retype or key rename, sometimes followed by rehashing as a consistent forger would. | `evidence/task007-fuzz.json` |
| Custody limits | `test_sentinel_custody.py` `CustodyLimitTests`: pinned demonstrations | suite |
| OMNIS evidence custody | `integration_001/evidence_manifest.py`, `TEST_EVIDENCE_MANIFEST.json` | `evidence/task007-refetch-2026-12-09.txt` |

## 2. Test strength (TESTED)

**Before this task:** `test_sentinel.py` killed **12 of 19** mutants.

Five survivors were real test gaps:
- **Evidence count:** a packet with fewer than three entries.
- **Entry shape:** an entry with an extra or missing field.
- **Observation shape:** for example `"verified": true` inside an observation.
- **Observation role binding:** a trial observation relabelled as the baseline.
- **Repeated role:** a repeated role whose observation was rewritten to agree.

The other two survivors only *looked* equivalent:
- **Size bound:** the existing oversized-input test was already refused by parsing. A well-formed record over 8 KiB was never tried.
- **Repeated artifact ID:** a second check also refuses it while the artifact is present. When the artifact is absent, the mutant answers `incomplete` instead of `rejected_record`.

**After:** `test_sentinel_custody.py` `GapTests` adds 7 tests, and **19 of 19** mutants are killed.

**Defence in depth (INSPECTED, MODELED).**
- Three mutants (evidence count, entry shape, repeated role) make `review()` **raise `KeyError`** instead of returning a label. Its `except` clause catches `ValueError`, `TypeError` and `RecursionError` only.
- In the unmutated code, earlier checks make every `KeyError` path unreachable. The fuzz run raised nothing in 20,000 cases.
- The no-raise property therefore rests on those checks staying intact. Recorded as S-F2 (PROPOSED: also catch `KeyError` and `IndexError`, or fail closed on any exception). It is not changed here: SENTINEL is PR #10's unit of review.

## 3. Robustness (TESTED, finite corpus)

**Seed 7007, 20,000 cases.** No exception escaped, and every result was one of the seven labels:

| Label | Count |
|---|---|
| `rejected_record` | 17,679 |
| `candidate_conforms` | 1,587 |
| `rejected_scope` | 706 |
| `incomplete` | 14 |
| `inconclusive_repeat` | 11 |
| `inconclusive_baseline` | 3 |

**About the 1,587 `candidate_conforms` cases:**
- 1,525 were unchanged inputs: the mutation recursed into a scalar, which is a no-op.
- All **62** whose input did change differ only in a **rehashed `run_id`**. That is the self-asserted run-identity limitation pinned in §4.

**Limits of this result:** these inputs only, with no coverage guidance and no proof.

## 4. What `review()` cannot establish (TESTED as pinned limitations)

Each is a passing test in `CustodyLimitTests`. Its passing means the limitation is still present. `SENTINEL_001.md` §3 already states the first five in prose; they are now executable.

| Limit | Demonstration |
|---|---|
| **Fabrication** | A packet and artifacts invented outright, with nothing observed, classify `candidate_conforms`. The result is a bare string carrying no signer, time or custody. |
| **Selective reporting** | A contradicting run held by the host but not referenced changes nothing. |
| **Replay** | The same submission classifies again indefinitely: no clock, nonce or consumption record. |
| **Run independence** | A trial and a repeat that differ only in a self-asserted `run_id` count as two runs. |
| **Unbound digests** | `environment_sha256` and `protocol_sha256` are accepted as any 64 hex characters; nothing checks what they describe. |
| **S-F1, non-discriminating control (new finding)** | `Scope` accepts `baseline_expected == trial_expected`. An instrument stuck on one value (all `denied`) then `candidate_conforms`: the baseline cannot show the instrument was able to observe a difference. This is the same failure Oracle 003's positive control guards against for memory diagnostics. |

**S-F1 is not fixed here.** Refusing equal expectations, or labelling such a result separately, changes PR #10's review contract. It is a decision for the reviewer or Ryan (B20).

**Consequence (MODELED).**
- SENTINEL's classification is exactly as trustworthy as whoever assembled its inputs.
- Custody has to come from outside `review()`:
  - host-retained originals;
  - an independent producer of the repeat run;
  - an authenticated observation record (B5);
  - an independently controlled store of what was submitted and when (B6).
- None of these exists. **No SENTINEL result in this repository is evidence of a security property.**

## 5. Custody of OMNIS's own test evidence (TESTED)

The mandate's evidence in `integration_001/evidence/` comes in two kinds:
- CI job logs, which I fetched;
- local outputs: mutation, fuzz, audit and conformance results.

`TEST_EVIDENCE_MANIFEST.json` records the SHA-256 and size of all 33 files. For each one it gives either its second source or the script that reproduces it.

**Checked 2026-12-09T01:10Z:**
- `verify`: every listed file matches and none is unlisted.
- `refetch`: each CI log is compared with the copy GitHub serves for that job ID now.
  - **20 of 20 full logs are byte-identical.**
  - The SENTINEL red-job excerpt (`ci-job-147837038237`) is not a byte-for-byte copy. Of its 44 lines, 41 occur verbatim in GitHub's log. Three carry a `grep -n` line-number prefix, and each matches GitHub's line at that number exactly. It is a faithful, annotated excerpt, now checked line by line (`EXCERPT_CONTAINED`).

**What this does and does not establish:**
- **Manifest:** it sits in the same repository and has the same author as the files, so it detects accidental change only. Anyone who can edit both can rewrite both.
- **Refetch:** this gives the CI logs a second, separately administered source, GitHub. That holds only while GitHub retains the logs, and it trusts GitHub.
  - The workflows upload evidence artifacts with 90-day retention; how long GitHub keeps job logs was not checked.
  - CI evidence artifacts themselves are not downloadable from this session (B17).
- **Local outputs** have no second source. Re-running their scripts is how they are checked. The mutation campaigns for Tasks 004, 006 and 010 were re-run that way in TASK 010, with byte-identical output.
- **Self-authored evidence.** The agent that did the work also selected, fetched and committed the evidence. Independent custody, meaning someone other than the author retaining originals, does not exist (B6).

## 6. Counterexamples, findings and blockers

- **CX-SENTINEL-FABRICATION** (TESTED, pinned; OPEN): invented evidence classifies `candidate_conforms`.
- **CX-SENTINEL-CONTROL (S-F1)** (TESTED, pinned; OPEN, B20): a non-discriminating control is accepted.
- **S-F2** (MODELED, PROPOSED): no-raise depends on earlier checks; three mutants raise `KeyError`.
- **B20** (new, decision for reviewer or Ryan): whether SENTINEL's `Scope` should refuse `baseline_expected == trial_expected`, or label such results separately. This changes PR #10's contract.
- Existing blockers that apply: B5 (authenticated observations), B6 (independent custody store) and B15 (SENTINEL's own red job, root cause INCONCLUSIVE).
