"""Verify supplied CARTOGRAPH archives without extracting or modifying them."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(root):
    names = ["OMNIS_MYTHOS_EXPEDITION_004_PRIMORDIAL_ARCHITECTURE.zip",
             "OMNIS_CONVERGENCE_001_THE_GREAT_SYNTHESIS.zip",
             "OMNIS_MYTHOS_EXPEDITION_005.zip"]
    expected = ["57a5cb1b92eb27b9688da008948991715283cd1bd37af4b3a3a62f37929914ac",
                "9ae34c405bd872eba342693879c782d1f7a8cef24d2a80b5dc21c03d78bfd952",
                "cae9c15720cc168e093f96b42ace105c3b9479f5feb484710918c84c49038465"]
    raw = [(root / n).read_bytes() for n in names]
    if [digest(b) for b in raw] != expected:
        raise ValueError("archive digest mismatch")
    with ZipFile(BytesIO(raw[0])) as a, ZipFile(BytesIO(raw[1])) as b, ZipFile(BytesIO(raw[2])) as c:
        counts = []
        for z, manifest in [(a, "RESEARCH_MANIFEST.json"), (b, "CONVERGENCE_MANIFEST.json"), (c, "MANIFEST.json")]:
            if z.testzip() is not None or len(z.namelist()) != len(set(z.namelist())):
                raise ValueError("invalid ZIP members")
            path, = [n for n in z.namelist() if n.rsplit("/", 1)[-1] == manifest]
            prefix = path[:-len(manifest)]
            m = json.loads(z.read(path))
            files = m["files"]
            entries = [{"path": k, "sha256": v} for k,v in files.items()] if isinstance(files, dict) else files
            for e in entries:
                name = prefix + (e.get("path") or e["name"])
                data = z.read(name)
                if digest(data) != e["sha256"] or ("bytes" in e and len(data) != e["bytes"]):
                    raise ValueError("member mismatch: " + name)
            counts.append(len(entries))
        for n in a.namelist():
            if not n.endswith("/") and a.read(n) != b.read("original_expedition_004/" + n.rsplit("/", 1)[-1]):
                raise ValueError("original member mismatch: " + n)
        if c.read("provenance/" + names[1]) != raw[1]:
            raise ValueError("nested convergence mismatch")
    return counts

if __name__ == "__main__":
    print("Manifest checks:", verify(Path(sys.argv[1])))
