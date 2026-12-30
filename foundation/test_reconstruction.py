import json
import tempfile
import unittest
from pathlib import Path
from ledger_v2 import LedgerV2
from reconstruction import audit, load_records
from test_omnis import record


def seed(id, **fields):
    r=record(id)
    r['provenance']['sweep']='demo'
    r.update(fields)
    return r


class ReconstructionTests(unittest.TestCase):
    def test_coverage_is_not_verification(self):
        records=[seed('G001'),seed('G002',claim='demo',sources=[{'citation':'synthetic anchor'}])]
        result=audit(records,1,2)
        self.assertEqual((result['seed_count'],result['with_claim'],result['with_source_anchor']),(2,1,1))
        self.assertEqual(result['missing_seed_ids'],[])
        self.assertEqual(result['without_source_anchor'],['G001'])
    def test_gap_and_unexpected_id(self):
        r=audit([seed('G001'),seed('G003')],1,2)
        self.assertEqual(r['missing_seed_ids'],['G002'])
        self.assertEqual(r['unexpected_seed_ids'],['G003'])
    def test_duplicate_identifier(self):
        with self.assertRaises(ValueError): audit([seed('G001'),seed('G001')],1,1)
    def test_revision_not_snapshot(self):
        with self.assertRaises(ValueError): audit([seed('G001',revision=2)],1,1)
    def test_malformed_source(self):
        with self.assertRaises(ValueError): audit([seed('G001',sources=[{}])],1,1)
    def test_external_and_missing_relation(self):
        r=audit([seed('G001'),record('AR:H030',edges=[('extends','H033')],branch='Aristotle')],1,1)
        self.assertEqual(r['external_namespaces'],{'AR':1})
        self.assertEqual(r['unresolved_relations'],[{'source':'AR:H030','target':'H033','type':'extends'}])
    def test_roundtrip_and_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'fixture.json';records=[seed('G001',claim='demo'),record('AR:H030',branch='Aristotle')]
            path.write_text(json.dumps(records))
            got,digest=load_records(path)
            self.assertEqual(got,records);self.assertEqual(len(digest),64)
            ledger=LedgerV2(':memory:')
            try:
                self.assertEqual(ledger.ingest(path),2);self.assertEqual(ledger.ingest(path),0)
                self.assertEqual(ledger.get('G001'),records[0]);self.assertEqual(ledger.get('AR:H030'),records[1])
            finally: ledger.close()
            path.write_text('[{"id":"G001","id":"G002"}]')
            with self.assertRaises(ValueError): load_records(path)


if __name__=='__main__': unittest.main()
