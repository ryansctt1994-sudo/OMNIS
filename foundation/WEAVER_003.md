# WEAVER 003 — finalized local execution receipts

## Protocol

Wrap the existing WEAVER 002 Execution with RecordedExecution. The trusted host supplies records, track definitions, grants and a total budget. Keep input objects stable during construction. Close every track (complete, partial or cancelled) before calling seal. Finalization replays the transcript and checks the entire report. The receipt contains the protocol version, SHA-256 digest of the complete canonical configuration and the report, including the transcript. Retain the original replay inputs privately, including exact code version; they are not embedded in the receipt. The canonicalization is the existing Python JSON convention, not a cross-language standard.

save(path, receipt) writes a private mode-0600 temporary file, flushes and fsyncs it, publishes it via an exclusive hard link and fsyncs its parent directory. The existing path is never replaced. Use a trusted local POSIX directory and a filesystem supporting these operations. A failure after linking may leave a complete destination file; inspect before retrying. The 16 MiB serialized receipt limit applies to persistence and loading; the host still controls memory and transport limits. Crash durability depends on the filesystem and storage system; no power-loss test performed. No live operation is persisted before finalization.

Retain the returned digest separately in a trusted store. load enforces a bounded canonical JSON file with no duplicate keys. verify requires the separately retained digest and original configuration; it repeats the transcript replay and compares the full report. save/load alone do not validate the receipt schema or semantics. These functions are for trusted local hosts, not an untrusted network endpoint.

## Boundaries

This mechanism binds a finalized report to the supplied configuration and detects changes relative to a trusted digest. It cannot prove that a session actually ran as claimed, authenticate a reviewer, recover an interrupted session, prevent deletion or a coordinated rewrite of receipt and digest, or establish truth of research leads. It does not provide an external timestamp, signature, live cancellation, process sandbox, authenticated worker routing or model prompt-injection resistance. The receipt may contain private research text. Even unsalted configuration hashes are not confidentiality guarantees; keep receipts, digests and input configurations private. No integration with the Evidence 005/006 commitment journal is asserted.

## Validation

Six new synthetic tests and the twelve WEAVER 001/002 plus three PRAXIS 001 tests passed locally (21 total, Python 3.13.5). Tests cover finalization, replay, altered summaries and transcripts, configuration changes including unused fields and grants, frozen inputs, private file creation without replacement, duplicate-key and noncanonical files. Existing execution, governor, research and benchmark blobs match the preceding repository versions. The preceding PRAXIS 001 push and pull-request CI runs succeeded at 2159dbd34dc4badd04aab2e900e0a84d7d7eaeec. Expected new cumulative inventory: 82 tests, subject to CI confirmation.

No private data, receipts or actual configuration hashes are included. No live models or external frameworks installed. Next priorities: recover historical evidence identity and Evidence 002, authenticated process-scoped routing and deadline enforcement, then matched live research evaluation with independently scored holdouts.
