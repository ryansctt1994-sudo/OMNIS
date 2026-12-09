"""TASK 007: custody manifest for foundation/integration_001/evidence/.

    python3 evidence_manifest.py build   > ../TEST_EVIDENCE_MANIFEST.json   # hash every evidence file
    python3 evidence_manifest.py verify  ../TEST_EVIDENCE_MANIFEST.json     # local files still match
    python3 evidence_manifest.py refetch ../TEST_EVIDENCE_MANIFEST.json     # CI logs match GitHub's copies

What this establishes, and what it does not:
- build/verify: the retained files have not changed since the manifest was committed. The
  manifest lives in the same repository as the files and was written by the same agent, so
  this detects accidental change only. Anyone able to edit both can rewrite both.
- refetch: each retained CI job log is compared with the copy GitHub serves for that job id
  now (read-only, `gh api .../actions/jobs/<id>/logs`). That is a second, separately
  administered source, but only while GitHub retains the logs, and it trusts GitHub.
  Non-CI evidence (local runs, mutation and fuzz outputs) has no second source: it is
  reproducible by re-running its script, which is how it should be checked.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / 'evidence'
REPO = 'ryansctt1994-sudo/OMNIS'
JOB = re.compile(r'^ci-job-(\d+)-')
SCRIPTS = {
    'task004-': 'integration_001/task004_mutations.py or wx_cjson_conformance.py',
    'task006-': 'integration_001/task006_mutations.py',
    'task007-mutations': 'integration_001/task007_mutations.py',
    'task007-fuzz': 'integration_001/task007_fuzz.py',
    'task010-': 'integration_001/task010_verification_audit.py',
}


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def build():
    entries = []
    for path in sorted(EVIDENCE.iterdir()):
        raw = path.read_bytes()
        entry = {'file': f'integration_001/evidence/{path.name}', 'sha256': sha256(raw), 'bytes': len(raw)}
        job = JOB.match(path.name)
        if job:
            entry['second_source'] = f'GitHub Actions job {job.group(1)} log ({REPO})'
            entry['excerpt'] = 'excerpt' in path.name
        else:
            entry['second_source'] = None
            entry['reproduce_with'] = next((v for k, v in SCRIPTS.items() if path.name.startswith(k)), None)
        entries.append(entry)
    return {'manifest': 'omnis-test-evidence-manifest-v1',
            'scope': 'foundation/integration_001/evidence/',
            'custody': ('Same repository and same author as the files: detects accidental change only. '
                        'CI logs have a second source (GitHub) while retained; see evidence_manifest.py.'),
            'files': entries}


def load(path):
    return json.loads(Path(path).read_text())


def verify(manifest):
    problems = []
    listed = {e['file'] for e in manifest['files']}
    for e in manifest['files']:
        p = HERE.parent / e['file']
        if not p.exists():
            problems.append(f"missing: {e['file']}")
        elif sha256(p.read_bytes()) != e['sha256']:
            problems.append(f"changed: {e['file']}")
    for p in EVIDENCE.iterdir():
        if f'integration_001/evidence/{p.name}' not in listed:
            problems.append(f'unlisted: {p.name}')
    return problems


def excerpt_mismatches(local, remote):
    """Lines of an excerpt not found in the full log. A line 'N:text' (grep -n style) must equal
    remote line N exactly; any other non-blank line must occur verbatim somewhere in the log."""
    lines = remote.splitlines()
    present = set(lines)
    bad = []
    for line in local.splitlines():
        numbered = re.match(r'^(\d+):(.*)$', line)
        if numbered:
            n = int(numbered.group(1))
            if not (0 < n <= len(lines) and lines[n - 1] == numbered.group(2)):
                bad.append(line)
        elif line.strip() and line not in present:
            bad.append(line)
    return bad


def refetch(manifest):
    rows = []
    for e in manifest['files']:
        job = JOB.match(Path(e['file']).name)
        if not job:
            continue
        proc = subprocess.run(['gh', 'api', f'repos/{REPO}/actions/jobs/{job.group(1)}/logs'],
                              capture_output=True)
        if proc.returncode:
            rows.append((e['file'], 'UNAVAILABLE', proc.stderr.decode(errors='replace').strip()[:120]))
            continue
        remote = proc.stdout
        if sha256(remote) == e['sha256']:
            rows.append((e['file'], 'IDENTICAL', ''))
        elif e.get('excerpt'):
            bad = excerpt_mismatches((HERE.parent / e['file']).read_text(errors='replace'),
                                     remote.decode(errors='replace'))
            rows.append((e['file'], 'EXCERPT_NOT_FOUND' if bad else 'EXCERPT_CONTAINED',
                         f'{len(bad)} lines not in the remote log' if bad else ''))
        else:
            rows.append((e['file'], 'DIFFERENT', f'remote sha256 {sha256(remote)}'))
    return rows


def main(argv):
    if argv[:1] == ['build']:
        print(json.dumps(build(), indent=2))
        return 0
    if len(argv) == 2 and argv[0] == 'verify':
        problems = verify(load(argv[1]))
        print('\n'.join(problems) or 'all listed evidence files match; none unlisted')
        return 1 if problems else 0
    if len(argv) == 2 and argv[0] == 'refetch':
        rows = refetch(load(argv[1]))
        for row in rows:
            print('\t'.join(row))
        return 0 if all(r[1] in ('IDENTICAL', 'EXCERPT_CONTAINED') for r in rows) else 1
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
