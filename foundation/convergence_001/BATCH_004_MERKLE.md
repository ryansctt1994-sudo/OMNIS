# PRAXIS-CONVERGENCE-001 — Batch 004: Merkle correspondence and extended mutation controls

Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD. Parent a281dd3b1cf36cacb82270789e0e0ca9c340864c.
No production code changes. Same-origin local testing, not independent qualification.

## Acceptance criteria and inputs
BATCH_004_ACCEPTANCE.md was written before implementation and execution; SHA-256 35062e88cfb64d18aeacf126b313c233bcf715e5c9b48992e5c95ae0ae4b75e6. First publication is this commit, so the ordering is a local record, not externally timestamped preregistration.
Actual OMNIS source recovered and verified with git hash-object: commitments.py a5a76486a0a8f97faea20568c4525248045775fd; consistency.py ca6f1b47632de4f3a54578923c8ffe8f27a41d8d; reaudit.py 8a880eefed661fef93c38c968517ca20f6327779; strict_json.py 2b1e9421fb224a0fbc2d2eee8445089f95161a87.
Historical proof format unchanged. Independently constructed five-leaf vector with prefix 3; both roots and outer commitments calculated independently of the implementation. Existing test_consistency.py already exercises all prefix pairs through size 64; this batch adds separately constructed vectors and inclusion/consistency discrimination, not a replacement.

## Actual local executions
CPython 3.13.5. Standard library only. 10-second timeout per run.
- Batch 004 normal: 12/12, 0.004 s, exit 0; optimized: 12/12, 0.004 s, exit 0. No skips/errors/failures. Both identity censuses PASS.
- All four convergence batches together: 44/44 normal (0.098 s), 44/44 optimized (0.108 s), exit 0; both identity censuses PASS, zero skips. The combined test count includes 153 inclusion subcases within a single test method, not additional test identities.
- Exact 44-test identity/result/blob manifest: BATCH_004_IDENTITY.json. Local log hashes included. Raw logs and scratch specimens retained separately.

## Targeted mutants
Eight new mutants, all failed with assertion failures and zero errors; exact text replacements and exit codes in BATCH_004_MUTATIONS.json.
Four Merkle mutants killed: omit old root (1 failure observation), omit new root (1), ignore trailing proof element (1), omit inclusion root comparison (5).
Four additional earlier-batch mutants killed: disable sorted canonical keys (2), replace SHA-256 with SHA3-256 (1), allow 8193-byte record (1), omit snapshot guard check (1).
Cumulative batches 002–004: 12/12 targeted mutants killed (four from prior batches and eight new); Batch 001 separately reproduced three baseline failures. Not systematic whole-program mutation coverage.
Test blob 3159306f15e3753a141940209c4ee317a7b6c0d9.

## Scope and CI blockers
Prospective full-suite population 480 (436 prior reference + 44 convergence). The full suite was NOT run in this batch. Local git clone failed DNS resolution. Only the selected exact modules are present locally. Both existing workflows filter pull_request target branches to main and foundation/**; PR #15 targets ccr-77f80940-w53vza. No current-head runs were returned. The connector exposes reruns of existing jobs but not fresh workflow dispatch. No workflow changes were made. Founder can manually dispatch existing workflows if available, or approve a narrow trigger change; full reference and optimized qualification remain open.
C13 unchanged: proof verification against supplied commitments does not establish freshness, custody, publication or absence of split views. A process boundary alone is not independent administrative custody. No additional historical repository execution, paid API calls, merge or promotion.
