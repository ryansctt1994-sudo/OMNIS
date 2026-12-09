# WEAVER Oracle 003: containment measurement integrity (Mandate TASK 003)

Built on the integration candidate (`ccr-77f80940-w53vza`), so it contains Oracle 001 and 002. No change to the enforcement path: the scope properties, the gate, limits, deadlines and preflight are unchanged. No host configuration change. No privileged execution.

## 1. Oracle 002 verification: TESTED

Oracle 002 had never been run by CI on its own PR (#13). It was run for the first time on the integrated head, PR #14 at `c97fc3c`. The reference host passed 272/272 with 0 skipped, and namespace 14/14, aggregate 34/34 and combined 1/1. The default runner passed aggregate 34/34. Details are in INTEGRATED_QUALIFICATION_REPORT.md §4.

## 2. SENTINEL (#10) default-runner failure: attributed TESTED, root cause INCONCLUSIVE

- **Observed.** In job 147837038237, at commit `ff0914b`, the over-limit memory test passed during `unittest discover` and then failed about 70 s later, when `isolation_status.py` ran it again in the same job, with `deadline_exceeded` instead of `finished`. The test on that base, from before Oracle 001, treated any deadline as FAIL.
- **Not reproduced since.** In the four further over-limit runs on PR #14, the reporter always finished and `oom_kill` was always 4.
- **Mechanism, stated as a hypothesis (MODELED, not shown).** Four children of 48 MiB fill a 64 MiB no-swap scope. Before OOM-killing, the kernel reclaims file-backed pages in the scope, including the interpreter text of the worker and its children. Those pages are refaulted at once, which can stall every process in the scope, the reporter included, for longer than the 20 s operation deadline. The severalfold variation in `memory.events.max` (183–340) and in `oom` (7–15) between runs that end in the same four kills fits variable reclaim work, but does not show it.
- **What would test it.** The reclaim and pressure counters are now recorded (§3). A stalled run with large `memory.pressure.full_total_usec` and file refault deltas would support the hypothesis. A stalled run without them would refute it.

## 3. Changes in this increment

| Mandate item | Change | Label |
|---|---|---|
| Bind measurements to the exact scope | `read_usage` records `scope.inode`, the inode of the cgroup directory. `assess` returns INCONCLUSIVE unless the baseline and final samples carry the same integer identity. A scope recreated at the same path gets a new inode; a portable test checks this. Each track must have exactly one `contained` and one `outcome` event, so duplicates or omissions are INCONCLUSIVE. | TESTED portable; scope run pending CI |
| Independent positive instrumentation control | New worker `memory_hog`: one child asks for twice the limit, and the worker reports how it ended. `control_observed` requires both channels: the cgroup counters (all event deltas > 0 within one bound scope) **and** the worker's report of exit −9 (SIGKILL). If the control is not observed, the run's evidence is invalid: INCONCLUSIVE, which outranks even a failed stimulus. The 512 MiB per-process rlimit is above the request, so only the cgroup can stop it. | TESTED portable; scope run pending CI |
| Keep the below-limit negative control | Kept: `aggregate_memory 1 8`, zero events required. Each case now runs in its own fresh scope and host. | TESTED portable; scope run pending CI |
| Reject missing, ambiguous or malformed evidence | Existing rules (missing or invalid counters, non-zero baseline events, counter regression, unconfirmed cleanup, peak above the limit) plus identity binding, the exactly-one-event rule and malformed assessments in `qualify`. Missing counters are omitted, never defaulted (collector test). | TESTED portable |
| Keep FAIL and INCONCLUSIVE distinct | `qualify` returns PASS, FAIL or INCONCLUSIVE. The acceptance test raises `containment_oracle.Inconclusive` for INCONCLUSIVE. `isolation_status.py` uses `AcceptanceResult`, which classifies by **exception type**, not message text (a spoofed message stays a FAIL; tested), and reports an `inconclusive` count and reason for each group. Plain `unittest discover` still counts INCONCLUSIVE as a failure, because `Inconclusive` subclasses `AssertionError`. A suite run therefore never turns an undecided result green. Under `--require`, an INCONCLUSIVE group exits non-zero. | TESTED portable |
| Stall diagnostics | `read_diagnostics`: `memory.stat` (`workingset_refault_file`/`anon`, `pgmajfault`, `pgscan`, `pgsteal`) and the cumulative `memory.pressure` some/full totals. Deltas are reported in each assessment under `diagnostics`, with wall seconds per case. They **never gate**; a test checks this. | TESTED portable; values pending CI |
| Escaped children and incomplete cleanup | See §4. | TESTED (local, non-scope modes) |
| 20-attempt protocol | CONTAINMENT_QUALIFICATION_PROTOCOL_001.md. | PROPOSED; not executed |

## 4. Escaped processes and cleanup

- **Process mode** (no bubblewrap, no scope): a worker descendant that calls `setsid()` leaves the process group and survives the group kill. This is a **documented exposure**, kept as the tripwire test `test_known_exposure_new_session_escapes_group_kill`, which kills the survivor itself. It is not fixed here. Containing it needs bubblewrap (a PID namespace with die-with-parent) or a scope, and both have tests that the escaped descendant is removed (`test_isolation`, `test_descendants_including_setsid_are_removed_with_the_scope`).
- **Local check** (this container, bubblewrap available, no cgroup v2): a full `unittest discover` left **no** surviving synthetic-worker, `bwrap` or `time.sleep` processes. The process table was compared before and after. **Not covered:** scope mode locally, and concurrent or killed-host scenarios.

## 5. Tests

- `test_containment_oracle.py`: 9 tests became 21. New: identity binding (4 cases), diagnostics never gate, `qualify` (6 tests), and the collector against a synthetic cgroup directory (4 tests: parsing, omission, a vanished scope, a recreated scope getting a new identity).
- `test_acceptance_gate.py`: 6 tests became 10. New: the `AcceptanceResult` exception-type classification, with subtests and a spoofed message.
- `test_containment.ScopeTests.test_aggregate_memory_enforced_across_descendants`: rewritten as negative control, then positive control, then stimulus, each in a fresh scope and host, with a `WEAVER_MEMORY_VERDICT` line. **It can't be run in this container** (no cgroup v2); its first execution is CI on PR #14.
- Local, full suite: see the commit message; CI results are recorded in §6.

## 6. CI results

Pending at the time of writing. They will be appended after CI on PR #14.

## 7. Open

1. Root cause of the stall. This needs a stalled run that has the diagnostics (§2).
2. An event-driven workload, replacing the fixed `sleep(1.5)` in `aggregate_memory`. It is proposed but not changed here, so that the existing stimulus stays comparable.
3. A second, independent host, and the protocol's freeze and run (founder).
4. The process-mode `setsid` exposure (§4), which is deliberate and documented. A decision is needed on whether process mode should be refused for untrusted workers.
