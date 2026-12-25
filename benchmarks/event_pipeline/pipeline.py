"""Reference consumer: migrate v1 state, deduplicate events, atomically project."""
import json
import sqlite3


def migrate(db):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS accounts (id TEXT PRIMARY KEY, balance INTEGER NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS processed (event_id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("PRAGMA user_version=2")


def consume(db, event):
    if set(event) != {"event_id", "account", "delta"} or not all(
        isinstance(event[key], str) and event[key] for key in ("event_id", "account")
    ) or type(event["delta"]) is not int:
        raise ValueError("invalid event")
    payload = json.dumps(event, sort_keys=True, separators=(",", ":"))
    db.execute("BEGIN IMMEDIATE")
    try:
        existing = db.execute("SELECT payload FROM processed WHERE event_id=?", (event["event_id"],)).fetchone()
        if existing:
            if existing[0] != payload:
                raise ValueError("event ID reused with different payload")
            db.commit()
            return False
        db.execute("INSERT INTO processed VALUES (?, ?)", (event["event_id"], payload))
        db.execute(
            "INSERT INTO accounts VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET balance=balance+excluded.balance",
            (event["account"], event["delta"]),
        )
        db.commit()
        return True
    except BaseException:
        db.rollback()
        raise
