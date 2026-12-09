# WEAVER Oracle 003: containment measurement integrity (Mandate TASK 003)

Built on the integration candidate (`ccr-77f80940-w53vza`), so it contains Oracle 001 and 002. No change to the enforcement path: the scope properties, the gate, limits, deadlines and preflight are unchanged. No host configuration change. No privileged execution.

## 1. Oracle 002 verification: TESTED

Oracle 002 had never been run by CI on its own PR (#13). It was run for the first time on the integrated head, PR #14 at `c97fc3c`. The reference host ran 272 discovered, 272 passed, 0 skipped, and namespace 14/14, aggregate 34/34 and combined 1/1. The default runner passed aggregate 34/34. Details are in INTEGRATED_QUALIFICATION_REPORT.md §4.

## 2. SENTINEL (#10) default-runner failure: root cause INCONCLUSIVE, independence not proven

- **Observed.** In job 147837038237, at commit `ff0914b`, the over-limit memory test passed during `unittest discover` and then failed about 70 s later, when `isolation_status.py` ran it again in the same job, with `deadline_exceeded` instead of `finished`. The test on that base, from before Oracle 001, treated any deadline as FAIL.
- **Attribution.** The failing test is containment code, SENTINEL touches none, and the same test passed earlier in the same job. This makes a SENTINEL defect unlikely. It does not prove complete causal independence from SENTINEL's other changes (for example through load or timing in the same job), so that question stays INCONCLUSIVE.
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

## 3a. Corrective changes after the review of `dce37ab`

CI failed at `dce37ab` on both workflows with `KeyError: 'request'`. Both logs are kept: `integration_001/evidence/ci-job-147929105976-regression-dce37ab-FAILED.log` and `ci-job-147929105797-reference-host-dce37ab-FAILED.log`. The acceptance test read `entry['request']` from every journal entry, but the journal also holds `close` entries, which have no request (schema: `execution.py`, `{'kind': 'operation', 'track', 'request', 'response', ...}` and `{'kind': 'close', 'track', 'status', ...}`). `01b8d82` filtered on `kind == 'operation'`, and both workflows then passed (§6). The changes below generalise and harden that fix. No acceptance criterion, deadline or limit was changed.

| Review item | Change | Label |
|---|---|---|
| 2–4. Journal schema; extract only request events; reject missing, malformed or duplicate reports | `containment_oracle.worker_reports(journal, track)` reads only `kind == 'operation'` entries for the track. A missing or non-string request, invalid JSON or a duplicate JSON key returns a problem, not a guess. `positive_report` requires **exactly one** report, equal to exactly `{'child_exit': <int or 'timeout'>}`. Anything else (none, two, extra keys, float, bool, list, string) is INCONCLUSIVE. | TESTED portable |
| 5. Portable regression with mixed event types | `JournalTests`: synthetic journals that mix `operation` and `close` entries, every malformed case above, and a real process-mode `Host` journal (kinds `close` and `operation`) run without cgroups. | TESTED portable |
| 6. Race between counters and scope identity | `read_usage` opens the scope directory once (`O_DIRECTORY`) and reads every counter with `dir_fd` from that descriptor. The identity is `fstat` of the same descriptor, so counters and identity come from one inode even if the path is replaced in between. Replacement control: a test swaps the path for a different directory after the open. The values and identity still come from the opened directory. Two mutants (identity by `os.stat(path)`; counters read by path) each fail this test. **Limitation:** `read_effective` (the effective limits) still reads by path. | TESTED portable (mutation-checked) |
| 7. Strict typing of identity and exit fields | `_int` is `type(v) is int`, so `True`, `-9.0` and `'-9'` are rejected. Identity must be a plain int on both samples. `control_observed` requires the report's only key to be `child_exit`, with value exactly the int −9. | TESTED portable (subtests) |
| 8. Separate verdicts | `assess` returns `enforcement`, `liveness` and `cleanup` (`confirmed` / `not_confirmed`) separately, alongside `acceptance`. The acceptance order is unchanged. | TESTED portable |
| 9. Evidence when the suite fails | Both workflows pipe the suite through `tee suite.log` under `set -o pipefail`, so the step still fails with the suite. The acceptance step runs `if: !cancelled()` and writes `acceptance.log`. Both logs (and `capability.json` on the reference host) are uploaded as an artifact even on failure. The job's conclusion is unchanged: a failed suite still fails the job. | TESTED (local pipefail check); CI pending |
| 11. Test accounting | Counts are now given as discovered / passed / skipped / failed / errors (below and §6). | Corrected |
| 12. Process-mode policy | PROCESS_MODE_POLICY_001.md. | PROPOSED |

**Trust domains.** The positive control uses two observation channels: the cgroup counters and the worker's own report. They are not two independent trust domains. The worker runs inside the measured scope and the report passes through the host. The pair guards against instrument mistakes (a wrong scope, an unread counter, a misparsed exit), not against a hostile worker.

**Stall hypothesis.** Still MODELED, not established. The `01b8d82` runs did not stall, so they neither support nor refute it. In those runs, `pgscan`, `pgsteal`, `pgmajfault` and anon refaults were 0, and pressure totals were small (§6).

## 4. Escaped processes and cleanup

- **Process mode** (no bubblewrap, no scope): a worker descendant that calls `setsid()` leaves the process group and survives the group kill. This is a **documented exposure**, kept as the tripwire test `test_known_exposure_new_session_escapes_group_kill`, which kills the survivor itself. It is not fixed here. Containing it needs bubblewrap (a PID namespace with die-with-parent) or a scope, and both have tests that the escaped descendant is removed (`test_isolation`, `test_descendants_including_setsid_are_removed_with_the_scope`).
- **Local check** (this container, bubblewrap available, no cgroup v2): a full `unittest discover` left **no** surviving synthetic-worker, `bwrap` or `time.sleep` processes. The process table was compared before and after. **Not covered:** scope mode locally, and concurrent or killed-host scenarios.

## 5. Tests

- `test_containment_oracle.py`: 9 tests became 21. New: identity binding (4 cases), diagnostics never gate, `qualify` (6 tests), and the collector against a synthetic cgroup directory (4 tests: parsing, omission, a vanished scope, a recreated scope getting a new identity).
- `test_acceptance_gate.py`: 6 tests became 10. New: the `AcceptanceResult` exception-type classification, with subtests and a spoofed message.
- `test_containment.ScopeTests.test_aggregate_memory_enforced_across_descendants`: rewritten as negative control, then positive control, then stimulus, each in a fresh scope and host, with a `WEAVER_MEMORY_VERDICT` line. **It can't be run in this container** (no cgroup v2); its first execution is CI on PR #14.
- `test_containment_oracle.py` after the corrective review: 21 became 28 (JournalTests, strict typing subtests, separate verdicts, the replacement control).
- Local, full suite (this container, no cgroup v2): **295 discovered, 287 passed, 8 skipped, 0 failed, 0 errors**. The 8 skips are the scope tests ("cgroup v2 unified hierarchy not mounted").

## 6. CI results

| Head | Job | Suite | Namespace | Aggregate | Combined | Memory verdict |
|---|---|---|---|---|---|---|
| `dce37ab` | regression 147929105976 | **FAILED**: `KeyError: 'request'` | not reached | not reached | not reached | none |
| `dce37ab` | reference host 147929105797 | **FAILED**: `KeyError: 'request'` | not reached | not reached | not reached | none |
| `01b8d82` | regression 147930073294 | 288 discovered, 278 passed, 10 skipped, 0 failed, 0 errors | 5 of 14 executed: INCONCLUSIVE (bwrap refused, as expected on this runner) | **50/50 PASS** | INCONCLUSIVE (needs bwrap) | **PASS**, twice (suite and status) |
| `01b8d82` | reference host 147930073341 | 288 discovered, 288 passed, 0 skipped | **14/14 PASS** | **50/50 PASS** | **1/1 PASS** | **PASS**, twice |

Logs for `01b8d82`: `integration_001/evidence/ci-job-147930073294-regression-01b8d82.log` and `ci-job-147930073341-reference-host-01b8d82.log`.

The memory evidence at `01b8d82` covers four executions (two per job). In each one, the negative control had zero events, and the positive control had `oom_kill` 1 with `memory.peak` 62136320–62148608 (below the 67108864 limit). The worker reported `child_exit` −9. The stimulus had `oom_kill` 2–3 and `memory.peak` ≤ 62398464, and the reporter finished. In one stimulus run `memory.events.max` was 35378 and the full-pressure total 82859 µs, against 165–242 and ≤ 578 µs in the other three. That variation is recorded, not explained.

### 6.1 `7284727` (corrective commit): reference host PASS, default runner FAILED (INCONCLUSIVE stall)

| Head | Job | Suite | Namespace | Aggregate | Combined | Memory verdict |
|---|---|---|---|---|---|---|
| `7284727` | regression 147933757174 | **FAILED**: 295 discovered, 284 passed, 10 skipped, **1 failed** (`Inconclusive: stimulus: scope cleanup not confirmed`), 0 errors | 5 of 14 executed: INCONCLUSIVE (expected on this runner) | 57/57 PASS (second execution, same job) | INCONCLUSIVE (needs bwrap) | **INCONCLUSIVE** in the suite; PASS in the second execution |
| `7284727` | reference host 147933757340 | 295 discovered, 295 passed, 0 skipped | **14/14 PASS** | **57/57 PASS** | **1/1 PASS** | **PASS**, twice |

Logs: `integration_001/evidence/ci-job-147933757174-regression-7284727-FAILED.log` and `ci-job-147933757340-reference-host-7284727.log`.

**Oracle 003 has therefore not passed both CI gates at `7284727`.** `01b8d82` passed both. No criterion, deadline or limit was changed in response. The job is red because the oracle refused to call a stalled run anything but INCONCLUSIVE, which is the behaviour this increment was built to produce.

**Evidence preservation (item 9) worked on a real failure.** The suite step failed with the suite's exit status. The acceptance step still ran. The `regression-evidence-…` artifact (8918 bytes) was uploaded, and the job concluded `failure`. This session could not download the artifact (its storage host is not on this environment's network allowlist), but the suite's full output is in the job log anyway, through `tee`. The artifact was named after the PR's merge commit (`github.sha`). The workflows now use the PR head SHA.

### 6.2 The stall, observed with diagnostics for the first time

Every stimulus run with diagnostics (four executions at `01b8d82`, four at `7284727`). CPU, throttled time and pressure are deltas over the case. `throttled_usec` is summed across CPUs, so it can exceed wall time.

| Job, execution | Outcome | `oom_kill` | `oom` | `max` | CPU s | throttled s | full pressure s | wall s |
|---|---|---|---|---|---|---|---|---|
| 147930073294 (`01b8d82`), suite / status | finished / finished | 2 / 3 | 2080 / 12 | 35378 / 242 | 0.37 / 0.10 | 4.69 / 1.18 | 0.083 / 0.001 | 1.90 / 1.62 |
| 147930073341 (`01b8d82`), suite / status | finished / finished | 3 / 3 | 8 / 8 | 165 / 211 | 0.14 / 0.14 | 1.56 / 1.47 | 0.000 / 0.001 | 1.66 / 1.67 |
| **147933757174 (`7284727`), suite** | **deadline_exceeded** | **1** | **29016** | **493329** | **5.97** | **19.39** | **1.361** | **29.86** |
| 147933757174 (`7284727`), status | finished | 2 | 1427 | 24280 | 0.39 | 3.10 | 0.081 | 1.96 |
| 147933757340 (`7284727`), suite / status | finished / finished | 3 / 4 | 13 / 22 | 296 / 474 | 0.12 / 0.10 | 1.18 / 1.16 | 0.001 / 0.001 | 1.72 / 1.70 |

In the stalled run the worker made no report (`reported: []`). `pids.current` was still 6 at the final sample. `scope_killed` was true, but `unit_gone` was false, so cleanup was not confirmed.

**What this shows (TESTED, from the counters as read):**
- The stall is a distribution, not a binary. Six of the eight stimulus runs had `oom` 8–22 and CPU ≤ 0.14 s. Two had `oom` 1427–2080 and CPU about 0.4 s, and finished. One had `oom` 29016 with a single kill, and stalled.
- In the stalled run the scope used 5.97 s of CPU in about 30 s of wall time. That is the whole 20% CPU quota (`CPUQuota=20%` from `SMALL`). Many OOM events with almost no kills means the memory controller hit `memory.max` and the OOM path repeatedly without killing a further victim.
- `workingset_refault_file`/`anon`, `pgscan`, `pgsteal` and `pgmajfault` were **0 in every run**, the stalled one included.

**What it does not show:**
- **The file-reclaim/refault hypothesis of §2 is not supported by this run.** If the counters are read correctly, a stall without any refaults, scans or major faults is the outcome §2 said would refute it. The diagnostic counters have no positive control of their own, though: nothing shows the collector would report a non-zero refault. So this is recorded as *not supported*, not as *refuted*.
- **A second hypothesis, MODELED and not established:** an OOM retry loop throttled by the CPU quota. After the first kill, the survivors keep faulting against `memory.max`. While the previous victim is still exiting, the kernel takes the OOM path without choosing a new victim. That retry work, the victim's exit and the reporter all share a 20% quota, so the scope can spend its whole quota without progress. This fits the CPU-at-quota, high-`oom` and low-`oom_kill` pattern. Nothing here shows the mechanism.
- **What would discriminate (PROPOSED, not executed):** the same stimulus under the same memory limit with the CPU quota removed or raised, against the 20% quota, under the frozen protocol. The kernel's OOM-victim state is not observable from these counters.

No limit, deadline or quota is changed here. Changing the quota or the deadline to make the stall go away would be the suppression the review rules out.

### 6.3 `05bb451`: both workflows PASS

| Head | Job | Suite | Namespace | Aggregate | Combined | Memory verdict |
|---|---|---|---|---|---|---|
| `05bb451` | regression 147937420150 | 316 discovered, 306 passed, 10 skipped, 0 failed, 0 errors | 5 of 14 executed: INCONCLUSIVE (expected) | **57/57 PASS** | INCONCLUSIVE (needs bwrap) | **PASS**, twice |
| `05bb451` | reference host 147937418841 | 316 discovered, 316 passed, 0 skipped | **14/14 PASS** | **57/57 PASS** | **1/1 PASS** | **PASS**, twice |

The containment code is identical at `7284727` and `05bb451`. The two heads differ only in documents, CHRONICLE code and the artifact name. The red run at `7284727` and the green runs at `05bb451` are therefore samples of the same intermittent behaviour, not a fix. Stimulus runs at `05bb451`: `oom` 8–10, `oom_kill` 3–4, CPU 0.10–0.15 s, wall 1.67–1.74 s. Tally so far: **1 stall in 12 stimulus executions with diagnostics.** Both gates passing at one head does not establish that the stall is gone.

### 6.4 Positive control for the diagnostics (added after §6.2)

§6.2 noted that the zero refault, scan and major-fault counters had no positive control. `test_reclaim_diagnostics_positive_control` (ScopeTests; CI only) runs the new worker `page_cache_churn`, which writes a file of twice the memory limit into its workdir, then maps it and touches every page twice. File pages are reclaimable, so the kernel must scan, steal and fault them back. `containment_oracle.diagnostic_control` gives:
- PASS only with non-zero `pgscan`, `pgsteal` and `pgmajfault` deltas in one bound scope, no OOM kill, an exact report and confirmed cleanup;
- FAIL if any of the three is zero;
- INCONCLUSIVE for missing, unbound or unfinished evidence.

Refaults are recorded but not required, because whether a refault is counted depends on the kernel's workingset window. Portable tests: `DiagnosticControlTests` (5 tests, with subtests). The proposed protocol amendment is CONTAINMENT_QUALIFICATION_PROTOCOL_001.md, Amendment A.

### 6.5 `6de6aa5`: first runs of the diagnostic control; reference host PASS, default runner FAILED (INCONCLUSIVE control)

| Head | Job | Suite | Aggregate group | Memory verdict | Diagnostic control |
|---|---|---|---|---|---|
| `6de6aa5` | regression 147939477030 | **FAILED**: 322 discovered, 311 passed, 10 skipped, **1 failed** (`Inconclusive`), 0 errors | 63 executed, 62 passed, **1 inconclusive** | **PASS**, twice | **INCONCLUSIVE**, twice: the worker was OOM-killed (`oom_kill` 1, outcome `worker_exited`). `pgscan` 2847104–3172224, `pgsteal` 256–1280, `pgmajfault` 0, refaults 0. |
| `6de6aa5` | reference host 147939477270 | 322 discovered, 322 passed | 63/63 PASS | **PASS**, twice | **PASS**, twice. `pgscan` 1235706–1620096, `pgsteal` 84896, `pgmajfault` 2, `workingset_refault_file` 65536, no OOM kill. |

Logs: `integration_001/evidence/ci-job-147939477030-regression-6de6aa5-FAILED.log`, `ci-job-147939477270-reference-host-6de6aa5.log`. Both jobs ran the same image (`ubuntu-24.04`, version 20261129.29.1) with the same workflow steps up to the suite, so the difference is between the VMs.

**What this establishes (TESTED):**
- **On the reference host, the collector sees reclaim, major faults and file refaults.** Two controlled refault passes over 128 MiB gave exactly 65536 file refaults (2 × 32768 pages). The zero diagnostics in the reference host's stimulus runs are therefore measured zeros there.
- **On the default runner, `pgscan` is shown to read non-zero** (about 3 million). The control did not complete there, so `pgsteal`, `pgmajfault` and the refault counters are **not** validated on that runner.
- **The stall of §6.2 happened on the default runner, with `pgscan` 0.** `pgscan` is now validated on that runner type, so this zero is a measured zero: no reclaim scanning took place in the scope during that stall. That contradicts, for that run, the §2 mechanism of reclaiming and refaulting file pages, which would require scanning. The CPU-throttled OOM retry hypothesis (§6.2) is still MODELED, not established.
- **The default runner could not reclaim the control's file pages:** it scanned about 3 million times and stole at most 1280 pages, then OOM-killed the worker. That fits dirty pages awaiting writeback, which cannot be reclaimed until written. It is a hypothesis, not shown.

**Change in response, to the control's workload only.** The control's precondition is clean, reclaimable file pages. The worker now calls `fsync` after every 4 MiB, so dirty pages stay bounded, and the test records the filesystem type of the work directory (`ext4` in this container). The verdict rules are unchanged: non-zero scan, steal and major faults, no OOM kill, an exact report and confirmed cleanup are still required, and an incomplete control stays INCONCLUSIVE. No memory-acceptance criterion, deadline, limit or quota was changed. If the control still cannot complete on the default runner, that is recorded as an environment property, not engineered away.

## 7. Open

1. Root cause of the stall. A stalled run with diagnostics now exists (§6.2). It does not support the file-reclaim hypothesis, and it suggests a CPU-quota-throttled OOM retry loop (MODELED). Neither is established. A positive control for the diagnostic counters and a CPU-quota arm in the protocol are proposed.
2. An event-driven workload, replacing the fixed `sleep(1.5)` in `aggregate_memory`. It is proposed but not changed here, so that the existing stimulus stays comparable.
3. A second, independent host, and the protocol's freeze and run (founder).
4. The process-mode `setsid` exposure (§4), which is deliberate and documented. Policy: PROCESS_MODE_POLICY_001.md (PROPOSED; founder decision).
5. `read_effective` is still path-based (§3a).
6. The 20-attempt protocol is not executed, and will not be until it is frozen and separately authorized.

### 6.6 `7c53745`: both workflows PASS; diagnostics validated on both runner types

| Head | Job | Suite | Aggregate | Memory verdict | Diagnostic control |
|---|---|---|---|---|---|
| `7c53745` | regression 147943046935 | 338 discovered, 328 passed, 10 skipped, 0 failed, 0 errors | 63/63 PASS | **PASS**, twice | **PASS**, twice: `pgscan` 85024–94240, `pgsteal` 84896–84928, `pgmajfault` 2, `workingset_refault_file` 65536, no OOM kill; workdir filesystem `ext4` |
| `7c53745` | reference host 147943047189 | 338 discovered, 338 passed | 63/63 PASS (namespace 14/14, combined 1/1) | **PASS**, twice | **PASS**, twice |

- **Every diagnostic counter now has a passing positive control on both runner types.** The zeros recorded in the stalled run (default runner, §6.2) for `pgscan`, `pgsteal`, `pgmajfault` and both refault counters are therefore measured zeros. **For that run, the file-reclaim/refault hypothesis of §2 is strongly disfavoured, not excluded** (TESTED that the counters can register activity; conditional on per-cgroup `memory.stat` being the right observable, and on reclaim not occurring outside the counters' scope). *Wording corrected after independent review: "contradicted" overstated it.* The CPU-throttled OOM retry hypothesis remains MODELED.
- After the 4 MiB fsync change, the control passed where it had been OOM-killed before. That is consistent with dirty pages awaiting writeback being the earlier obstacle. It is one run each, which does not establish it.
- **Stall tally:** 20 stimulus executions with diagnostics (at `01b8d82`, `7284727`, `05bb451`, `6de6aa5` and `7c53745`); 1 stalled.
  - **Update after `7b32dda`:** 28 executions, after 4 more at `49389a7` and 4 at `7b32dda`. All 8 new runs passed, with `oom` 6–1961 and the diagnostic control passing on both runners at both heads.
  - ~~The tally is **1 in 28**.~~ **Superseded by §6.7:** that figure omitted the `4eab47f`, `4848334` and `3d73a23` jobs, and so missed a second stall. Nothing in containment changed at these heads, so this is more observation, not a fix. B1 stays open. The non-stalled runs range from `oom` 7 to 2120 and CPU 0.10–0.39 s. Higher-`oom` runs take more CPU and wall time, which fits a continuum with the stall at its extreme. That is an observation, not a model.

### 6.7 Correction: a second stall at `4eab47f`, under a green job (TESTED from the retained log)

An independent review of the CI logs found what this record had missed. `4eab47f` had been listed as "pass (docs only)" without its log being read.
- **Where:** default runner, job 147943668785 (workflow 48198276509), job conclusion **success**.
- **When:** the second execution, in the acceptance-report step (`isolation_status.py`).
- **Result:** the memory stimulus ended `deadline_exceeded` after 20.824 s, so its verdict was **INCONCLUSIVE**.
- **Retained:** the log is now kept as `integration_001/evidence/ci-job-147943668785-regression-4eab47f-INCONCLUSIVE.log`.

| Stall | Head, job | Step | Wall | `oom` | `oom_kill` | `memory.peak` | Reclaim counters | Full pressure | Cleanup |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `7284727`, 147933757174 | suite | 29.86 s | 29,016 | 1 | 62,140,416 | all 0 | 1.36 s | not confirmed |
| 2 | `4eab47f`, 147943668785 | acceptance report | 20.824 s | 18,260 | 1 | 62,144,512 | all 0 | 1.15 s | confirmed |

"Reclaim counters" are `pgscan`, `pgsteal`, `pgmajfault` and both `workingset_refault` counters.

**Corrected tally** (recounted from every retained job log, `01b8d82` through `3d73a23`):
- **40 executions: 38 PASS, 2 INCONCLUSIVE.**
- Default runner: 18 of 20. Reference host: 20 of 20.
- These are exploratory observations across changing revisions, not a prospective reliability campaign. They give no reliability estimate.

**Hypotheses.** The two stalls share a signature: thousands of OOM events, exactly one OOM kill, zero reclaim counters, and more than a second of full memory pressure. That neither confirms nor excludes the CPU-throttled OOM retry hypothesis (MODELED). File reclaim remains strongly disfavoured, not excluded.

**Gate defect exposed (CX-REPORT-GREEN-INCONCLUSIVE, TESTED).**
- Without `--require`, `isolation_status.py` exited 0 when an *executed* test was inconclusive. The default runner cannot use `--require`, because its bubblewrap groups always skip.
- So a stall in the report step left the job green, while the same stall in the suite step turned it red. This record and B1 had said INCONCLUSIVE "turns the job red". That was true only for the suite step.
- **Corrected in the next commit:** `exit_status` now returns 1 for any executed-inconclusive case, with or without `--require`. Skip-only INCONCLUSIVE groups still need `--require` to fail.
- No acceptance criterion, deadline or quota changed. The report can no longer be greener than the suite.

**Addendum, `fa0b581` (jobs 147963583443 and 147963583713; logs retained and read).** Both jobs pass. Each records two memory executions, all four PASS. The running tally is **44 executions: 42 PASS, 2 INCONCLUSIVE**. Default runner 20 of 22, reference host 22 of 22. This head carries the gate fix, but no stall occurred, so the fix's behaviour on a real stall is shown only by its unit tests (`test_isolation_status.ExitStatusTests`), not by CI. These are still exploratory observations, not a reliability estimate. *(Superseded at the next head: §6.8 records a reference-host stall, which also exercised the fix in CI.)*

### 6.8 A third stall, on the reference host, at `8c046e2` (TESTED from the retained log)

- **Job:** reference-host 147965811503 (run 48204787723), **red**. Regression 147965811516 is green, with memory PASS twice. Both logs are retained: `integration_001/evidence/ci-job-147965811503-reference-host-8c046e2-FAILED.log` and `ci-job-147965811516-regression-8c046e2.log`.
- **Step:** the acceptance report (`isolation_status.py --require`). The suite step in the same job ran 399/399 with the identity census PASS and memory PASS.
- **Verdict:** `stimulus: scope cleanup not confirmed`, INCONCLUSIVE. `deadline_exceeded` after 25.069 s; `scope_killed` true, `unit_gone` false.
- **This is the first stall on the reference host.** The earlier statement "reference host 20 of 20" (later 22 of 22) was true of the runs then observed. It does not hold as a property of that host.
- **The gate fix behaved as intended on a real stall.** The report step exited 1, so the job is red. Before `fa0b581` the same event under the default runner left the job green (§6.7).

| Stall | Head, job | Runner | Step | Wall | `oom` | `oom_kill` | `memory.peak` | Reclaim counters | Full pressure | Cleanup |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | `8c046e2`, 147965811503 | **reference host** | acceptance report | 25.069 s | 42,682 | 1 | 62,136,320 | all 0 | 1.74 s | not confirmed |

**Running tally, `01b8d82` through `8c046e2`: 48 executions, 45 PASS, 3 INCONCLUSIVE.** Default runner 22 of 24, reference host 23 of 24. These are exploratory observations across changing revisions, not a reliability estimate. No criterion, deadline or quota was changed.

**Retrospective CPU accounting across all three stalls** (`cpu.stat` deltas already in the retained records; nothing was re-run):

| Stall | Outcome | Wall (s) | CPU used (s) | Throttled time (s) | Throttled periods |
|---|---|---|---|---|---|
| 1 `7284727` | deadline_exceeded | 29.86 | 5.97 | 19.39 | 200 |
| 2 `4eab47f` | deadline_exceeded | 20.82 | 4.14 | 21.48 | 200 |
| 3 `8c046e2` | deadline_exceeded | 25.07 | 6.14 | 10.98 | 200 |
| passing stimulus runs, same jobs | finished | 1.72–1.96 | 0.10–0.39 | 0.95–3.10 | 5–20 |

The stimulus runs under `test_containment.SMALL`: **20% of one CPU**, a 100 ms period, and `operation_seconds=20.0`.

*Correction to the first version of this section (commit `78e1211`):* it gave the quota as 50%, which is the `containment.Resources` default, not the value the test uses. That error is corrected here. The commit message of `78e1211` repeats it and is left unchanged (no history rewrite).

*What this shows:*
- In every stall the scope kept burning CPU, about 15–60 times as much as a passing run.
- In stalls 1 and 2 it ran **at its quota for the whole wall time**: 0.20 × 29.86 = 5.97 s (observed 5.97), and 0.20 × 20.82 = 4.16 s (observed 4.14).
- Stall 3 is different: 6.14 s over 25.07 s is about 24%, above the nominal quota. The reason, such as burst or accounting across the period boundary, is not established.
- Over the same interval the reclaim counters stayed at zero.

That is **consistent with** the CPU-throttled OOM-retry hypothesis. It is not a confirmation: no discriminating experiment was run (B2), and these are three observations.

*The identical count:* the throttled-period count is **exactly 200** in all three stalls, although their walls differ by 9 s. 200 periods × 100 ms = 20 s, the `operation_seconds` deadline. A candidate explanation is that the scope was throttled in every period of the operation window, with the remaining wall time spent in teardown. That is **MODELED, not verified**: why throttled *time* varies by a factor of two over the same count is not explained. The count is not used as evidence for any hypothesis.

B1 stays open. Its scope is widened from "default runner" to "both runners".

**Addendum: later heads `c492950`, `77e8722`, `448aff8`** (logs retained and read). All six jobs pass, and all 12 memory executions PASS. **Running tally: 60 executions, 57 PASS, 3 INCONCLUSIVE** (default runner 28/30, reference host 29/30). Passing heads do not resolve an intermittent stall. `5ca711e`: 4 more PASS, giving **64 executions: 61 PASS, 3 INCONCLUSIVE**.

### 6.9 A fourth INCONCLUSIVE, of a different kind, at `61e321b` (TESTED from the retained log)

- **Job:** regression 148064531341 (default runner), **red**. Reference host 148064531409 is green: 438/438, census PASS, memory PASS twice.
- **Where:** the suite step. The report step's execution in the same job passed. The census FAIL in that job only reports the suite's FAILED result.
- **Verdict:** `stimulus: reporter did not finish; enforcement evidence retained`.

**This is not a stall.** It must not be counted with stalls 1–3:

| | Stalls 1–3 | `61e321b` |
|---|---|---|
| Outcome | `deadline_exceeded` after 20.8–29.9 s | **`worker_exited` after 0.51 s** |
| `oom` / `oom_kill` | 18,260–42,682 / 1 | 56 / **4** |
| CPU used; throttled periods | 4.1–6.1 s; 200 | 0.087 s; 5 |
| Full memory pressure | 1.15–1.74 s | 2.2 ms |
| Reclaim counters | 0 | 0 |
| Cleanup | confirmed in 1 of 3 | confirmed |

The worker exited, without its final report, half a second into a run that normally takes about 1.7 s, after four OOM kills. One possible reading is that the OOM killer selected the reporting process along with the over-limit children. That is a **hypothesis, not established**; the retained counters cannot tell which process was killed. The closest earlier event is the `6de6aa5` diagnostic-control INCONCLUSIVE (`worker_exited` after an OOM kill), but that was a different test.

The oracle classified it correctly: missing evidence is INCONCLUSIVE, never PASS. No criterion, deadline or quota was changed.

**Running tally, `01b8d82` through `61e321b`: 76 executions, 72 PASS, 4 INCONCLUSIVE.** That is three deadline stalls and one early exit. Default runner 31/34, reference host 33/34. Exploratory observations, not a reliability estimate.

