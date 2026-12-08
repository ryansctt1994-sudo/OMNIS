# WEAVER 002 — controlled local cognitive execution

## Scope

Connect WEAVER 001 Session to the existing GUARDIAN Broker. Trusted host supplies snapshot, Track objects, per-track Grant objects, and authenticated track routing outside this module. Expose only the narrowly scoped request interface through a future transport, never the Python object or raw records. No model calls, network access, arbitrary code execution, or canonical writes.

Each admitted request is charged before decoding and can execute at most one broker action. Malformed/denied requests consume budget. Lock serialization makes accounting and close operations atomic with respect to concurrent calls through this bridge. Unknown/closed/exhausted requests are refused before execution and not appended, preventing unlimited journal growth from repeated refusals. Oversize requests are recorded as null. Caps: 1,000 trusted snapshot records, 1,000,000 serialized snapshot characters, 4,096 request characters, existing per-track and session operation limits. The host must bound transport bytes, trusted inputs and process resources independently. Snapshot contents must already be trusted and appropriate for each grant; field projection is not a general secret detector.

Per-track grants constrain record IDs, operation types, graph paths, depth and result count using the existing broker. Retrieved text remains data; no text is executed. This does not establish robustness of a future model against prompt injection. Worker leads remain unverified. Closing a track as cancelled prevents later admission; it does not interrupt a running operation. No wall-clock timeout or process isolation is provided.

The in-memory transcript records admitted operations (including denials) and successful track closures. Replay reconstructs results using the same snapshot, track definitions, grants and total budget; a changed response is detected in the tested fixture. It is not a durable, authenticated, complete or tamper-proof audit journal: truncation and consistent substitution are not excluded, refused admissions are not recorded, and replay inputs must be retained independently. Treat transcripts as private. Unexpected host/broker failures require host handling; there is no crash recovery. Do not expose this object to arbitrary Python worker code.

## Validation

Six new local synthetic execution tests plus the six WEAVER 001 tests passed on Python 3.13.5. The local research.py and governor.py Git blobs match the preceding repository versions. Tests cover scoped projection, snapshot freezing, denial charging, batched and malformed requests, cancellation, graph boundaries, concurrent admission and deterministic transcript replay. Under 20 concurrent attempts and a global budget of two, two are admitted and eighteen refused. This is a mechanical test, not a research-quality benchmark.

## Next evaluation

W002-01 implemented for the local broker; W002-02/03 implemented within the trusted bridge, not for arbitrary external tools. W002-04/05/06 partial (memory transcript, future-admission cancellation, non-executed data; no durable journal, live cancellation, timeout or model isolation). W002-07 local deterministic replay prototype. W002-08/09/10 deferred.

Before live research workers: authenticated routing, process isolation, deadline/cancellation, bounded transport, durable session receipts and source verification. Then preregister a paired evaluation of single agent, single agent with memory, multi-agent, and governed OMNIS on matched questions/source access/budgets; score blinded factual accuracy, citation entailment, contradictions, calibrated abstention, reproducibility, cost and time. No improvement or independence is assumed. Maintain simpler baselines and ablate components that fail to improve outcomes.
