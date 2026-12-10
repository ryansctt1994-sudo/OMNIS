"""Conservative bibliographic dependency review of the Expedition 005 payload.

Work groups describe recorded bibliographic identity, not independent evidence.
No claim or relationship is promoted by this report.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from build_cartograph import payload

ROOT = Path(__file__).resolve().parents[1]
# Reviewed against the native edition locators; same work does not imply
# identical passages. Distinct work groups do not establish independence.
WORKS = {
    "EXP5-S001": "Tattvarthasutra via SEP Jaina Philosophy",
    "EXP5-S002": "Samyutta Nikaya 12.15, Bodhi translation",
    "EXP5-S003": "Laozi via SEP Chinese Metaphysics",
    "EXP5-S004": "Aristotle Metaphysics, Ross translation",
    "EXP5-S005": "Plotinus Enneads, MacKenna and Page translation",
    "EXP5-S006": "Plotinus Enneads, MacKenna and Page translation",
    "EXP5-S007": "Whitehead Process and Reality, 1960 printing",
    "EXP5-S008": "SEP Monism",
    "EXP5-S009": "SEP Metaphysical Grounding",
    "EXP5-S010": "SEP Process Philosophy",
}


def audit(data):
    sources = data["sources"]
    ids = [s["id"] for s in sources]
    if len(ids) != len(set(ids)) or set(ids) != set(WORKS):
        raise ValueError("source dependency review needs updated work mapping")
    groups = defaultdict(list)
    hosts = defaultdict(list)
    for source in sources:
        sid = source["id"]
        url = urlsplit(source["url"])
        if url.scheme not in ("https", "http") or not url.hostname or url.username or url.password:
            raise ValueError("invalid source URL: " + sid)
        groups[WORKS[sid]].append(sid)
        hosts[url.hostname].append(sid)
    edges = []
    for edge in data["edges"]:
        refs = edge["sources"]
        native = []
        for ref in refs:
            prefix, sep, sid = ref.partition(":")
            if prefix != "cartograph" or not sep or sid not in WORKS:
                raise ValueError("unresolved source dependency: " + ref)
            native.append(sid)
        if len(native) != len(set(native)):
            raise ValueError("duplicate dependency citation")
        works = sorted({WORKS[sid] for sid in native})
        edges.append(dict(a=edge["a"], b=edge["b"], kind=edge["kind"],
                          citations=sorted(native), work_groups=works,
                          shares_recorded_work=len(works) < len(native),
                          independence_status="unassessed"))
    return dict(status="bibliographic review only; independence unassessed",
                citation_count=len(ids), recorded_work_count=len(groups),
                work_groups={k: sorted(v) for k, v in sorted(groups.items())},
                host_groups={k: sorted(v) for k, v in sorted(hosts.items())},
                source_review={sid: "unassessed" for sid in sorted(ids)},
                relationships=edges)


def render(root):
    return json.dumps(audit(payload(root)), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    target = ROOT / "kb/sources/cartograph_exp5_dependencies.json"
    content = render(ROOT).encode("utf-8")
    if args.check:
        if not target.exists() or target.read_bytes() != content:
            raise SystemExit("stale source dependency report")
        print("Source dependency report is current")
    else:
        target.write_bytes(content)
        print("Generated source dependency report")


if __name__ == "__main__":
    main()
