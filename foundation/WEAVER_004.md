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

## Not done (next slices)

1. OS isolation evaluation: probe bubblewrap/nsjail/container candidates with `synthetic_workers.py probe`, then decide (founder approval required for any dependency).
2. Concurrent tracks. Execution is serialized today. Concurrency needs a scheduler and per-worker deadlines on one selector.
3. Crash recovery: resuming or closing a session from an `OperationLog` left by a crashed host. The log is durable, but nothing reads it back into a live session yet.
4. Authenticated remote workers (keys per spawn). Not needed while workers are local children.
5. Live models: only after the above and a preregistered PRAXIS evaluation protocol.
