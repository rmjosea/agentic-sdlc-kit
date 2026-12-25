"""Public behavior tests; standard-library only."""
import concurrent.futures
import tempfile
import unittest
from pathlib import Path
from reservations import Store, Conflict, OutOfStock


class ReservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "inventory.sqlite"
        self.store = Store(self.path)
        self.store.stock("GPU", 10)

    def test_idempotent_retries_and_payload_conflict(self):
        self.assertEqual(self.store.reserve("a", "GPU", 4), "a")
        self.assertEqual(Store(self.path).reserve("a", "GPU", 4), "a")
        with self.assertRaises(Conflict):
            self.store.reserve("a", "GPU", 3)
        self.assertEqual(self.store.available("GPU"), 6)

    def test_concurrent_requests_never_oversell(self):
        def attempt(i):
            try:
                Store(self.path).reserve(str(i), "GPU", 3)
                return True
            except OutOfStock:
                return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(attempt, range(16)))
        self.assertEqual(sum(outcomes), 3)
        self.assertEqual(self.store.available("GPU"), 1)

    def test_atomic_failure_and_cancel_replay(self):
        with self.assertRaises(OutOfStock):
            self.store.reserve("a", "GPU", 11)
        self.assertEqual(self.store.available("GPU"), 10)
        self.store.reserve("a", "GPU", 9)
        self.store.cancel("a")
        self.store.cancel("a")
        self.assertEqual(self.store.available("GPU"), 10)
        with self.assertRaises(Conflict):
            self.store.reserve("a", "GPU", 9)

    def test_invalid_quantity_never_mutates(self):
        for quantity in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                self.store.reserve("bad", "GPU", quantity)
        self.assertEqual(self.store.available("GPU"), 10)

    def test_restart_and_parallel_duplicate(self):
        def attempt(_):
            return Store(self.path).reserve("same", "GPU", 2)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(list(pool.map(attempt, range(16))), ["same"] * 16)
        self.assertEqual(Store(self.path).available("GPU"), 8)


if __name__ == "__main__":
    unittest.main()
