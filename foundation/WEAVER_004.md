# WEAVER 004 — Controlled worker execution (Increment 002, first slice)

Status: implemented and tested with **deterministic synthetic workers only**. No model, network adapter, new runtime dependency or OS sandbox is introduced. POSIX only (Linux tested).

## What it does

`runtime.Host` runs each research track in its own OS process. Tracks run one at a time.

```
Host (trusted)  ── owns ──>  RecordedExecution (WEAVER 003)  ── wraps ──>  Execution / GUARDIAN Broker
   │  spawn: python -I -S -c LAUNCHER <rlimits> worker.py ...   (new session, env={}, empty temp cwd,
   │                                                             stderr discarded, only fds 0-2)
   ├── frames: 4-byte big-endian length + canonical JSON (≤ 16 KiB inbound)
   ├── deadlines: per exchange and per track (monotonic wall clock)
   ├── OperationLog: fsynced, hash-chained JSON lines, written before every reply
   └── stop: SIGKILL to the process group, then reap
```

GUARDIAN remains the only authority boundary. A worker can send exactly two messages:

- `{"type":"request","request":<string>}`: passed unchanged to `Execution.execute`, which charges budget before decoding, runs at most one read-only broker action and returns `allowed`/`denied`.
- `{"type":"finish","status","leads","gaps"}`: validated by `Session.close`. Leads become `unverified_lead`. A worker cannot set standing, name a track, change a grant or write a record.

Track identity is bound by the host at spawn; the worker is told its track in a `start` frame and never names one.

## Protocol rules

- Every frame must be compact, key-sorted, finite JSON with no duplicate keys (`strict_json.load_exact`, the I-001 rule). Anything else is a `protocol_violation`.
- The length header is checked before the body is read. The host never buffers more than one frame (≤ 4 + 16,384 bytes).
- A zero-length frame, an unknown `type`, extra or missing keys, or an invalid finish (bad status, lead fields, gap types) is a `protocol_violation`.

## Structured outcomes

Each `run` returns exactly one outcome and logs it:

| Outcome | Cause |
|---|---|
| `finished` | Worker sent a valid `finish`. |
| `deadline_exceeded` | No complete frame, or the worker stopped reading, within the per-exchange or per-track deadline. |
| `protocol_violation` | Oversized, partial-then-invalid, malformed, noncanonical or unauthorized message. |
| `worker_exited` | Output or input closed before `finish` (crash, early exit, memory limit). |
| `budget_exhausted` | Session/track operation budget refused another request. |

Any outcome other than `finished` closes the track as `cancelled` with gap `worker outcome: <outcome>`. That keeps every run reproducible by the existing receipt replay.

## Durable record and receipts

`OperationLog` is opened with `O_CREAT|O_EXCL|O_APPEND`, mode 0600. It holds `spawn`, `journal` (every Execution journal entry, appended and fsynced **before** the reply is sent), `outcome` and `sealed` events. Each line is `{"seq","previous","event","hash"}` in exact canonical form. The hash covers seq, previous and event.

Verification checks:

- `verify_log(path, expected_head)` checks byte-exact lines, sequence, chain and head. A missing trailing newline or a dropped tail is detected only against a trusted head, as with every hash chain here.
- `reconcile(events, receipt)` requires the logged journal to equal the receipt's journal, and the log to end with this receipt's digest.
- `receipts.verify` independently replays the receipt against the original configuration.

## Measured isolation (Ubuntu 24.04, CPython 3.13.18)

Measured by the `probe` synthetic worker and asserted in `test_enforced_limits_and_measured_exposure`.

| Property | Result |
|---|---|
| CPU seconds, address space, open files, file size, core size | Soft and hard limits lowered before worker code runs (`RLIMIT_CPU` 5, `RLIMIT_AS` 512 MiB, `RLIMIT_NOFILE` 32, `RLIMIT_FSIZE` 0, `RLIMIT_CORE` 0). A 2 GiB allocation fails → `worker_exited`. |
| Writing file contents | Blocked (`RLIMIT_FSIZE` 0). Creating an empty file in the temporary working directory is still possible; the directory is deleted afterwards. |
| Environment | Empty (`env={}`); isolated mode (`-I -S`). |
| Raising its own limits | Refused for an unprivileged worker and for root without `CAP_SYS_RESOURCE` (this container). **A root worker with `CAP_SYS_RESOURCE` can raise them.** Never run the host as privileged root. |
| Child processes | Killed with the process group (`test_process_group_killed`). |
| **Reading files outside the workdir** | **Not prevented.** The worker can read anything the host user can. |
| **Network sockets** | **Not prevented.** |
| **Escaping the process group** | **Not prevented:** a child that calls `setsid()` survives the group kill (tripwire test `test_known_exposure_new_session_escapes_group_kill`). |

Conclusion: this is a process boundary with resource limits, deadlines and a bounded protocol. **It is not a sandbox.** It is safe for the synthetic workers in this repository and for host-written code. It is **not** safe for untrusted or model-generated code, or for a worker with access to private files. Those require filesystem, network and process-namespace isolation (for example bubblewrap, nsjail or a container runtime) plus process-count or cgroup limits. That is a runtime-dependency decision for the founder, to be made after measuring each candidate with the same probe.

## Acceptance evidence

`test_runtime.py`: 8 tests; the adversarial table covers 13 behaviours.

| Synthetic worker | Expected outcome | Result |
|---|---|---|
| cooperative | finished, receipt and log verify and reconcile | pass |
| hang, partial_frame, deaf (never reads; the host's ~81 KB reply blocks, detail `worker not reading`) | deadline_exceeded, within track deadline + 1.5 s | pass |
| crash, exit_before_start, memory (2 GiB) | worker_exited | pass |
| oversize_header (2^31), garbage, noncanonical, impersonate (extra `track`), self_grant, forged_standing | protocol_violation | pass |
| flood | budget_exhausted | pass |
| injection (obeys instructions in retrieved text) | write and out-of-scope requests denied; lead stays `unverified_lead` | pass |
| forker / forker_escape | grandchild killed / escape documented | pass |

Every adversarial case is followed by a cooperative track in the same session, and the session still seals and verifies. No worker processes remained after any test run (checked with `ps`). Results: 102/102 tests on the full suite, repeated runs, as root and as `nobody`.

Measured overhead (20 runs): a cooperative track, from spawn through one operation and finish, takes 26.9 ms median, 36.5 ms max, including per-entry fsync. Seal, log verification and reconcile take 1.6 ms median.

## Cross-review follow-up (independent ChatGPT review of PR #3)

Each observation was reproduced with a probe before any change. Every fix has a regression test that fails without it (`WeaverCrossReviewTests`, 6 tests).

| Observation | Finding | Change |
|---|---|---|
| 1. `OperationLog.append`: partial writes, fsync failure, sequence | **Confirmed.** A short `os.write` left a torn line while the host carried on. After a failed fsync, sequence state had already advanced, so the next append produced a log that no longer verified. | Loop until the whole line is written. Advance seq/head/size only after fsync succeeds. Any write or fsync error marks the log unusable and refuses further appends; nothing is retried or guessed. An unsynced line that reached the file shows up as a tail past the host's trusted head. |
| 2. Deadline semantics | **Clarified, no defect.** Each send/receive gets a fresh per-exchange deadline computed *after* host work (broker, fsync), so host time never shortens a worker's window. The track deadline is absolute from spawn and does include host time. Host work has no deadline of its own: it is bounded by the snapshot caps and is not worker-controllable (workers cannot write files). | Documented here. The residual risk is misattributing a host stall longer than the track deadline as `deadline_exceeded`. |
| 3. Startup failure | **Confirmed.** A `Popen` failure leaked the temporary directory, left a spawn with no outcome, and allowed the track to run again. | Spawn failure becomes outcome `worker_exited`, detail `spawn failed`, `exit_status` null. The workdir is always removed. A track can be attempted only once, even if the host raises mid-run, and an unfinished attempt blocks sealing. |
| 4. Repeated `Host.seal` | **Confirmed.** A second call appended a second `sealed` event and broke reconcile. | `seal` is idempotent: it returns the same receipt (as a fresh copy) and head, and appends nothing. |
| 5. Outbound and aggregate limits | **Bounded already; made explicit.** Responses derive from a snapshot capped at 1,000,000 characters. Inbound is at most (budget + 1) frames × 16 KiB, about 1 MiB at the maximum budget of 60. | `MAX_OUTBOUND` = 4 MiB is asserted on every host frame. Exceeding it is a host invariant error (`RuntimeError`), not blamed on the worker. |
| 6. Reconcile lifecycle | **Confirmed.** A log with its spawn/outcome events removed, or one claiming a crashed track `finished`, still reconciled. | `reconcile` now checks, per track: one spawn → its own journal entries, ending in a close → one outcome, with no interleaving. It also checks every track is present, the outcome is consistent with the receipt (host failure marker present exactly when not `finished`), and that the log ends with the single `sealed` event. Workers can no longer send gaps starting with the host marker `worker outcome: `. |

Tests: 102 → 108, all passing, repeated runs, as root and as `nobody`. No worker processes or `omnis-worker-*` directories left behind.

## WEAVER 004B: isolation candidates (measured)

`python foundation/isolation_eval.py` runs one probe under each candidate. It wraps the runtime's own rlimit launcher, with a host canary file, a host loopback listener and an escape token. Results in this environment (Ubuntu 24.04 container, CPython 3.13.18), identical as root and as `nobody`:

| Property | No wrapper (current runtime) | bubblewrap 0.9.0 | rootless/rootful Podman 4.9.3 |
|---|---|---|---|
| Read a host file | **yes** | no | not measurable here |
| Create a host file | **yes** | no | — |
| Reach host loopback / resolve DNS | **yes / yes** | no / no | — |
| See host processes | **yes** | no (own PID namespace) | — |
| `setsid` child survives cleanup | **yes** | no (PID namespace torn down) | — |
| Raise own hard limits (unprivileged) | no | no | — |
| Process-count limit | none (49 started) | none (49 started) | `--pids-limit` needs the cgroup pids controller |
| Startup, median of 5 | 14.0–21.5 ms | 17.8–20.5 ms | — |
| Install / maintenance | — | Ubuntu main package, one setuid-free binary, no daemon | Ubuntu package with runc/crun, storage, cgroups; failed here |

Podman could not start in this nested container. Rootful failed because runc could not mount cgroups. With `--cgroups=disabled`, runc rejects NoCgroups. Rootless needs a writable `$HOME`, subordinate IDs and cgroup v2 delegation. That is an operational-burden data point, not a verdict on Podman. **nsjail** is not packaged for Ubuntu 24.04; it would have to be built from source and maintained, so it was not measured.

Process-count limits: bubblewrap does not provide one. `RLIMIT_NPROC` is not a usable substitute: it counts every process of the real user system-wide. With a limit of 16, only 3 children could start. A reliable limit needs a dedicated user per worker or a cgroup (`systemd-run --user -p TasksMax=` or Podman `--pids-limit` on a cgroup v2 host).

Remaining trust assumptions with bubblewrap: the kernel (namespaces and seccomp are kernel attack surface, so this is not VM isolation); the host user's privileges (never run privileged root); what is bound read-only (`/usr` is visible to the worker); CPU, memory and file limits still come from rlimits; no process-count limit. gVisor and Firecracker give stronger kernel isolation, with considerably more operational weight; they are not justified until real untrusted code is in scope.

**Recommendation: the smallest effective architecture.** Add bubblewrap as an **optional, explicitly configured** worker wrapper in `runtime.Host`, using the measured argument set (`--unshare-all --die-with-parent --new-session --cap-drop ALL --clearenv`, read-only `/usr`, private `/tmp`, `/proc`, `/dev`, only the workdir bound). Keep the rlimit launcher inside it. Add a process-count limit through a dedicated worker user or a cgroup where the host supports one. Fail closed (refuse to run) when isolation is required but bubblewrap is unavailable. Extend `isolation_eval.py` into a test that runs whenever bubblewrap is present. This adds a system tool dependency (`bubblewrap`), so it requires founder approval before it is implemented.

## WEAVER 004B: optional isolation backend (implemented)

Authorized by the founder: bubblewrap as an **optional** Linux system dependency. Synthetic workflows never require it.

`Host(..., isolation=mode)`:

| Mode | Behaviour |
|---|---|
| `process` (default) | WEAVER 004 behaviour: process boundary and rlimits only. Recorded as `{"mode": "process"}`: unisolated, explicitly. |
| `bubblewrap` | Every worker runs inside bubblewrap with `runtime.BWRAP_BASE`. If `bwrap` is missing, or fails a start-up smoke run, `Host` refuses to construct. |
| `required` | As `bubblewrap`, plus a **preflight** at construction that must demonstrate containment on this host now. All of these must hold: host file unreadable, host loopback unreachable, host processes invisible, the interpreter prefix unwritable, no host environment variables, and a `setsid` descendant does not survive cleanup. Any failure refuses construction. |

There is never a fallback. A refused mode raises before the operation log is created, so nothing is written. If `bwrap` disappears after construction, the spawn fails, giving outcome `worker_exited`/`spawn failed`, never an unisolated run.

**Provenance.** Every `spawn` event in the durable log carries `isolation`: the mode, plus, for bubblewrap, the tool version, interpreter, exact argument list and (for `required`) the preflight results. `Host.isolation()` returns the same record.

**What is bound into the sandbox:** `/usr` (read-only; the interpreter's prefix is also bound read-only if it lives elsewhere, e.g. GitHub's tool cache), a private `/tmp`, `/proc`, `/dev`, the single worker script (read-only, at `/opt/omnis-worker/<name>`), and the empty per-track working directory at `/work`. bwrap sets `PWD` to the sandbox's working directory and Python sets `LC_CTYPE`; neither comes from the host. The rlimit launcher still runs inside the sandbox, so CPU, memory, file-size, file-descriptor and core limits apply as before.

**GUARDIAN is unchanged.** Isolation confers no authority. Under bubblewrap the injection worker's write and out-of-scope requests are still denied, its lead stays `unverified_lead`, and receipts replay and verify identically. Workers still cannot promote knowledge, change grants, budgets or their own permissions, or bypass verification.

### Acceptance tests (`test_isolation.py`, 10 tests)

| Requirement | Test | Here |
|---|---|---|
| Unknown mode rejected; missing bwrap refuses in both modes with no log written | `FailClosedTests` (run on every host) | pass |
| Broken bwrap refuses; weakened sandbox (host `/tmp` bound) fails `required` preflight on `read_host_file` | `FailClosedTests` (need bwrap) | pass |
| Process mode explicitly recorded as unisolated | `test_process_mode_is_recorded_as_unisolated` | pass |
| Preflight results and exact arguments recorded | `test_required_mode_records_verified_configuration` | pass |
| Host canary unreadable, host loopback unreachable, no file writes, no host environment, rlimits applied, limits not raisable | `test_filesystem_network_environment_and_limits` | pass |
| `setsid` descendant does not survive termination (the WEAVER 004 tripwire's escape is closed) | `test_descendants_cannot_survive_termination` | pass |
| Memory exhaustion, hang, flood, garbage and crash stay structured; sessions still seal and reconcile | `test_exhaustion_and_failures_stay_structured` | pass |
| Governance, receipts and log reconciliation identical under isolation | `test_governance_and_receipts_unchanged_under_isolation` | pass |

Environment: Ubuntu 24.04 container, Linux 6.18, CPython 3.13.18, bubblewrap 0.9.0. Full suite 118/118 as root; `test_isolation` and `test_runtime` 24/24 as `nobody`. Without bwrap on `PATH`, 118 pass with 7 skipped: the bubblewrap tests skip and the fail-closed test still runs. `required` construction including preflight takes 0.26 s; per-worker start-up overhead is within run-to-run noise (median 14–22 ms with and without the wrapper across runs).

### GitHub runner (ubuntu-24.04, uid 1001): bubblewrap refused, fail-closed confirmed

CI installs bubblewrap 0.9.0. Ubuntu 24.04 restricts unprivileged user namespaces through AppArmor, so bwrap fails while creating the sandbox loopback interface: `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`. The runtime therefore refuses the `bubblewrap` and `required` modes, as designed. The 7 bubblewrap-dependent tests skip and the remaining 111 pass. The isolation guarantees are **not** demonstrated on the runner.

Making them pass there would require one of:
- lifting `kernel.apparmor_restrict_unprivileged_userns`;
- loading a bwrap AppArmor profile;
- running the tests as root.

Each of these changes host security settings or needs privilege. The authorization excludes them, so they are left to the founder's decision.

With no wrapper, the runner's measurement matches this container: host file read and create, loopback and process visibility are all possible, and a setsid descendant survives. That gap is the reason `process` mode is recorded as unisolated.

On the runner, cgroup v2 is unified, with cpuset/cpu/io/memory/pids controllers and a systemd user bus. The job's own cgroup is not writable. Whether a transient user scope actually enforces a task limit is now **measured**, not inferred: `isolation_eval.py` records this under `cgroups.systemd_scope`, with `TasksMax=8` and a 32-child attempt.

### Resource containment: process count is still a blocker here

| Mechanism | This container | Verdict |
|---|---|---|
| cgroup v2, delegated subtree | Hybrid layout; the v2 hierarchy has only `hugetlb`, no `pids`/`memory`/`cpu` | Unavailable |
| cgroup v1 `pids` | Writable only by root (`nobody`: not writable) | Would require privileged execution, which is out of scope |
| `systemd-run --user -p TasksMax=` | No user bus here; measured on CI by `isolation_eval.py` | Unavailable here |
| `RLIMIT_NPROC` | Counts all of the real user's processes system-wide | **Not equivalent** to per-worker containment |

**Per-worker process-count and aggregate memory/CPU limits are therefore not enforced.** Per-process rlimits bound each process's CPU, memory and files, and the PID namespace ensures every descendant dies with the sandbox. A worker can still start many processes until its deadline. `isolation_eval.py` reports a read-only cgroup capability record (`cgroups` key) on any host; CI prints it for GitHub's runner. The smallest effective next step, on a host with cgroup v2 delegation (systemd user session or a delegated subtree), is one child cgroup per worker with `pids.max`, `memory.max` and `cpu.max`, removed after the group kill. Until that is demonstrated, process count remains an open exposure.

### Deadline semantics (unchanged, restated)

Communication deadlines bound each exchange with the worker. They are computed after host work, and the track deadline is absolute from spawn. Host-side work (broker, fsync, bubblewrap start-up, preflight) has no enforceable cancellation, so **no strict end-to-end wall-clock guarantee is claimed.**

### Remaining trust assumptions

- The Linux kernel (namespaces are kernel attack surface; this is not VM isolation).
- The host user is unprivileged, or at least lacks `CAP_SYS_RESOURCE`.
- `/usr` contents are acceptable for workers to read.
- bubblewrap itself.
- The host's PATH resolves the intended `bwrap`.
- Process-count limits are absent (above).
- Workers in this repository are synthetic. **No live model or untrusted program has been run.**

## Not done (next slices)

1. Per-worker cgroup v2 limits (`pids.max`, `memory.max`, `cpu.max`) on a host with delegation; demonstrate before claiming.
2. Concurrent tracks. Execution is serialized today. Concurrency needs a scheduler and per-worker deadlines on one selector.
3. Crash recovery: resuming or closing a session from an `OperationLog` left by a crashed host. The log is durable, but nothing reads it back into a live session yet.
4. Authenticated remote workers (keys per spawn). Not needed while workers are local children.
5. Live models: only after the above and a preregistered PRAXIS evaluation protocol.
