"""Acceptance tests for multi-item reservation, in the real SQLite store."""
import concurrent.futures
import sqlite3
import tempfile
import unittest
from pathlib import Path
from reservations import Store, Conflict, OutOfStock


class BatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "inventory.sqlite"
        self.store = Store(self.path)
        self.store.stock("CPU", 6)
        self.store.stock("GPU", 4)

    def amounts(self):
        return self.store.available("CPU"), self.store.available("GPU")

    def test_success_and_replay(self):
        self.assertEqual(self.store.reserve_order("o", [("CPU", 2), ("GPU", 1)]), "o")
        self.assertEqual(self.store.reserve_order("o", [("GPU", 1), ("CPU", 2)]), "o")
        self.assertEqual(self.amounts(), (4, 3))
        with self.assertRaises(Conflict):
            self.store.reserve_order("o", [("CPU", 3), ("GPU", 1)])
        self.assertEqual(self.amounts(), (4, 3))

    def test_insufficient_rolls_back(self):
        with self.assertRaises(OutOfStock):
            self.store.reserve_order("o", [("CPU", 2), ("GPU", 5)])
        self.assertEqual(self.amounts(), (6, 4))
        self.store.reserve_order("o", [("CPU", 2), ("GPU", 1)])
        self.assertEqual(self.amounts(), (4, 3))

    def test_concurrent_orders(self):
        def attempt(i):
            try:
                Store(self.path).reserve_order(str(i), [("CPU", 2), ("GPU", 2)])
                return True
            except OutOfStock:
                return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(attempt, range(16))), 2)
        self.assertEqual(self.amounts(), (2, 0))

    def test_cancel_and_restart(self):
        self.store.reserve_order("o", [("CPU", 2), ("GPU", 1)])
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda _: Store(self.path).cancel_order("o"), range(8)))
        self.assertEqual(self.amounts(), (6, 4))
        with self.assertRaises(Conflict):
            self.store.reserve_order("o", [("CPU", 2), ("GPU", 1)])
        with self.assertRaises(Conflict):
            self.store.cancel_order("unknown")

    def test_invalid_orders(self):
        for items in ([], [("CPU", True)], [("CPU", 0)], [("", 1)],
                      [("CPU", 1), ("CPU", 1)], [("CPU", 1.5)], [("CPU", -1)],
                      [("CPU", 2**63)]):
            with self.subTest(items=items), self.assertRaises(ValueError):
                self.store.reserve_order("bad", items)
        with self.assertRaises(ValueError):
            self.store.reserve_order("", [("CPU", 1)])
        self.assertEqual(self.amounts(), (6, 4))

    def test_legacy_schema(self):
        path = self.path.with_name("old.sqlite")
        with sqlite3.connect(path) as old:
            old.execute("CREATE TABLE stock (sku TEXT PRIMARY KEY, qty INTEGER NOT NULL CHECK(qty >= 0))")
            old.execute("CREATE TABLE reservations (id TEXT PRIMARY KEY, sku TEXT NOT NULL REFERENCES stock(sku), qty INTEGER NOT NULL CHECK(qty > 0), cancelled INTEGER NOT NULL DEFAULT 0)")
            old.execute("INSERT INTO stock VALUES ('CPU', 5)")
            old.execute("INSERT INTO reservations VALUES ('old', 'CPU', 1, 0)")
        store = Store(path)
        store.reserve_order("old", [("CPU", 2)])
        store.cancel("old")
        self.assertEqual(store.available("CPU"), 4)
        store.cancel_order("old")
        self.assertEqual(store.available("CPU"), 6)

    def test_injected_failure(self):
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TRIGGER reject_gpu BEFORE INSERT ON order_items WHEN NEW.sku='GPU' BEGIN SELECT RAISE(ABORT, 'failure'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.reserve_order("o", [("CPU", 2), ("GPU", 1)])
        self.assertEqual(self.amounts(), (6, 4))
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 0)
            db.execute("DROP TRIGGER reject_gpu")
        self.store.reserve_order("o", [("CPU", 2), ("GPU", 1)])
        self.assertEqual(self.amounts(), (4, 3))
