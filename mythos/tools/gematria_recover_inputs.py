"""Rebuild the GEMATRIA_002 inputs from their pinned upstream commits and verify every SHA-256.

Usage: python3 -I tools/gematria_recover_inputs.py <out_dir>
Stdlib only. Fetches raw files from GitHub at the exact commits in
research/gematria/GEMATRIA_002/inputs_lock.json; exits non-zero on any mismatch.
SDBH is CC BY-SA 4.0 (United Bible Societies): keep its LICENSE.md beside it.
"""
import hashlib, json, os, sys, urllib.request

LOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research", "gematria", "GEMATRIA_002", "inputs_lock.json")


def main(out):
    lock = json.load(open(LOCK, encoding="utf-8"))
    bad = n = 0
    for src in lock["sources"]:
        owner_repo = src["repository"].split("github.com/", 1)[1]
        for path, want in src["files"].items():
            url = f"https://raw.githubusercontent.com/{owner_repo}/{src['commit']}/{path}"
            dest = os.path.join(out, src["dest"], os.path.basename(path) if src["dest"] != "sdbh" else path.replace("/", "_"))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            data = urllib.request.urlopen(url, timeout=120).read()
            got = hashlib.sha256(data).hexdigest()
            n += 1
            if got != want:
                bad += 1
                print("MISMATCH", path, got)
                continue
            with open(dest, "wb") as f:
                f.write(data)
    print(f"{n} files, {bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
