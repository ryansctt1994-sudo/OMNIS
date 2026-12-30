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
| `required` | As `bubblewrap`, plus a **preflight** at construction that must demonstrate containment on this host now. All of these must hold:<br>- a host temp file and a host system file (`/etc/passwd`) are unreadable;<br>- host loopback is unreachable;<br>- host processes are invisible;<br>- the bound standard library is unwritable;<br>- there are no host environment variables;<br>- a `setsid` descendant does not survive cleanup.<br>The probe's record must have exactly the expected fields, with real booleans, `"complete": true`, a single output line and exit status 0. Missing, extra, malformed, duplicate, late or hung results refuse construction, and so does any failed property. |

There is never a fallback. A refused mode raises before the operation log is created, so nothing is written. If `bwrap` disappears after construction, the spawn fails, giving outcome `worker_exited`/`spawn failed`, never an unisolated run.

**Provenance.** Every `spawn` event in the durable log carries `isolation`: the mode, plus, for bubblewrap, the tool version, interpreter, exact argument list and (for `required`) the preflight results. `Host.isolation()` returns the same record.

The `sealed` event also carries `isolation_sha256`, the digest of that record. `reconcile(events, receipt)` requires every spawn's isolation to match that digest, rejects isolation recorded but not sealed, and returns the verified record. It returns `None` for a WEAVER 004 log, which made no claim.

The receipt format (`omnis-execution-receipt-v1`) is unchanged, and receipts still verify. **The receipt alone does not attest isolation.** The attestation is the log head that `seal()` returns: it commits to every spawn's isolation record and to the receipt digest. The head must be retained independently, like the receipt digest, because an unkeyed log could otherwise be rewritten wholesale.

**What is bound into the sandbox.** At construction, `runtime.filesystem_binds()` runs the trusted base interpreter on the host. That run imports the runtime's modules and reports the files mapped into the process (`/proc/self/maps`) and the standard library location. The following are bound, all read-only:
- the interpreter;
- exactly those shared objects (loader, libc and the rest, plus the C.UTF-8 locale data);
- the dynamic loader at the path the ELF header requests (`PT_INTERP`);
- the standard library, with `site-packages` and `dist-packages` hidden behind empty tmpfs mounts.

The sandbox also has a private `/tmp`, `/proc` and `/dev`, the single worker script (read-only, at `/opt/omnis-worker/<name>`), and the empty per-track working directory at `/work`. Nothing else from the host is visible: no `/usr` tree, `/etc`, `/home`, shell or repository. This replaces the earlier read-only bind of all of `/usr`, which in this container exposed 5 GB including `/usr/local/etc` and every installed package. A worker importing a native module outside that set fails at import, which yields the structured outcome `worker_exited`; nothing is widened silently. bwrap sets `PWD` to the sandbox's working directory and Python sets `LC_CTYPE`; neither comes from the host. The rlimit launcher still runs inside the sandbox, so CPU, memory, file-size, file-descriptor and core limits apply as before.

**GUARDIAN is unchanged.** Isolation confers no authority. Under bubblewrap the injection worker's write and out-of-scope requests are still denied, its lead stays `unverified_lead`, and receipts replay and verify identically. Workers still cannot promote knowledge, change grants, budgets or their own permissions, or bypass verification.

### Acceptance tests (`test_isolation.py`, 14 tests)

| Requirement | Test | Here |
|---|---|---|
| Unknown mode rejected; missing bwrap refuses in both modes with no log written | `FailClosedTests` (run on every host) | pass |
| Broken bwrap refuses and leaves no temp directory. Weakened sandboxes each fail the `required` preflight on the matching field: host `/tmp` bound gives `read_host_file`, `/etc` bound gives `read_host_system_file`, shared network gives `reach_host_network` | `FailClosedTests` (need bwrap) | pass |
| Preflight record must be exact and complete. 15 malformed cases refuse: empty, missing, extra or duplicate field, `"false"`, `0` or `null` for false, not complete, two records, no output, non-zero exit | `test_preflight_record_must_be_exact_and_complete` (every host) | pass |
| Empty, crashing and hung preflight probes refuse, with no residual processes or temp directories | `test_incomplete_or_hung_preflight_refuses_and_leaves_nothing` | pass |
| Isolation bound to the seal. A spawn claiming a different mode, isolation recorded but not sealed, and an altered seal are all rejected. A WEAVER 004 log reconciles as `None` | `test_isolation_is_bound_to_the_seal` (every host) | pass |
| Only the interpreter and worker are visible: no `/etc`, `/home`, `/usr/share`, `/bin/sh` or repository; package directories empty; no `/usr` bind | `test_only_the_interpreter_and_worker_are_visible` | pass |
| Process mode explicitly recorded as unisolated | `test_process_mode_is_recorded_as_unisolated` | pass |
| Preflight results and exact arguments recorded | `test_required_mode_records_verified_configuration` | pass |
| Host canary unreadable, host loopback unreachable, no file writes, no host environment, rlimits applied, limits not raisable | `test_filesystem_network_environment_and_limits` | pass |
| `setsid` descendant does not survive termination (the WEAVER 004 tripwire's escape is closed) | `test_descendants_cannot_survive_termination` | pass |
| Memory exhaustion, hang, flood, garbage and crash stay structured; sessions still seal and reconcile | `test_exhaustion_and_failures_stay_structured` | pass |
| Governance, receipts and log reconciliation identical under isolation | `test_governance_and_receipts_unchanged_under_isolation` | pass |

Environment: Ubuntu 24.04 container, Linux 6.18, CPython 3.13.18, bubblewrap 0.9.0. Full suite 122 run, 122 passed, 0 skipped as root (bubblewrap working here); `test_isolation` and `test_runtime` 28/28 as `nobody`. Without bwrap on `PATH`, 9 isolation tests skip; the 5 that need no bwrap still run.

**A green regression run is not isolation validation.** `isolation_status.py` runs in CI after the suite. It reports isolation tests executed, passed, failed and skipped, writes the result to the job summary, and raises a warning annotation when any test is skipped. With `--require` it fails the run when anything is skipped.

### GitHub runner (ubuntu-24.04, uid 1001): bubblewrap refused, fail-closed confirmed; delegated user scopes work

CI installs bubblewrap 0.9.0. Ubuntu 24.04 restricts unprivileged user namespaces through AppArmor, so bwrap fails while creating the sandbox loopback interface: `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`. The runtime therefore refuses the `bubblewrap` and `required` modes, as designed. CI result on `ac1de19`: 122 tests discovered, **113 passed, 9 skipped, 0 failed**. All 9 skips are bubblewrap-dependent isolation tests. `isolation_status.py` reports 14 isolation tests: 5 executed and passed, 9 skipped, isolation validated **NO**. The isolation guarantees are **not** demonstrated on the runner.

Making them pass there would require one of:
- lifting `kernel.apparmor_restrict_unprivileged_userns`;
- loading a bwrap AppArmor profile;
- running the tests as root.

Each of these changes host security settings or needs privilege. The authorization excludes them, so they are left to the founder's decision.

With no wrapper, the runner's measurement matches this container: host file read and create, loopback and process visibility are all possible, and a setsid descendant survives. That gap is the reason `process` mode is recorded as unisolated.

**Measured on the runner (CI run for `064aa01`), unprivileged:** `systemd-run --user --scope -p TasksMax=8` let the probe start **8 processes out of 33 attempted**, in its own cgroup (`user@1001.service/app.slice/run-….scope`). The systemd user manager delegates the v2 `pids` controller, so a per-tree task limit is enforceable there without root. In the CI run for `c6274a8`, the aggregate memory and CPU probes were also enforced:
- **Memory.** `MemoryMax=64M` with `MemorySwapMax=0`: writing 256 MiB was OOM-killed (exit -9).
- **CPU.** `CPUQuota=20%`: a 2 s busy loop received 0.21 of a CPU.

On the runner, cgroup v2 is unified, with cpuset/cpu/io/memory/pids controllers and a systemd user bus. The job's own cgroup is not writable. Whether a transient user scope actually enforces a task limit is now **measured**, not inferred: `isolation_eval.py` records this under `cgroups.systemd_scope`, with `TasksMax=8` and a 32-child attempt.

### Resource containment at WEAVER 004B (historical; addressed by WEAVER 004C below)

| Mechanism | This container | Verdict |
|---|---|---|
| cgroup v2, delegated subtree | Hybrid layout; the v2 hierarchy has only `hugetlb`, no `pids`/`memory`/`cpu` | Unavailable |
| cgroup v1 `pids` | Writable only by root (`nobody`: not writable) | Would require privileged execution, which is out of scope |
| `systemd-run --user -p TasksMax=` | No user bus here; measured on CI by `isolation_eval.py` | Unavailable here |
| `RLIMIT_NPROC` | Counts all of the real user's processes system-wide | **Not equivalent** to per-worker containment |

**Per-worker process-count and aggregate memory/CPU limits are therefore not enforced.** Per-process rlimits bound each process's CPU, memory and files, and the PID namespace ensures every descendant dies with the sandbox. A worker can still start many processes until its deadline. `isolation_eval.py` reports a read-only cgroup capability record (`cgroups` key) on any host; CI prints it for GitHub's runner. The smallest effective next step, on a host with cgroup v2 delegation (systemd user session or a delegated subtree), is one child cgroup per worker with `pids.max`, `memory.max` and `cpu.max`, removed after the group kill. Until that is demonstrated, process count remains an open exposure. *WEAVER 004C implements and validates that step with systemd user scopes on the GitHub runner. It remains unavailable in this container.*

### Deadline semantics (unchanged, restated)

Communication deadlines bound each exchange with the worker. They are computed after host work, and the track deadline is absolute from spawn. Host-side work (broker, fsync, bubblewrap start-up, preflight) has no enforceable cancellation, so **no strict end-to-end wall-clock guarantee is claimed.**

### Remaining trust assumptions

- The Linux kernel (namespaces are kernel attack surface; this is not VM isolation).
- The host user is unprivileged, or at least lacks `CAP_SYS_RESOURCE`.
- The interpreter, its mapped shared objects and its standard library are acceptable for workers to read. Since the review gate, `/usr` is no longer bound.
- bubblewrap itself.
- The host's PATH resolves the intended `bwrap`, `systemd-run` and `systemctl`.
- With `containment='required'`: systemd's user manager and the kernel's cgroup v2 controllers. Without it, process count and aggregate memory and CPU are not limited per worker.
- Workers in this repository are synthetic. **No live model or untrusted program has been run.**

## WEAVER 004C: aggregate resource containment (implemented, optional)

Four properties are kept distinct, and each is recorded and reported on its own:

| Property | How it is obtained | Status |
|---|---|---|
| Process execution | `Host` default: one process per track, rlimits, deadlines, process-group kill | Implemented |
| Namespace isolation | `isolation='bubblewrap'` or `'required'` (WEAVER 004B) | Implemented; validated in the development container, refused on the GitHub runner |
| Aggregate resource containment | `containment='required', resources=Resources(...)` | Implemented; **validated on the GitHub runner**, unavailable in the development container |
| Combined containment | Both of the above on one `Host` | Implemented; **validated on the reference host** (disposable runner plus bwrap-only AppArmor profile); not shown on the default runner or in the development container |

Authorization for untrusted or model-generated code is separate again, and is **not granted**.

### Design

`Host(..., containment='required', resources=Resources(tasks, memory_bytes, cpu_percent))` runs every worker in its own transient systemd user scope.

- **Scope properties:** `TasksMax`, `MemoryMax`, `MemorySwapMax=0`, `CPUQuota`, `OOMPolicy=continue`.
- **The trusted gate (`containment.GATE`).** It runs first inside the scope, outside bubblewrap:
  - it reads its own cgroup v2 path from `/proc/self/cgroup`;
  - it reads the kernel's `pids.max`, `memory.max`, `memory.swap.max` and `cpu.max`;
  - it writes them on a private pipe;
  - it `execve`s the sandbox and worker with an empty environment **only if they equal the request**. Otherwise it exits 70 and nothing else runs.
- **The host checks independently.** It validates the report (exact fields, absolute cgroup path without `..`, exact values), re-reads the same four files itself, and logs a `contained` event. Only then does it send the worker's first frame. A failed check gives the outcome `worker_exited` with "containment not verified".
- **Order of wrappers:** `systemd-run scope → gate → bubblewrap (if isolation) → rlimit launcher → worker`.
- **Stopping a worker.** The host:
  1. reads usage (`cpu.stat` usage, throttled time, `memory.peak`, `pids.peak`, OOM events);
  2. runs `systemctl --user kill --signal=SIGKILL` on the scope, which kills every process in the cgroup, `setsid` descendants included;
  3. confirms cleanup when the cgroup directory disappears, or, if no cgroup was verified, when systemd reports the unit inactive.
  The usage and `cleanup` record go into the outcome event.
- **Fail closed at construction.** All of the following must hold:
  - `systemd-run` and `systemctl` are present;
  - cgroup v2 is mounted;
  - systemd answers `--version`;
  - a **bounded over-limit preflight** in a real scope passes. It starts `tasks + 8` children and checks that at most `tasks` start. It writes `min(2×, +64 MiB)` of memory in a child and checks that the child is killed. It spins for 0.5 s and checks that the CPU share is at most `1.5 × quota + 0.05`. It also checks that the scope is gone afterwards.

  Anything else refuses before the log exists. There is no fallback to uncontained execution.
- **The gate as the scope's anchor.** After verification the gate forks the worker. It stays in the scope, holding no frame pipes, until the host has read usage and killed the scope (it leaves by itself after 600 s at most). Without it, a worker that exits normally empties the scope, systemd removes the cgroup at once, and usage is lost. CI showed this race (`usage` was `{}` in one run out of two). The gate reports the worker's own exit status on its pipe (`usage.worker_exit`; `null` if the worker was still exiting when stopped). Under containment, the outcome's `exit_status` is the gate's. The gate occupies one task and a few MiB of the scope's budget. The preflight now also requires CPU accounting (`usage_usec > 0`).
- **`OOMPolicy=continue`.** Found on the runner: systemd 255 applies `OOMPolicy=stop` to scopes by default, so one OOM kill stopped the whole scope. With `continue`, the kernel kills the offending process and the worker receives a structured outcome. Memory stays bounded either way.

### Provenance and binding

| Record | Where | Bound by |
|---|---|---|
| Containment configuration: backend, systemd version, requested `Resources`, unit properties, cgroup root, preflight measurements | `containment` in every `spawn` event; `Host.containment()` | `containment_sha256` in the `sealed` event |
| Verified effective limits and cgroup path per worker | `contained` event | log hash chain |
| CPU and memory usage, and cleanup outcome per worker | `outcome` event (`usage`, `cleanup`) | log hash chain |

`reconcile` requires every spawn's containment to match the sealed digest. It requires the `contained` event before any journal operation and before a `finished` outcome, and rejects containment that is recorded but not sealed. `boundary(events, receipt)` returns `{'isolation': ..., 'containment': ...}`.

Backward compatibility: with the default `containment='none'`, the spawn, outcome and seal shapes are exactly those of WEAVER 004B, and WEAVER 004 logs still reconcile. The receipt format `omnis-execution-receipt-v1` is unchanged.

**Digests to retain independently, for verification:**
- the receipt digest (`digest(receipt)`);
- the operation-log head returned by `Host.seal()`.

The head commits to the isolation and containment records, every verified limit and every cleanup outcome. The receipt alone attests none of these.

### Acceptance tests (`test_containment.py`, 20 tests; written before the implementation)

| Group | Tests | Development container | GitHub runner (`ed6b8a1`) |
|---|---|---|---|
| Portable: validation, unknown mode, default shape unchanged, missing systemd, failed scope creation, no cgroup v2, combined requires both, gate executes only after verifying, gate refuses incorrect or missing limits (10 cases, including each controller unavailable), gate refuses v1-only membership, exact report, containment bound to the seal | 12 | 12 passed | 12 passed |
| Scope (runner at `ed6b8a1`): preflight measured and recorded, process count on the worker tree, aggregate memory across descendants, CPU quota, `setsid` descendants removed with the scope, incorrect effective limits refuse the worker (it never starts), governance, receipts and provenance preserved | 7 | skipped (no cgroup v2 unified hierarchy) | **7 passed** |
| Combined (bubblewrap + scope) | 1 | skipped (no scope) | skipped (bubblewrap refused) |

Full suite, development container: 142 discovered, 134 passed, 8 skipped. GitHub runner at `ed6b8a1`: 142 discovered, **132 passed, 10 skipped**, 0 failed. `isolation_status.py` reports, for the runner: namespace isolation NO (9 skipped), aggregate containment **yes** (19/19), combined NO (1 skipped).

All workloads are bounded: at most 64 sleeping children, at most 8 × 128 MiB, at most 2 s of spinning. Each one stays inside limits that the test itself sets.

### Liveness near the memory limit (found on the runner)

With `MemorySwapMax=0`, a tree that grows to just under `MemoryMax` makes the kernel reclaim file-backed pages, including interpreter code, before it OOM-kills. That can stall the worker for seconds. On the runner, a worker with four 48 MiB children missed a 4 s exchange deadline: the outcome was `deadline_exceeded`, the bound held and the tree was killed.

**Memory is bounded, but latency under memory pressure is not.** The track deadline still ends the attempt. The acceptance test therefore checks the bound itself, with wider deadlines: `memory.peak` ≤ limit, at least one OOM kill in the scope's `memory.events`, and fewer than four children alive. Setting `MemoryHigh` below `MemoryMax`, to throttle before the hard limit, is a possible later refinement; it is not measured here.

### Effective-limit evidence (GitHub runner, `f1ebd1d`, systemd 255.4, uid 1001)

The `isolation_eval.py` record (`containment` key) for `Resources(tasks=8, memory_bytes=64 MiB, cpu_percent=20)`:

| Limit | Kernel value read by gate and host | Over-limit probe | Result |
|---|---|---|---|
| Process count | `pids.max` = 8 | 16 attempted | **8 started** |
| Memory, no swap | `memory.max` = 67108864, `memory.swap.max` = 0 | 128 MiB written by a child | **killed (exit -9)** |
| CPU | `cpu.max` = 20000 100000 | 0.5 s busy loop | **0.212 of a CPU** |
| Cleanup | n/a | scope after the probe exited | **unit gone** |

In the preflight, `scope_killed` is false and `usage` is empty because the probe had already exited and systemd had collected the scope. For workers stopped while they are running, both are recorded in the outcome event, and the scope tests assert that the unit is gone.

### Combined containment: validated on the reference host (`e422e42`)

Workflow `reference-host.yml`, run 48153681643, on GitHub's disposable ubuntu-24.04 VM (kernel 7.0.0-1020-azure, systemd 255.4, bubblewrap 0.9.0, uid 1001, unprivileged):

- **Before configuration:** `check.sh` passed every requirement except "bubblewrap creates namespaces unprivileged".
- **Operator step (founder-authorized):** loaded `reference-host/omnis-bwrap.apparmor`, which grants user namespaces to `/usr/bin/bwrap` only. `kernel.apparmor_restrict_unprivileged_userns` read 1 before and after, and an unconfined `unshare --user` was still refused.
- **After configuration:** `check.sh` passed every requirement.
- **Full suite:** 142 discovered, **142 passed, 0 skipped, 0 failed**.
- **`isolation_status.py --require`** exited 0:
  - namespace isolation 14/14;
  - aggregate containment 19/19;
  - **combined containment 1/1**: `isolation='required'` and `containment='required'` together; the worker tree was held to 8 processes; the sealed log binds both records.
- **Bubblewrap candidate in `isolation_eval.py`:** no host file read or create, no loopback or resolver, host processes invisible, no `setsid` escape, 24.7 ms median start-up. The capability report is kept as the run's artifact.

**Scope of this result.** It was demonstrated on one disposable VM type with synthetic, bounded workloads. It is not a claim about other kernels or distributions, about adversarial code or about side channels. It does not authorize untrusted or model-generated execution, which remains a separate founder decision.

### Combined containment: why the development container and default runner cannot show it

No available host provides both capabilities:
- the development container has bubblewrap but no systemd user manager or unified cgroup v2;
- the GitHub runner has delegated user scopes, but AppArmor refuses unprivileged user namespaces to bubblewrap.

Making either work would mean changing host security policy or using privilege, both of which are excluded. Neither host can show combined containment by itself. The reference-host workflow above applies the documented operator step to a disposable runner.

### Reference-host specification (same-host validation)

A dedicated Linux machine or VM, not shared with production, with:

| Requirement | Check |
|---|---|
| Linux ≥ 5.15 (≥ 6.1 adds `pids.peak`), x86_64 or arm64 | `uname -r` |
| cgroup v2 unified hierarchy only | `test -f /sys/fs/cgroup/cgroup.controllers` and `stat -fc %T /sys/fs/cgroup` = `cgroup2fs` |
| systemd ≥ 253 (`OOMPolicy` on scopes) with a running user manager for the test user (login session, or the operator's `loginctl enable-linger <user>`) | `systemctl --user is-system-running`; `systemd-run --version` |
| `pids`, `memory` and `cpu` delegated to the user manager (systemd's default delegates `pids` and `memory`; `cpu` may need the operator's `Delegate=cpu cpuset io memory pids` drop-in for `user@.service`) | `cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers` lists `cpu memory pids` |
| Swap accounting present (`memory.swap.max` exists) | the file exists in the user service's cgroup |
| Unprivileged user namespaces allowed for bubblewrap: not restricted by AppArmor, or a distribution-provided bwrap profile is in place, as an operator decision on that dedicated host | `bwrap --unshare-all --die-with-parent --ro-bind / / true` succeeds as the test user |
| bubblewrap ≥ 0.8 | `bwrap --version` |
| CPython 3.13, the repository checked out, a non-root test user | `python3 --version`; `id -u` ≠ 0 |

Examples that should meet this by default:
- Debian 12 with a newer systemd from backports;
- Fedora 39 or later;
- Ubuntu 24.04 with the operator's AppArmor bwrap profile.

The founder authorized using GitHub's disposable runner as the reference host (`.github/workflows/reference-host.yml`). No other host has been provisioned.

### Commands for authorized same-host validation

Run as the non-root test user, from the repository root:

```
python3 foundation/isolation_eval.py > capability.json    # read-only discovery plus scope evidence
python3 -m unittest discover -s foundation -v               # full regression
python3 foundation/isolation_status.py --require             # exits 1 if any acceptance test skipped or failed
```

Combined containment counts as demonstrated only when `isolation_status.py --require` exits 0 on that host, with `Combined containment ... Validated on this host: yes`, and the logs and `capability.json` are retained with the commit hash.

## Not done (next slices)

1. Repeat the reference-host validation on a second, non-GitHub host (another distribution or kernel) before relying on combined containment generally; instructions, the exact reference-host configuration and the preserved evidence are in `REFERENCE_HOST.md`.
2. Concurrent tracks. Execution is serialized today. Concurrency needs a scheduler and per-worker deadlines on one selector.
3. Crash recovery: resuming or closing a session from an `OperationLog` left by a crashed host. The log is durable, but nothing reads it back into a live session yet.
4. Authenticated remote workers (keys per spawn). Not needed while workers are local children.
5. Live models: only after the above and a preregistered PRAXIS evaluation protocol.
