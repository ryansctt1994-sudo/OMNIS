# Process-mode policy 001: PROPOSED, not adopted, not implemented

Status: **PROPOSED**. This is a document only. No code, default or test changes with it. Adopting it needs Ryan's decision, and implementing it would be a separate, reviewed increment. Standing: CANDIDATE_UNRATIFIED · W0 · O0 · HOLD.

## 1. Current behaviour (TESTED, read from `runtime.py` and `containment.py` at this commit)

- `Host(..., isolation='process', containment='none')` is the **default**.
- Isolation modes are `process`, `bubblewrap` and `required` (`runtime.ISOLATION_MODES`). Containment modes are `none` and `required` (`containment.CONTAINMENT_MODES`).
- `bubblewrap` and `required` refuse to run if bwrap is missing or fails. `containment='required'` refuses if cgroup v2 or a systemd user scope is unavailable. Neither falls back to a weaker mode.
- In `process` mode the worker is an ordinary child with rlimits and a process group. It can read files and open sockets. A descendant that calls `setsid()` escapes the group kill. This is the tripwire test `test_known_exposure_new_session_escapes_group_kill`.

## 2. Proposed policy

| Mode | Permitted use |
|---|---|
| Plain process (`isolation='process'`, `containment='none'`) | Trusted synthetic fixtures only: workers written and reviewed in this repository, such as `synthetic_workers.py`. Never model-generated, user-supplied or otherwise untrusted code. |
| Bubblewrap (`isolation='bubblewrap'` or `'required'`) | Workloads that need namespace isolation (filesystem, network, PID) and have been qualified on the host in use. |
| Cgroup scope (`containment='required'`) | Workloads that need aggregate resource containment (memory, tasks, CPU), qualified on the host in use. |
| Combined (bubblewrap + scope) | The preferred candidate for any workload that is not a trusted fixture. |
| Required containment unavailable | Refuse execution. No fallback. |

**Neither bubblewrap nor a cgroup scope alone is a complete security sandbox.** Bubblewrap does not bound aggregate memory or task count. A scope does not isolate the filesystem, network or PID namespace. Even combined, they are not a qualified boundary against hostile code: kernel attack surface, seccomp, and side channels are out of scope. No mode in this repository is qualified for untrusted or model-generated code. That prohibition stays in force.

## 3. Options for enforcement (for decision; none implemented)

1. **Documentation only.** Keep the default. State the policy in WEAVER_004.md and the README. This is the cheapest option, and the weakest: nothing stops a caller.
2. **Explicit trust declaration.** Plain process mode requires a caller argument such as `trusted_fixture=True`. Without it, `Host` refuses. Plain process mode stays usable for tests, but has to be chosen on purpose. A caller-supplied flag is a declaration, not proof (Mandate: "Never accept caller-supplied verification flags as proof"), so the flag would be recorded in provenance and audited, not trusted.
3. **Change the default** to `isolation='required', containment='required'`. This is the safest option. It breaks every existing caller and every portable test on hosts without bwrap or cgroup v2, which would then need the explicit trust declaration from option 2.

**Recommendation:** option 2 now, with option 3 considered once a second qualified host exists. This is the founder's decision.

## 4. What adoption would need

- A decision record by Ryan.
- An implementation increment with a test that `Host` refuses process mode without the declaration, and provenance tests showing that the declaration is recorded.
- Updates to WEAVER_004.md and the README.
- CI on both workflows.
