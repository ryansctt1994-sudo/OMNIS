# REPOSITORY AUDIT 001

Mandate: OMNIS Engineering Consolidation and Assurance Mandate 001, TASK 001. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD.
Audited on 2026-12-09. The working tree was the integration candidate `80b453c540d7292e10c89918bbaacfae482b6dfe` on branch `ccr-77f80940-w53vza`. Labels used throughout: TESTED, MODELED, REPORTED, PROPOSED, BLOCKED, INCONCLUSIVE.

## 1. Repository baseline

| Item | Finding | Label |
|---|---|---|
| Default branch | `main`. Its contents are only `LICENSE` (MIT, © 2026 ryansctt1994-sudo) and a one-line `README.md`. Everything else lives on `foundation/build-001`. | TESTED (`git ls-tree`) |
| Development line | `foundation/build-001` @ `61879b9`. It is the head of PR #1 (→ `main`), which is open, draft and unmerged. | TESTED (GitHub API) |
| Tracked files | 97 at `80b453c`, all under `foundation/`, `.github/`, `LICENSE`, `README.md` and `.gitignore`. | TESTED |
| Language and runtime | Python. CI pins 3.13; local runs here used 3.13.18. The foundation README says "Python 3.10+", but nothing tests 3.10–3.12. | TESTED (CI files) / claim UNVERIFIED |
| Workflows | `foundation.yml` (regression, default runner, push and PR) and `reference-host.yml` (PR only; loads a bwrap-only AppArmor profile on a disposable runner). Both trigger on `main` and `foundation/**`. | TESTED (file inspection) |

## 2. Branches

| Remote branch | Head | State |
|---|---|---|
| `foundation/build-001` | `61879b9` | Development line (PR #1) |
| `claude/praxis-phase0-adapter` | `0cd4314` | Open, PR #9 |
| `chatgpt/sentinel-001` | `ff0914b` | Open, PR #10 |
| `chatgpt/chronicle-001` | `dc4355c` | Open, PR #11 |
| `chatgpt/weaver-oracle-001` | `f3e5375` | Open, PR #12 |
| `chatgpt/weaver-oracle-002` | `1149b59` | Open, PR #13. Stacked on PR #12, so it contains `f3e5375`. |
| `claude/independent-engineering-001`, `claude/weaver-004`, `claude/weaver-004b-isolation`, `claude/weaver-004c-resource-containment`, `claude/weaver-004c-reference-host`, `claude/praxis-002-evaluation`, `claude/praxis-002-closeout` | various | Merged through PRs #2–#8. They are stale and kept, not deleted. |
| `ccr-77f80940-w53vza` | `80b453c` (+ this audit) | **Integration candidate (TASK 002)** |

Overlap between branches: every open PR forks from the same base, `61879b9`. Their file sets don't intersect, except that #13 is a superset of #12. Details are in INTEGRATION_DEPENDENCY_MAP.md.

## 3. Pull requests and the exact revision behind each result

Every CI result below comes from check runs fetched for the exact head SHA named.

| PR | Head | Regression (default runner) | Reference host | Label |
|---|---|---|---|---|
| #1 build-001 → main | `61879b9` | success (job 147816234853) | success (job 147816234968) | TESTED (CI) |
| #9 PRAXIS Phase 0 | `0cd4314` | success: 230 run, 10 skipped (job 147824242190) | success: 0 skipped, combined 1/1 (job 147824241446) | TESTED (CI) |
| #10 SENTINEL 001 | `ff0914b` | **failure** (job 147837038237); see §5.1 | success (job 147837038112) | TESTED (CI) |
| #11 CHRONICLE 001 | `dc4355c` | success (job 147856339618) | success (job 147856341068) | TESTED (CI) |
| #12 Oracle 001 | `f3e5375` | success (job 147861909523) | success (job 147861909602) | TESTED (CI) |
| #13 Oracle 002 | `1149b59` | **no run exists** | **no run exists** | BLOCKED; see §5.2 |

## 4. Dependencies, licences and attribution

| Item | Finding | Label |
|---|---|---|
| Third-party imports | Only `pydantic`, imported by `evidence.py` and pinned as `pydantic==2.13.5` in `requirements-evidence.txt`. Every other import is standard library or local (found by AST scan of `foundation/*.py`). | TESTED |
| Installed licences | pydantic 2.13.5 MIT; pydantic-core 2.46.5 MIT; annotated-types 0.8.0 MIT; typing-inspection 0.4.4 MIT; typing-extensions 4.16.0 PSF-2.0. Taken from package metadata, and compatible with the repository's MIT licence. | TESTED (metadata) |
| Transitive pins | Only pydantic is pinned; its dependencies float. There are no hashes and no lock file. | TESTED. Recommend hash-pinned requirements; PROPOSED. |
| System tools | bubblewrap is installed from apt in CI and is unversioned in the workflow; WEAVER_004 records 0.9.0. systemd-run and systemctl are taken from the host. | TESTED (workflow inspection) |
| Upstream attribution | WEAVER_001 cites Google Gemini DemoLab Deep Research (Apache-2.0, a specific blob). SENTINEL_001 cites the CyberStrike README as a design reference. PRAXIS_001 and BUILD_004A cite literature. No upstream code is vendored. | TESTED (grep) / REPORTED (documents' own statements) |

## 5. Defects and anomalies

### 5.1 SENTINEL CI failure (#10) shows a containment-test liveness stall: INCONCLUSIVE on root cause and on independence

- In job 147837038237, `test_containment.ScopeTests.test_aggregate_memory_enforced_across_descendants` **passed at 21:40:19 during `unittest discover` and failed at 21:41:32 when `isolation_status.py` ran it again**, in the same job on the same commit. The failure was `'deadline_exceeded' != 'finished'` on the over-limit case (4 × 48 MiB against a 64 MiB aggregate). An excerpt is in `integration_001/evidence/`.
- SENTINEL (`ff0914b`) touches only `SENTINEL_001.md`, `sentinel.py` and `test_sentinel.py`, none of which is containment code.
- The test's own comment on the base records this failure mode: near the limit, without swap, reclaiming file pages can stall the worker tree for seconds. On the base, the test therefore conflates enforcement with liveness and turns a stall into a FAIL.
- Oracle 001 (#12) addresses the classification. It separates liveness from enforcement, so a deadline becomes `inconclusive` rather than a vacuous pass. It also adds a below-limit control. Its acceptance assertion still requires `passed`, so a stall would still turn the job red, now labelled inconclusive.
- Root cause of the stall itself: **not established** (INCONCLUSIVE). This belongs to TASK 003.
- **Correction (Oracle 003 review).** The evidence above shows that the failing test is containment code, that SENTINEL changes no containment code, and that the same test passed earlier in the same job. It does **not** prove complete causal independence from SENTINEL's other changes, for example through load or timing in the same job. The attribution is therefore stated as *likely*, not established.

### 5.2 Oracle 002 (#13) has no CI runs: BLOCKED

`actions/runs?head_sha=1149b59…` returns 0 runs, and so does `?branch=chatgpt/weaver-oracle-002`. Both workflows' triggers should match a pull request into `foundation/build-001` that touches `foundation/**`. The API gives no reason, so the cause is unknown. Oracle 002's own record says "no full suite executed locally" and "integrated report and real scopes await CI". Its scope-level behaviour has therefore never been executed by anyone. Section 4 of INTEGRATED_QUALIFICATION_REPORT.md supplies the first runs, through the integration candidate's PR.

### 5.3 Minor findings: TESTED

1. **Stale `foundation/README.md`.** It describes Build 001 only. It says "No API keys, hosted services, or network access are required", which no longer covers the gated live path in `praxis_live.py`. It doesn't mention the optional pydantic dependency, WEAVER, PRAXIS, CHRONICLE or SENTINEL, and it has no document index.
2. **Unreferenced records.** No other document links to 18 of the `foundation/*.md` records, including all BUILD_*, EVIDENCE_001/005/006, WEAVER_001–003, CHRONICLE_001, SENTINEL_001, WEAVER_ORACLE_001/002 and adapters.md. There is no index or ledger of increments.
3. **Name collision.** The README's "Chronicle", the append-only revision history, is a concept; CHRONICLE_001 adds a module, `chronicle.py`. Separately, the repository name OMNIS collides with the OMNIS mythological research programme. That is recorded here only; renaming needs the founder's approval (TASK 016).
4. **Unclosed SQLite connection.** Running the suite emits 2 `ResourceWarning: unclosed database` from `consistency.py:33`. Tests still pass.
5. **Abstract interface stubs.** The only `NotImplementedError` in production code is the `Adapter` base class in `praxis.py` (lines 253 and 256), which is intended. No TODO or FIXME markers were found.
6. **Point-in-time test counts.** Historical test counts in the BUILD, EVIDENCE and WEAVER records are dated observations, not current claims. Readers should not treat them as current totals.
7. **Committed `__pycache__`.** None is tracked (`.gitignore` covers it).

## 6. Source projects named in the mandate

The accessible repositories under the founder's account were located for later tasks (via `list_repos`). They have **not been inspected** in this audit.

| Mandate name | Repository located | Label |
|---|---|---|
| Weaver_Os | `ryansctt1994-sudo/Weaver_Os` | located, not inspected |
| Cathedral | `cathedral-verified`, `Weaver--Cathedral-` | located, not inspected |
| Lumen | `Lumen` (fork), `Lumen-Nexus`, `Lumen-Elpis` | located, not inspected |
| Assurance Lab | `Assurance-Lab` | located, not inspected |
| IntrospectionTwin | `introspection-twin` | located, not inspected |
| Alpha–Omega | `Alpha-OmegaLeanTeam` | located, not inspected |
| Symmind, Cortex, NexusGate, Quillan | `Symmind-Protocol`, `Cortex`, `NexusGate`, `Quillan-v4.2-repo`, `Quillan-`, `quillan.cpp` | located, not inspected |
| Weaver Nexus | possibly `Labyrinth-OS-Core-T81_WeaverNexus` (fork) | match unconfirmed |
| Choir, GIE, Decision Memory | **no repository with these names found** | BLOCKED. Founder to supply the location. |
| December 6 GIE Master Overview, Current State R001, R15-R2 Overview, Grand Convergence v21.1 Draft, Lumen Adversarial Validation, Proof-to-Runtime Research, Open Blockers | **not provided to this session** | BLOCKED. Founder to supply them. Their content is not reconstructed. |

## 7. Commands executed

```
git fetch --all --prune; git branch -r; git log/merge-base/diff --stat per branch
gh api repos/ryansctt1994-sudo/OMNIS/pulls?state=all
gh api repos/.../commits/<sha>/check-runs           (each PR head)
gh api repos/.../actions/runs?head_sha=…|branch=…   (Oracle 002)
gh api repos/.../actions/jobs/147837038237/logs     (SENTINEL failure)
python3 AST import scan; importlib.metadata licence read
python3 -m unittest discover -s foundation -v       (integrated tree, §INTEGRATED report)
python3 foundation/isolation_status.py              (integrated tree)
```

## 8. Recommended next actions

1. TASK 003: root-cause the over-limit liveness stall (§5.1) using Oracle 001's evidence lines, and obtain CI on Oracle 002's code (§5.2).
2. The founder supplies the documents and the Choir, GIE and Decision Memory locations listed in §6.
3. Small documentation fixes, behind review: refresh `foundation/README.md` and add an increment index.
