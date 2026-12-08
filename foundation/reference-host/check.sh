#!/bin/sh
# Read-only reference-host capability checks (WEAVER_004.md, reference-host specification).
# Prints each requirement and whether it holds; exits 1 if any does not. Changes nothing.
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
uid=$(id -u)
user_cg=/sys/fs/cgroup/user.slice/user-$uid.slice/user@$uid.service
echo "kernel $(uname -r); $(systemd-run --version 2>/dev/null | head -1); $(bwrap --version 2>/dev/null)"
check "non-root user (uid $uid)" '[ "$uid" != 0 ]'
check "cgroup v2 unified hierarchy" '[ "$(stat -fc %T /sys/fs/cgroup)" = cgroup2fs ]'
check "systemd >= 253" '[ "$(systemd-run --version | head -1 | awk "{print \$2}")" -ge 253 ]'
check "systemd user manager reachable" 'systemctl --user show-environment'
check "pids delegated to user manager" 'grep -qw pids $user_cg/cgroup.controllers'
check "memory delegated to user manager" 'grep -qw memory $user_cg/cgroup.controllers'
check "cpu delegated to user manager" 'grep -qw cpu $user_cg/cgroup.controllers'
check "swap accounting (memory.swap.max)" '[ -f $user_cg/memory.swap.max ]'
check "bubblewrap creates namespaces unprivileged" 'bwrap --unshare-all --die-with-parent --ro-bind / / true'
exit $fail
