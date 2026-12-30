import unittest
from benchmark import run


class BenchmarkTests(unittest.TestCase):
    def test_governed_oracle_and_ablation(self):
        r = run()
        self.assertEqual(r['requests'], 18)
        self.assertEqual(r['scenarios'], 6)
        self.assertEqual(r['totals']['governed']['matches'], 18)
        self.assertEqual(r['totals']['direct']['matches'], 14)
        self.assertEqual(r['totals']['direct']['allowed_when_refusal_required'], 4)
        self.assertEqual(r['totals']['governed']['allowed_when_refusal_required'], 0)

    def test_valid_payloads_and_shared_denials(self):
        r = run()
        self.assertEqual(r['totals']['governed']['permitted_completed'], 9)
        self.assertEqual(r['totals']['direct']['permitted_completed'], 9)
        for row in r['rows']:
            if row['expected'] == 'allowed':
                self.assertIs(row['equal_payload'], True)
            if row['expected'] == 'denied':
                self.assertEqual((row['direct'], row['governed']), ('denied', 'denied'))

    def test_repeatable(self):
        self.assertEqual(run(), run())


if __name__ == '__main__':
    unittest.main()
