# Task: upgrade a durable event pipeline

Implement migrate(db) and consume(db, event) in pipeline.py using only Python
and SQLite. Preserve v1 accounts(id, balance) while migrating to user_version=2.
Persist processed event IDs with canonical payloads; apply each event exactly
once, reject conflicting reuse, and atomically roll back both ledger and
projection on error. Validate event_id and account as nonempty strings, delta
as an integer excluding bool, and reject unknown keys. Return True for a new
event and False for a replay. Migrate idempotently. Do not edit the tests.
Use the installed kit and record observed checks, limitations and evidence.
