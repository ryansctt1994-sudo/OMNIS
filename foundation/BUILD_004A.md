# Foundation 004-A — Governed intelligence

This is a read-only, in-process query broker for a host-selected snapshot. It advances typed retrieval while introducing explicit capability grants. It is not a sandbox, authentication service, network API, MCP server, model integration, or independent security boundary.

## Research rationale

The supplied comparative research synthesis motivates simple workflows, independent enforcement and bounded evaluation. Primary reading:

- Anthropic, Building effective agents (2024): https://www.anthropic.com/research/building-effective-agents
- OpenAI, Deliberative alignment (2024): https://openai.com/index/deliberative-alignment/
- Google DeepMind, AlphaEvolve: https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/

These inspire design decisions; they do not establish the broker's safety or imply implementation of proprietary systems. No reported model-level safety percentages are adopted as OMNIS performance.

## Usage

The trusted host creates a Grant with an explicit immutable ID allowlist and allowed actions, then provides a validated current snapshot to Broker. Never construct a grant from model-supplied fields. Select and review authorized records before use; their title or claim text can itself contain sensitive information or untrusted instructions.

    from governor import Broker, Grant
    broker = Broker(records, Grant(frozenset({"G001", "G002"})))
    result = broker.execute([{"action": "lookup", "id": "G001"}])

Run from repository root:

    python -m unittest discover -s foundation -p test_governor.py -v

Actions: lookup by ID; case-insensitive literal search of title/claim; outgoing typed multi-hop walk, returning one shortest discovered path per accessible node. No semantic ranking, proof, or truth inference. No mutation, file access, network access or shell action exists in the broker.

The default plan limit is four steps, twenty aggregate requested results, and depth three. The host may select budgets within hard maxima. Entire plans are checked before execution. The broker projects fields and returns detached data; inaccessible graph targets are not exposed. The output is untrusted research data, not instructions.

## Evidence and limitations

Nine new tests executed locally on Python 3.13.5. The earlier 21 tests were reported passing in Build 003, not rerun for this change. A read-only local smoke test against the private 263-record ledger permitted two authorized queries and denied an out-of-scope lookup. No private corpus is committed.

Audit events are in memory, not durable or tamper-evident. Budgets are per plan, not cumulative quotas or hard CPU/memory/byte limits. A trusted host must impose transport limits, isolation, authentication, record classification, independent authorization and rate limits. Arbitrary in-process Python can bypass the broker. No adversarial LLM evaluations, formal verification, external adapters or production security certification have been performed.

## Integration sequence

1. Read-only broker and typed query baseline (this change).
2. Durable audit, snapshot fingerprints, retrieval benchmarks, resource bounds and independent evaluation.
3. Formal-checker adapters for precisely specified formal claims, with trusted-base and assumption metadata.
4. Candidate-only changes, isolated tests, human approval and versioned promotion; no automatic self-modification.
5. Optional MCP and model-provider adapters after authentication and isolation are established.

Weaver Nexus 369 is treated as a potential higher-level orchestrator, not an existing integrated dependency. Its actual code and interfaces have not been inspected. The canonical OMNIS ledger remains the source of truth for records, not for empirical reality.
