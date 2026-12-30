import copy
import os
from pathlib import Path
import tempfile
import unittest
from receipts import RecordedExecution, digest, load, save, verify
from test_execution import fixture, lookup
from governor import Grant


class ReceiptTests(unittest.TestCase):
    def completed(self):
        inputs = fixture()
        run = RecordedExecution(*inputs, total_budget=4)
        run.execute('one', lookup('A'))
        run.execute('one', lookup('B'))
        run.finish('one', 'partial', gaps=['Synthetic review pending'])
        run.finish('two', 'cancelled', gaps=['Synthetic cancellation'])
        return inputs, run

    def test_closed_only_and_repeatable(self):
        run = RecordedExecution(*fixture())
        with self.assertRaises(ValueError): run.seal()
        inputs, run = self.completed()
        self.assertEqual(run.seal(), run.seal())
        r = run.seal()
        self.assertEqual(verify(r, digest(r), *inputs, total_budget=4), r['report'])

    def test_tamper_and_truncation(self):
        inputs, run = self.completed()
        r = run.seal()
        truncated = copy.deepcopy(r)
        truncated['report']['journal'].pop()
        changed_summary = copy.deepcopy(r)
        changed_summary['report']['research']['operations'] = 0
        for changed in (truncated, changed_summary):
            with self.assertRaises(ValueError): verify(changed, digest(r), *inputs, total_budget=4)
            with self.assertRaises(ValueError): verify(changed, digest(changed), *inputs, total_budget=4)
        changed = copy.deepcopy(r)
        changed['report']['journal'][0]['response']['status'] = 'forged'
        with self.assertRaises(ValueError): verify(changed, digest(changed), *inputs, total_budget=4)

    def test_configuration_bound_even_unused_records(self):
        (records, tracks, grants), run = self.completed()
        r = run.seal(); expected = digest(r)
        records[1]['secret'] = 'changed unused field'
        with self.assertRaises(ValueError): verify(r, expected, records, tracks, grants, 4)
        records, tracks, grants = fixture()
        with self.assertRaises(ValueError): verify(r, expected, records, tracks, grants, 5)
        grants['one'] = Grant(frozenset({'A', 'B'}))
        with self.assertRaises(ValueError): verify(r, expected, records, tracks, grants, 4)

    def test_frozen_inputs(self):
        inputs = fixture(); run = RecordedExecution(*inputs)
        inputs[0][0]['claim'] = 'modified after construction'
        run.execute('one', lookup('A'))
        run.finish('one', 'partial', gaps=['Review pending'])
        run.finish('two', 'cancelled', gaps=['Closed'])
        r = run.seal()
        self.assertEqual(verify(r, digest(r), *fixture()), r['report'])
        with self.assertRaises(ValueError): verify(r, digest(r), *inputs)

    def test_private_file_roundtrip_and_no_overwrite(self):
        inputs, run = self.completed(); r = run.seal()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'receipt.json'
            expected = save(path, r)
            self.assertEqual(expected, digest(r))
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            self.assertEqual(verify(load(path), expected, *inputs, 4), r['report'])
            with self.assertRaises(FileExistsError): save(path, {'different': True})
            self.assertEqual(load(path), r)
            self.assertEqual(list(Path(folder).iterdir()), [path])

    def test_noncanonical_and_duplicate_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'receipt.json'
            for data in (b'{"x":1,"x":2}', b'{ "x": 1 }'):
                path.write_bytes(data)
                with self.assertRaises(ValueError): load(path)


if __name__ == '__main__': unittest.main()
