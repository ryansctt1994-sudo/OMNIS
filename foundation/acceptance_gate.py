"""Diagnostic availability and explicit acceptance verdicts; no enforcement authority."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def scope_availability(root='/sys/fs/cgroup'):
    """Probe only prerequisites; 'present' does not validate delegated controls."""
    if not sys.platform.startswith('linux'):
        return {'state': 'absent', 'reason': 'linux_required'}
    if any(shutil.which(tool) is None for tool in ('systemd-run', 'systemctl')):
        return {'state': 'absent', 'reason': 'systemd_tools_missing'}
    if not Path(root, 'cgroup.controllers').is_file():
        return {'state': 'absent', 'reason': 'cgroup_v2_unavailable'}
    runtime = os.environ.get('XDG_RUNTIME_DIR') or f'/run/user/{os.getuid()}'
    env = {'XDG_RUNTIME_DIR': runtime,
           'DBUS_SESSION_BUS_ADDRESS': os.environ.get('DBUS_SESSION_BUS_ADDRESS') or f'unix:path={runtime}/bus'}
    try:
        result = subprocess.run(['systemctl', '--user', 'show-environment'], env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return {'state': 'unknown', 'reason': 'user_manager_probe_error'}
    if result.returncode != 0:
        return {'state': 'bus_unreachable', 'reason': 'user_manager_probe_nonzero'}
    return {'state': 'present', 'reason': 'user_manager_reachable_not_validated'}


def verdict(passed, failed, inconclusive):
    """A gate passes only when at least one case passed and no case is unresolved."""
    if any(type(n) is not int or n < 0 for n in (passed, failed, inconclusive)):
        raise ValueError('invalid acceptance counts')
    if failed:
        return 'FAIL'
    if inconclusive or not passed:
        return 'INCONCLUSIVE'
    return 'PASS'
