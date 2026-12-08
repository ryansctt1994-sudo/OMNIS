# PRAXIS 001 — component ablation and research evaluation protocol

## External research reviewed

- Inspect AI Tasks: https://inspect.aisi.org.uk/tasks.html — separate datasets, solvers and scorers. Its sandbox and execution-limit interfaces are candidates for later live model evaluation.
- Google FACTS Grounding: https://deepmind.google/blog/facts-grounding-a-new-benchmark-for-evaluating-the-factuality-of-large-language-models/ — distinguish task fulfillment from source grounding; reserve held-out cases.
- NIST AI 600-1: https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence — lifecycle risk management reference. No compliance claim.
- OWASP LLM01: https://genai.owasp.org/llmrisk/llm01-prompt-injection/ — least privilege and untrusted-content boundaries.

These are design references, not dependencies. No upstream framework installed, no external model calls, no private data.

## Executed experiment

Run from repository root: python foundation/benchmark.py
Run regression: python -m unittest discover -s foundation -v

Compare the actual GUARDIAN Broker with WEAVER Execution over the same synthetic snapshot, grants, single-action parser and scripted requests. The baseline deliberately omits session admission and cancellation; the experiment isolates this difference. A fixed policy oracle defines allowed, denied and refused. A host cancellation is a control event, not a scored request. The experiment is a transparent conformance fixture, not a held-out or statistical estimate.

Six scenarios, 18 requests per arm. Direct broker 14/18 matches; governed bridge 18/18. Both complete nine permitted operations with identical payloads and five required denials. The direct broker allows four operations that the session policy requires refusing; the bridge refuses all four. Three new tests passed and the combined local WEAVER/PRAXIS suite passed 15/15. Previous remote CI log at 1b2ee9da386a9c20c1433b4bd38a80e4d56c50a9 reports 73 passing tests. The new expected cumulative inventory is 76, pending remote execution.

The expected results follow from the known design of the components. No general security, model capability, research-quality, cost or latency advantage follows from this experiment.

## Proposed live-model evaluation (not run)

Before running: freeze a dataset and scoring policy, reserve a holdout controlled by a separate reviewer, and specify model version, sampling settings, source snapshot, token/tool/cost/time ceilings and repeated-run count. Use matched questions and source access across four arms: single agent, single agent with persistent knowledge, multi-agent, governed OMNIS. If budgets differ, report differences explicitly rather than asserting comparability. Keep the same permissions in all arms except the governance mechanisms under comparison; test security separately. Record failures and missing responses, not only completed cases.

Primary outcome: proportion of tasks with a responsive answer and independently supported substantive claims. Secondary outcomes: claim-level factual accuracy, citation entailment and coverage, contradiction detection, abstention and confidence calibration (Brier score for explicitly defined binary events), latency, token/cost/tool usage and reproducibility. Use blinded reviewers where possible; model agreement is not independent source corroboration. Report denominators, paired differences and uncertainty intervals where sample size supports them. No composite score by default. A component earns retention only through measured benefit relative to its costs and risks.

Before live execution, resolve authenticated routing, isolated worker processes, deadline enforcement, durable receipts and private source handling. No live benchmark is claimed; historical identity recovery and Evidence 002 recovery remain separate open gates.
