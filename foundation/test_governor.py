import unittest
from governor import Broker, Grant, Denied


def record(i, title, edges=()):
    return {'id': i, 'title': title, 'revision': 1, 'status': 'provisional', 'provenance': {'branch': 'demo'}, 'secret': 'do not project', 'relations': [{'target': t, 'type': k} for t, k in edges]}


class BrokerTests(unittest.TestCase):
    def setUp(self):
        self.records = [record('G001', 'Root', [('G002', 'depends_on'), ('G003', 'related'), ('G999', 'depends_on')]), record('G002', 'Public evidence', [('G001', 'depends_on'), ('G004', 'derived_from')]), record('G003', 'Other evidence'), record('G004', 'Deep evidence'), record('G999', 'Private evidence')]
        self.broker = Broker(self.records, Grant(frozenset({'G001', 'G002', 'G003', 'G004'})))

    def test_lookup_projection(self):
        r = self.broker.execute([{'action': 'lookup', 'id': 'G001'}])['results'][0][0]
        self.assertEqual(r['branch'], 'demo')
        self.assertNotIn('secret', r)
        self.assertNotIn('relations', r)

    def test_typed_walk_and_cycle(self):
        q = [{'action': 'walk', 'id': 'G001', 'depth': 3, 'limit': 10, 'types': ['depends_on', 'derived_from']}]
        rows = self.broker.execute(q)['results'][0]
        self.assertEqual([r['record']['id'] for r in rows], ['G002', 'G004'])
        self.assertEqual(len(rows[1]['path']), 2)

    def test_search_does_not_expose_private(self):
        rows = self.broker.execute([{'action': 'search', 'query': 'evidence', 'limit': 10}])['results'][0]
        self.assertEqual([r['id'] for r in rows], ['G002', 'G003', 'G004'])

    def test_reject_mutation_and_unknown_parameters(self):
        for s in [{'action': 'put', 'id': 'G001'}, {'action': 'lookup', 'id': 'G001', 'grant': 'all'}, {'action': 'shell', 'command': 'echo test'}]:
            with self.assertRaises(Denied):
                self.broker.execute([s])
        self.assertEqual([e['decision'] for e in self.broker.audit()], ['denied'] * 3)

    def test_private_and_missing_indistinguishable(self):
        for i in ('G999', 'G000'):
            with self.assertRaisesRegex(Denied, '^unavailable record$'):
                self.broker.execute([{'action': 'lookup', 'id': i}])

    def test_budgets_and_bool(self):
        for q in [[{'action': 'search', 'query': 'evidence', 'limit': 15}] * 2, [{'action': 'search', 'query': 'x', 'limit': True}], [{'action': 'lookup', 'id': 'G001'}] * 5, [{'action': 'walk', 'id': 'G001', 'depth': 4, 'limit': 1, 'types': ['related']}]]:
            with self.assertRaises(Denied):
                self.broker.execute(q)

    def test_snapshot_and_results_are_detached(self):
        self.records[0]['title'] = 'changed'
        q = [{'action': 'lookup', 'id': 'G001'}]
        result = self.broker.execute(q)
        result['results'][0][0]['title'] = 'changed again'
        self.assertEqual(self.broker.execute(q)['results'][0][0]['title'], 'Root')

    def test_grant_restricts_actions_and_whole_plan(self):
        b = Broker(self.records, Grant(frozenset({'G001'}), frozenset({'lookup'})))
        with self.assertRaises(Denied):
            b.execute([{'action': 'lookup', 'id': 'G001'}, {'action': 'search', 'query': 'root', 'limit': 1}])
        self.assertEqual(len(b.audit()), 1)
        self.assertEqual(b.audit()[0]['decision'], 'denied')

    def test_empty_grant(self):
        b = Broker(self.records, Grant(frozenset()))
        self.assertEqual(b.execute([{'action': 'search', 'query': 'root', 'limit': 1}])['results'], [[]])


if __name__ == '__main__':
    unittest.main()
