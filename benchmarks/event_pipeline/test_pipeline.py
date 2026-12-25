"""Public contract for a migration and transactional event consumer."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from pipeline import migrate, consume


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "legacy.sqlite"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE accounts (id TEXT PRIMARY KEY, balance INTEGER NOT NULL)")
        self.db.execute("INSERT INTO accounts VALUES ('legacy', 100)")
        self.db.execute("PRAGMA user_version=1")
        self.db.commit()
        migrate(self.db)

    def test_migration_preserves_data_and_is_idempotent(self):
        migrate(self.db)
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone()[0], 2)
        self.assertEqual(self.balance(), 100)

    def balance(self):
        return self.db.execute("SELECT balance FROM accounts WHERE id='legacy'").fetchone()[0]

    def test_replay_after_restart(self):
        event = {"event_id": "1", "account": "legacy", "delta": 20}
        self.assertTrue(consume(self.db, event))
        with sqlite3.connect(self.path) as restarted:
            self.assertFalse(consume(restarted, event))
        self.assertEqual(self.balance(), 120)

    def test_conflict_and_invalid_input(self):
        event = {"event_id": "1", "account": "legacy", "delta": 20}
        consume(self.db, event)
        with self.assertRaises(ValueError):
            consume(self.db, dict(event, delta=21))
        with self.assertRaises(ValueError):
            consume(self.db, dict(event, delta=True))
        self.assertEqual(self.balance(), 120)

    def test_rollback_of_ledger_when_projection_fails(self):
        self.db.execute("CREATE TRIGGER reject_update BEFORE UPDATE ON accounts BEGIN SELECT RAISE(ABORT, 'fail'); END")
        self.db.commit()
        event = {"event_id": "1", "account": "legacy", "delta": 20}
        with self.assertRaises(sqlite3.IntegrityError):
            consume(self.db, event)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM processed").fetchone()[0], 0)
        self.db.execute("DROP TRIGGER reject_update")
        self.db.commit()
        self.assertTrue(consume(self.db, event))
        self.assertEqual(self.balance(), 120)
