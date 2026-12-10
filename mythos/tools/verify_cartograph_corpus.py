"""Verify native CARTOGRAPH text and binary custody after full corpus import."""
from pathlib import Path
from zipfile import ZipFile
import sys
from verify_cartograph_archives import verify


def verify_corpus(root):
    archives = root / "archives"
    counts = verify(archives)
    pairs = [
        ("OMNIS_CONVERGENCE_001_THE_GREAT_SYNTHESIS.zip", "convergence-001"),
        ("OMNIS_MYTHOS_EXPEDITION_005.zip", "expedition-005"),
    ]
    total = 0
    for archive, folder in pairs:
        target = root / folder
        with ZipFile(archives / archive) as z:
            members = {n for n in z.namelist() if not n.endswith("/")}
            if folder == "expedition-005":
                members.remove("provenance/OMNIS_CONVERGENCE_001_THE_GREAT_SYNTHESIS.zip")
            actual = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
            if actual != members:
                raise ValueError(f"{folder}: missing {members - actual}; unexpected {actual - members}")
            for n in sorted(members):
                p = target / n
                if p.is_symlink() or p.read_bytes() != z.read(n):
                    raise ValueError(f"native member mismatch: {folder}/{n}")
            total += len(members)
    return counts, total


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "research/cartograph"
    counts, total = verify_corpus(root)
    print(f"Manifest checks: {counts}; native documents verified: {total}")
