# WEAVER Oracle 002 — availability reporting and prospective reliability protocol

Draft engineering increment stacked on PR #12 at f3e5375a32ea4c3741b0405923c0df11a617ea26. No changes to the containment enforcement path, host configuration, worker timeouts or existing stimulus. No automatic merge.

## Observed evidence (Oracle 001, not Oracle 002)

Verified GitHub job logs:
- Default: https://github.com/ryansctt1994-sudo/OMNIS/actions/runs/48174815065 (job 147861909523): 203/213 passed, 10 skipped (bubblewrap and combined containment); aggregate acceptance 28/28.
- Reference: https://github.com/ryansctt1994-sudo/OMNIS/actions/runs/48174815143 (job 147861909602): 213/213 passed, zero skipped; namespace 14/14, aggregate 28/28, combined 1/1.

Four paired control/stimulus observations; all controls had zero memory limit/OOM/kill event deltas, all stimuli reached a reported peak of 67108864 bytes, all reporters finished and scope cleanup was confirmed. Stimulus deltas (max, oom, oom_kill) in order: default regression (339,17,3), default acceptance (372,17,4), reference regression (34007,1995,4), reference acceptance (739,39,3). All four pairs passed. These are exploratory observations on two GitHub workflow jobs, not independent administrative fault domains or preregistered reliability trials. No causal explanation for the variation in event counts is established.

## Implemented reporting changes

A bounded read-only systemctl --user show-environment diagnostic records present (reachable manager only), absent (missing platform/tools/v2 prerequisite), bus_unreachable (nonzero manager query; may include permissions or other causes), or unknown (query error/timeout). Output and environment contents are discarded. It neither grants authority nor certifies delegated controller functionality. Availability diagnostic is separate from actual acceptance measurements. The property report emits PASS / FAIL / INCONCLUSIVE, including when skips or expected failures prevent a conclusive result. A strict --require gate returns nonzero for any unresolved or failed group. Optional regression reporting retains nonzero for failures while permitting an explicitly inconclusive group. Unittest skip counts remain visible. The two gate/helper files have matching Git blob hashes to local files. Six portable tests executed on Python 3.13.5, six passed. Local diagnostic returned bus_unreachable. Integrated report and real scopes await CI; no full suite executed locally.

## Prospective campaign design (PROPOSED; no campaign scheduled or executed)

Before starting: freeze the exact commit, workload/control code, collector, oracle, test order, deadline policy, host eligibility and independent host identities. Do not count Oracle 001 observations as campaign trials. Require a second suitable, separately administered host, not simply another GitHub job. Resolve the outstanding event-driven workload, positive instrumentation control, scope identity/counter pairing, independent liveness measurement and preflight validity review before freezing.

Plan 20 attempted paired trials: 10 on each of two hosts, using fixed 64 MiB aggregate limit, unchanged 20 s operation/30 s track deadlines unless prospectively revised and frozen, unique fresh scopes and predetermined case order. Each attempted trial includes below-limit negative control, independent known-positive instrumentation control exercising the same counter collector, and over-limit stimulus. Before/after samples must bind the same verified scope and track, with explicit capture order, raw values, and cleanup. No nearest-ancestor substitution for a per-scope assertion. Positive control failure invalidates evidence; missing evidence or deadline is INCONCLUSIVE; confirmed contradicted acceptance criterion is FAIL. A complete pair with valid controls, evidence and liveness is PASS. Keep all attempts, including host unavailability, missing evidence and timeouts; do not selectively replace or rerun failures.

Report the full PASS/FAIL/INCONCLUSIVE distribution by host and overall against all 20 scheduled attempts, with causes and raw receipts, liveness outcomes and duration distributions separately. For this proposed strict gate require 20/20 PASS, zero FAIL and zero INCONCLUSIVE; otherwise report the observed distribution and gate not passed. Even 20/20 is finite empirical evidence, not proof of containment under arbitrary workloads. Any post-freeze change starts a separately labeled campaign; preserve earlier results. The plan is not a ratified preregistration or release authorization.

## Open gates

Positive instrumentation control in same invocation, bound counter pair identity, event-driven sampling, liveness distribution, preflight audit, second suitable independent host, campaign freeze and run, branch integration. External literature summarized by the founder's review is not independently verified in this increment; no new literature claims are asserted.
