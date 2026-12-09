# INTEGRATION DEPENDENCY MAP

The open pull requests relative to `foundation/build-001` @ `61879b9`, as at 2026-12-09.

## Ancestry

```
main ── (PR #1: foundation/build-001 → main, open)
          │
          61879b9  foundation/build-001
          ├── 0cd4314                    PR #9  PRAXIS Phase 0
          ├── ff0914b                    PR #10 SENTINEL 001
          ├── dc4355c                    PR #11 CHRONICLE 001
          └── f3e5375                    PR #12 WEAVER Oracle 001
                └── 1149b59              PR #13 WEAVER Oracle 002 (stacked on #12)
```

Every branch is 0 commits behind the base, so none needs rebasing or a base merge.

## File ownership (diff against `61879b9`)

| PR | Files changed | Shared with another PR |
|---|---|---|
| #9 | `praxis.py`, `praxis_live.py` (new), `test_praxis.py`, `test_praxis_live.py` (new), `PRAXIS_002_PHASE0.md` (new), `PRAXIS_002_LIVE_PROPOSAL.md` | none |
| #10 | `sentinel.py`, `test_sentinel.py`, `SENTINEL_001.md` (all new) | none |
| #11 | `chronicle.py`, `test_chronicle.py`, `CHRONICLE_001.md` (new); `ledger_v2.py`, `omnis.py` (modified) | none |
| #12 | `containment.py`, `containment_oracle.py` (new), `isolation_status.py`, `test_containment.py`, `test_containment_oracle.py` (new), `WEAVER_ORACLE_001.md` (new) | all are contained in #13 |
| #13 | everything in #12, plus `acceptance_gate.py`, `test_acceptance_gate.py`, `WEAVER_ORACLE_002.md` (new) and further `isolation_status.py` changes | superset of #12 |

## Interfaces crossing PR boundaries

| Interface | Producer | Consumer | Compatibility |
|---|---|---|---|
| `strict_json.load_exact` | base | #10 `sentinel.py` | unchanged by any PR, so compatible (TESTED by the integrated suite) |
| `ledger_v2`, `omnis` schema and guards | #11 | base tests (`test_omnis`, `test_ledger_v2`, `test_reaudit`) | passes integrated (TESTED) |
| `ScopeBackend` contained event: `baseline_usage` | #12 | `containment_oracle.assess`, `test_containment` | additive field. Scope tests are not executable in this container (no cgroup v2); see the qualification report. |
| `isolation_status` exit semantics | #12, #13 | both workflows | #13 replaces "skipped" with PASS/FAIL/INCONCLUSIVE groups. The exit code changes only under `--require`: unresolved groups make it nonzero, which is equivalent to the old skip rule. CI on the integrated head is required to confirm. |
| `praxis.CODE_FILES` digest | #9 | PRAXIS manifests | covers only the PRAXIS, execution, governor and research modules, so the other PRs don't change it (TESTED: digest `1c012cae…` unchanged at `80b453c`) |

## Recommended merge order (when the founder authorizes merges)

#9, #10 and #11 are independent and can go in any order. Then #12, then #13, or #13 alone, since it contains #12. A textual merge of all five produces no conflicts (TESTED on `ccr-77f80940-w53vza`). Do not merge #13 until its own CI, or CI on the integration candidate, has run the scope tests.
