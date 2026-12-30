"""Every connection that commits must sync the directory after deleting its rollback journal.
Without that a power cut can undo a commit that had already returned."""
import tempfile
import unittest
from pathlib import Path
from evidence import Stage
from ledger_v2 import LedgerV2
from omnis import Ledger
from reaudit import Journal

EXTRA = 3


class Tests(unittest.TestCase):
    def test_writers_use_synchronous_extra(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            makers = [('Ledger', lambda: Ledger(d/'a.db')), ('LedgerV2', lambda: LedgerV2(d/'b.db')),
                      ('Stage', lambda: Stage(d/'c.db')), ('Journal', lambda: Journal(d/'c.db', d/'d.db'))]
            for name, make in makers:
                with self.subTest(name):
                    store = make()
                    try:
                        self.assertEqual(store.db.execute('PRAGMA synchronous').fetchone()[0], EXTRA)
                    finally:
                        store.close()


if __name__ == '__main__':
    unittest.main()
