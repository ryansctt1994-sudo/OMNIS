# Weaver 001 — bounded research handoff

## Origin and scope

Workflow reference: [Google Gemini DemoLab Deep Research](https://github.com/google-gemini/demolab/blob/main/skills/deep-research/SKILL.md), Apache-2.0, inspected skill blob 840a26b78cb9c270529560fe009b686b91e48b4c. The OMNIS implementation is original Python code inspired by the general workflow: distinct investigative tracks, bounded operations, explicit evidence locators, partial results and unresolved questions. No upstream plugin is installed or executed. Upstream evaluation claims do not establish OMNIS performance.

## Contract

The trusted host creates a Session from one to five Track objects. Use a direct answer for narrow lookups and distinct questions for larger studies. Each track has a default of eight operations and maximum of twelve, with a session default of forty and maximum of sixty. The host serializes calls and charges before each external operation, including failed operations. Close tracks once, preserving gaps when partial, cancelled or empty. Report open tracks explicitly; a complete track status does not mean its claims are true.

Lead objects carry a claim, source URL, locator, access report and optional excerpt. Even reported source inspection is unverified metadata. No automatic evidence grade, canonical record, identity binding, source independence or correction adjudication is produced. LOGOS must independently inspect sources and establish exact scope and revision identity before submitting a separate assessment under the existing evidence rules.

## Limits

This is a local in-memory handoff prototype, not a concurrent agent scheduler, model adapter, network sandbox or durable session store. It does not call the existing governor broker automatically. A host may separately use that read-only broker under a trusted Grant; do not expose raw ledgers to workers. All calls must be serialized by the host; the prototype has no locking, timers or cancellation of running tasks. Its budgets constrain accounted operations only, not unmanaged tools. URL checks are syntactic only, not proof of public accessibility or SSRF safety. A future network adapter must enforce an allowlist, redirect and address restrictions, authentication, output and time limits. A future transport must bound inputs before parsing or materializing sequences. Worker outputs are untrusted data, not instructions. Report contents require privacy review before export. No private records are included.

## Validation and next gates

Six new synthetic tests passed locally (Python 3.13.5). The preceding Foundation CI push and pull request runs succeeded at 5dfc29976eb06d1260f2c7531d4dc889174b9383. The cumulative workflow will exercise these tests when this increment runs; do not assume success in advance.

Before runtime integration: demonstrate a bounded read-only host with deterministic fixtures, independent source verification and a baseline comparison. Preserve the historical identity and Evidence 002 recovery gates. Frontend design is deferred until the data contract and runtime are stable.
