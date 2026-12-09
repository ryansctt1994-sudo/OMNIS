"""Diagnostic availability and explicit acceptance verdicts; no enforcement authority."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from containment_oracle import Inconclusive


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



class AcceptanceResult(unittest.TextTestResult):
    """Keeps tests that raised containment_oracle.Inconclusive apart from failures, by exception
    type (never by message text): they are INCONCLUSIVE, neither FAIL nor PASS."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.inconclusive = []

    def addFailure(self, test, err):
        if issubclass(err[0], Inconclusive):
            self.inconclusive.append((test, self._exc_info_to_string(err, test)))
        else:
            super().addFailure(test, err)

    def addSubTest(self, test, subtest, err):
        if err is not None and issubclass(err[0], Inconclusive):
            self.inconclusive.append((subtest, self._exc_info_to_string(err, test)))
        else:
            super().addSubTest(test, subtest, err)

    def wasSuccessful(self):
        return super().wasSuccessful() and not self.inconclusive
