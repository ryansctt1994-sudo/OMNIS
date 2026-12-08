"""Build 003: audit a local reconstructed registry without claiming source truth."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from ledger_v2 import LedgerV2, checked


def load_records(path):
    raw = Path(path).read_bytes()
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError('duplicate JSON key: ' + key)
            out[key] = value
        return out
    records = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(records, list):
        raise ValueError('expected JSON record list')
    return records, hashlib.sha256(raw).hexdigest()


def audit(records, first=1, last=195):
    if first < 1 or last < first:
        raise ValueError('invalid expected range')
    by_id = {}
    for original in records:
        r = checked(original)
        id = r['id']
        if id in by_id:
            raise ValueError('duplicate identifier in snapshot: ' + id)
        if r['revision'] != 1:
            raise ValueError('reconstruction snapshot requires revision 1: ' + id)
        sources = r.get('sources', [])
        if not isinstance(sources, list) or any(not isinstance(s, dict) or not any(isinstance(s.get(k), str) and s[k].strip() for k in ('citation','url','doi')) for s in sources):
            raise ValueError('malformed source anchors: ' + id)
        by_id[id] = r
    expected = {f'G{i:03d}' for i in range(first,last+1)}
    seeds = {id:r for id,r in by_id.items() if re.fullmatch(r'G[0-9]+',id)}
    coverage = {}
    for r in seeds.values():
        sweep = str(r['provenance'].get('sweep','unknown'))
        entry = coverage.setdefault(sweep, {'entries':0,'with_claim':0,'with_source_anchor':0})
        entry['entries'] += 1
        entry['with_claim'] += bool(r.get('claim'))
        entry['with_source_anchor'] += bool(r.get('sources'))
    return {'records':len(by_id),'seed_count':len(seeds),'expected_seed_count':len(expected),
            'missing_seed_ids':sorted(expected-seeds.keys()),'unexpected_seed_ids':sorted(seeds.keys()-expected),
            'with_claim':sum(bool(r.get('claim')) for r in seeds.values()),
            'with_source_anchor':sum(bool(r.get('sources')) for r in seeds.values()),
            'without_source_anchor':[id for id,r in sorted(seeds.items()) if not r.get('sources')],
            'external_namespaces':dict(sorted(Counter(id.split(':',1)[0] for id in by_id if ':' in id).items())),
            'coverage_by_sweep':dict(sorted(coverage.items())),
            'unresolved_relations':sorted([{'source':id,'target':e['target'],'type':e['type']} for id,r in by_id.items() for e in r.get('relations',[]) if e['target'] not in by_id],key=lambda e:(e['source'],e['target'],e['type'])),
            'note':'Structural and source-presence audit only; no scientific verification.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('registry');p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=195)
    p.add_argument('--db',help='optional local database; imports only complete expected seed range')
    a=p.parse_args();records,digest=load_records(a.registry);report=audit(records,a.first,a.last);report['sha256']=digest
    complete=not (report['missing_seed_ids'] or report['unexpected_seed_ids'])
    if a.db and complete:
        ledger=LedgerV2(a.db)
        try:
            # Preserve the exact original payload in imports and retain existing provenance.
            report['inserted']=ledger.ingest(a.registry)
            report['ledger_unresolved']=ledger.unresolved()
            report['pending_reviews']=len(ledger.review_queue())
        finally: ledger.close()
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0 if complete else 2


if __name__=='__main__':
    raise SystemExit(main())
