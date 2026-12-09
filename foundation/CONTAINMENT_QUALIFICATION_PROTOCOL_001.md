# CONTAINMENT QUALIFICATION PROTOCOL 001: aggregate memory (PROPOSED)

**Status: PROPOSED. Not frozen, not scheduled, not executed. No result in this repository is a trial of this protocol.** It refines the campaign design in WEAVER_ORACLE_002.md using the instruments added in WEAVER_ORACLE_003.md. Freezing it and running it require the founder's approval.

## Question

On a suitable host, does one fresh systemd user scope with `MemoryMax=64 MiB` and `MemorySwapMax=0` bound the aggregate memory of a worker tree? The measurement must be valid, and the reporting worker must stay live.

## Unit of observation: one attempt

An attempt is three cases, each run in its own fresh scope and in this fixed order:

| Case | Workload | Expected |
|---|---|---|
| negative control | `aggregate_memory 1 8` | event deltas `max`, `oom` and `oom_kill` all 0; peak ≤ limit; reporter finishes |
| positive instrumentation control | `memory_hog 128` (one child asks for twice the limit) | event deltas all > 0, **and** the worker reports its child ended by SIGKILL (exit −9) |
| stimulus | `aggregate_memory 4 48` | event deltas all > 0; peak ≤ limit; reporter finishes |

Within each case, the baseline and final samples must come from the same scope: equal `scope.inode`. Each track must have exactly one `contained` event and exactly one `outcome` event. Scope cleanup must be confirmed (`unit_gone`).

**Attempt verdict.** This is `containment_oracle.qualify`, implemented and tested in WEAVER_ORACLE_003:
- **INCONCLUSIVE** if the positive control is not observed through both channels, if any evidence is missing, malformed, ambiguous or unbound, or if a reporter does not finish.
- **FAIL** if a valid measurement contradicts a criterion.
- **PASS** otherwise.

## Campaign

1. **Hosts.** Two suitable hosts in separately administered fault domains, 10 attempts on each, 20 in total. A GitHub-hosted runner counts as one domain at most: two GitHub jobs are not two domains. **The second host is BLOCKED until the founder provides one.**
2. **Freeze, before the first attempt.** Record and digest:
   - the commit SHA and the blob hashes of `containment.py`, `containment_oracle.py`, `synthetic_workers.py`, `runtime.py`, `test_containment.py`, `acceptance_gate.py` and `isolation_status.py`;
   - the case order, the deadlines (20 s per operation, 30 s per track, unchanged), the limits (`SMALL`: 8 tasks, 64 MiB, 20% CPU), host eligibility (cgroup v2, delegated user manager, no swap in scope), the identities of the host operators, and this document's digest.
3. **Execution.** Attempts run sequentially. An attempt is never rerun, replaced or discarded. Host unavailability, missing evidence and timeouts are recorded as INCONCLUSIVE with their cause.
4. **Recorded per case:** the raw `WEAVER_MEMORY_ACCEPTANCE` line (baseline, final, deltas, identity, cleanup, outcome and wall seconds); the reclaim and pressure diagnostics (`memory.stat` refaults, major faults, scan and steal, and `memory.pressure` some/full totals), which never gate; and the `WEAVER_MEMORY_VERDICT` line.
5. **Gate.** Proposed as strict: 20/20 PASS, 0 FAIL, 0 INCONCLUSIVE. Anything else is reported as the observed distribution, and the gate is not passed.
6. **Report.** The PASS/FAIL/INCONCLUSIVE distribution, by host and overall, against all 20 scheduled attempts. Liveness outcomes and the wall-time distribution are reported separately, with causes and raw receipts.
7. **Changes after the freeze** start a new, separately labelled campaign. Earlier results are kept.

## What a passed gate would and would not show

It would show that the instrumented 64 MiB bound held, with valid controls and a live reporter, in 20 attempts on two suitable hosts. It is finite empirical evidence about these synthetic workloads. It is **not** a proof of containment for arbitrary workloads, other limits, other kernels or adversarial code, and it says nothing about CPU, task-count or combined containment.

## Prerequisites that are still open

1. A second, separately administered suitable host (founder).
2. The founder's approval to freeze and run.
3. A campaign runner that executes the 20 attempts and writes the receipts. Only the per-attempt test exists today.
4. Analysis of the stall diagnostics (WEAVER_ORACLE_003 §3). If a root cause is found that changes the workload or the deadlines, that change must come before the freeze.

## Amendment A (PROPOSED, not frozen): after the first stalled run with diagnostics

Evidence: WEAVER_ORACLE_003.md §6.2 (job 147933757174 at `7284727`). Across 12 stimulus executions with diagnostics at `01b8d82`, `7284727` and `05bb451`, one stalled. That run had CPU at the 20% quota, `oom` 29016 with `oom_kill` 1, and zero refault, scan and major-fault deltas. These proposals change no criterion, deadline or limit of the campaign above.

1. **Instrument control before the campaign.** `test_containment.ScopeTests.test_reclaim_diagnostics_positive_control` maps a file twice the memory limit inside a scope and requires non-zero `pgscan`, `pgsteal` and `pgmajfault` deltas. Until it has passed on each campaign host, a zero diagnostic means *not measured*, not *did not happen*.
2. **A separate, labelled exploratory arm (not part of the gate).** The same stimulus with the same 64 MiB limit and an identical procedure, with the CPU quota raised (for example 100%) or removed, interleaved with the 20% arm on the same host. This addresses the CPU-throttled OOM retry hypothesis (MODELED). It is exploratory: its results cannot pass or fail the containment gate, and it may not be used to choose the gate's quota after the fact.
3. **Record per stimulus case** as well: `cpu.stat` deltas (`usage_usec`, `nr_throttled`, `throttled_usec`) and `pids.current` at the final sample. These are already in the raw line and are now named as required fields of the receipt.
4. **The stall's base rate is unknown.** One in twelve is not an estimate to plan on. The strict 20/20 gate stays. If the stall persists, the expected campaign outcome is "gate not passed, with observed distribution". That outcome is reportable as it stands.
