"""TASK 011: every test, class and function the traceability matrix names must exist.

A matrix row that points at a renamed or deleted test would be a false correspondence claim.
This checks references only; it says nothing about whether the referenced test is adequate.
"""
import csv
import importlib
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:  # resolve foundation modules however the test is invoked
    sys.path.insert(0, str(HERE))
MATRIX = HERE / 'REQUIREMENTS_TRACEABILITY_MATRIX.csv'
COLUMNS = ['id', 'property', 'claim_status', 'formal_specification', 'assumptions', 'implementation',
           'runtime_enforcement_point', 'positive_controls', 'negative_controls', 'counterexamples',
           'evidence', 'correspondence_gaps']
# module.attr[.attr...] where module is a foundation module; '*' and '/' forms are left to review.
REF = re.compile(r'\b([a-z_]+(?:\.[A-Za-z_][A-Za-z0-9_]*)+)\b')
CODE_COLUMNS = ('implementation', 'positive_controls', 'negative_controls')


def references(row):
    for column in CODE_COLUMNS:
        for ref in REF.findall(row[column]):
            module = ref.split('.')[0]
            if (MATRIX.parent / f'{module}.py').exists():
                yield column, ref


class MatrixTests(unittest.TestCase):
    def setUp(self):
        with open(MATRIX, newline='') as f:
            self.rows = list(csv.DictReader(f))

    def test_shape(self):
        with open(MATRIX, newline='') as f:
            self.assertEqual(next(csv.reader(f)), COLUMNS)
        ids = [r['id'] for r in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        for row in self.rows:
            with self.subTest(row['id']):
                self.assertTrue(all(row[c].strip() for c in COLUMNS))

    def test_every_named_code_object_exists(self):
        checked = 0
        for row in self.rows:
            for column, ref in references(row):
                with self.subTest(row=row['id'], column=column, ref=ref):
                    module, *path = ref.split('.')
                    obj = importlib.import_module(module)
                    for name in path:
                        obj = getattr(obj, name)
                    checked += 1
        self.assertGreater(checked, 20)   # the check must actually look at something

    def test_unestablished_properties_are_not_reported_as_tested(self):
        for row in self.rows:
            if row['claim_status'].startswith(('NOT ', 'MODELED')):
                with self.subTest(row['id']):
                    self.assertNotIn('TESTED', row['claim_status'].split('(')[0])


if __name__ == '__main__':
    unittest.main()
