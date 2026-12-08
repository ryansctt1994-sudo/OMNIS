# Reference host: configuration, evidence and second-host validation

This document records the exact configuration of the reference host on which WEAVER 004C combined containment was validated. It preserves that evidence and explains how an operator can repeat the validation on a second compatible Linux host. No other host has been provisioned, and no other host security policy has been changed.

## 1. The validated host (run 48153681643, commit `e422e42`)

| Item | Value |
|---|---|
| Host | GitHub-hosted disposable VM, image `ubuntu-24.04` (version 20261129.29.1), Azure, destroyed after the job |
| Kernel | 7.0.0-1020-azure |
| systemd | 255.4, with a running user manager for the runner user |
| bubblewrap | 0.9.0 (Ubuntu package) |
| Python | 3.13 (`actions/setup-python`) |
| Test user | uid 1001, unprivileged. Every test ran as this user. |
| cgroups | v2 unified hierarchy. `pids`, `memory` and `cpu` are delegated to `user@1001.service`, and `memory.swap.max` is present. |
| Workflow | `.github/workflows/reference-host.yml` |

### The only security change: a scoped AppArmor exception

Ubuntu 24.04 sets `kernel.apparmor_restrict_unprivileged_userns = 1`, which stops unprivileged processes from creating user namespaces unless an AppArmor profile allows it. The operator step loaded one profile (`reference-host/omnis-bwrap.apparmor`):

```
abi <abi/4.0>,
include <tunables/global>

profile omnis-bwrap /usr/bin/bwrap flags=(unconfined) {
  userns,
}
```

It was installed with `sudo install -m 0644 … /etc/apparmor.d/omnis-bwrap`, followed by `sudo apparmor_parser -r /etc/apparmor.d/omnis-bwrap`.

What this does and does not change:
- It lets `/usr/bin/bwrap`, and no other executable, create user namespaces.
- `kernel.apparmor_restrict_unprivileged_userns` read 1 before and after the step. The system-wide restriction stayed on.
- An unconfined `unshare --user --map-root-user` was still refused after the step. The job log records this.
- No sysctl, kernel parameter, systemd setting or other profile was changed.
- The host was discarded at the end of the job.

Granting `userns` to bwrap carries risk. It exposes the kernel's user-namespace attack surface to any user who can run bwrap. The exception is acceptable on a dedicated, disposable test host. It is an operator decision for any longer-lived host.

### Result

- `check.sh` failed only the bubblewrap requirement before the step and passed everything after it.
- The full suite at that commit ran 142 tests, all passing, with 0 skipped.
- `isolation_status.py --require` exited 0:
  - namespace isolation 14/14;
  - aggregate containment 19/19;
  - combined containment 1/1.

### Preserved evidence

| File | SHA-256 |
|---|---|
| `reference-host/evidence/run-48153681643/job.log` | `7f3a6295fb08cbdfdad4d83d1afd81a2f643cbeba689b0ad24513d62cf0f7794` |

The job log is the complete GitHub Actions log for job 147787205484, fetched through the API. GitHub masks its secrets (`***`). The log includes:
- the AppArmor step and the sysctl readings;
- both `check.sh` runs;
- the full `isolation_eval.py` capability report (it was written with `tee`, so the log has it verbatim);
- the verbose test output;
- the `isolation_status.py` table.

The capability report was also uploaded as artifact 16209974997, which GitHub keeps until 2027-03-08. That artifact zip was **not** copied into the repository, because its storage host is blocked from the development container. The authoritative copy of the report is therefore the one in the committed job log.

## 2. Validating on a second compatible Linux host

Purpose: show that combined containment holds on a different distribution, kernel or hypervisor, outside GitHub's runners. This step needs founder authorization. The host must be dedicated to testing and must not be a shared or production machine. The operator, not an automated agent, makes every host change below.

### Candidate hosts

These are expected to meet the specification in `WEAVER_004.md` (reference-host specification):
- **Fedora 39 or later.** It has systemd ≥ 253 and no AppArmor userns restriction by default.
- **Debian 12 with systemd from bookworm-backports.** It has no AppArmor userns restriction by default.
- **Ubuntu 24.04 on non-GitHub hardware or a different hypervisor.** It uses the same operator profile as above.

### Steps

1. **Provision.** Run a dedicated VM or machine and create a non-root test user with a login session (or the operator's `loginctl enable-linger <user>`). Record the distribution, kernel, systemd version, bubblewrap version and hypervisor.
2. **Install.** Install bubblewrap from the distribution, CPython 3.13 and the repository at the commit under test. Optionally install `foundation/requirements-evidence.txt` for the evidence suite.
3. **Check before configuring.** As the test user, run `sh foundation/reference-host/check.sh` and keep the output.
4. **Operator configuration (only what `check.sh` reports as missing, each change recorded):**
   - *cpu not delegated:* add a `user@.service` drop-in with `Delegate=cpu cpuset io memory pids`, then run `systemctl daemon-reload` and log in again.
   - *bubblewrap refused on an AppArmor-restricted host:* load `reference-host/omnis-bwrap.apparmor` exactly as above. Check that `sysctl kernel.apparmor_restrict_unprivileged_userns` is unchanged and that `unshare --user --map-root-user true` is still refused.
   - Do not disable the userns restriction globally. Do not set `kernel.unprivileged_userns_clone`, run tests as root or use setuid bwrap. If a requirement cannot be met without one of those, stop and report the host as not compatible.
5. **Check after configuring.** `check.sh` must pass every line.
6. **Validate.** As the test user, from the repository root:
   ```
   python3 foundation/isolation_eval.py > capability.json
   python3 -m unittest discover -s foundation -v 2>&1 | tee suite.log
   python3 foundation/isolation_status.py --require | tee status.md
   ```
   The validation passes only if `isolation_status.py --require` exits 0, with `Validated on this host: yes` for namespace isolation, aggregate containment and combined containment. Skipped acceptance tests count as not validated.
7. **Keep the evidence.** Keep the following with their SHA-256 digests and the commit hash:
   - both `check.sh` outputs;
   - `capability.json`;
   - `suite.log`;
   - `status.md`;
   - the list of operator changes.
   Add them under `reference-host/evidence/<host-label>/`.
8. **Revert.** Remove the profile (`sudo apparmor_parser -R /etc/apparmor.d/omnis-bwrap`, then delete the file) and the drop-in, or destroy the host.

### What a second-host result would and would not show

It would show that the containment tests pass on a second platform. It would not establish:
- resistance to adversarial code;
- protection against side channels;
- correct behaviour on kernels that were not tested;
- authority to run untrusted or model-generated programs.

That last one is a separate founder decision.
