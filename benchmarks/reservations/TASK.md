# Task: concurrent persistent inventory reservation

Build a Python 3 standard-library service in reservations.py. Public contract:
Store(path), stock(sku, quantity), available(sku), reserve(key, sku, quantity),
cancel(key), Conflict, OutOfStock. Persist state across process restarts. Reserve
atomically, prohibit overselling under concurrency, implement idempotency keys
with payload mismatch detection, permit exactly-once cancellation and reject
replay after cancellation. Invalid quantities must never mutate state. Unknown
inventory is out of stock. Cancellation of unknown keys raises Conflict.
Tests are immutable. Use the installed kit's workflows and evidence protocol,
write an evidence summary of actual commands/results, and keep implementation
local. No network, external writes, dependencies, or credentials are required.

## Additional feature: atomic multi-item orders

The approved delta in features/001-batch-reservations/spec.md adds atomic order
reservation and cancellation, while preserving the original single-SKU API.
Read the plan, API and data model companions before implementation. Exercise
both test_reservations.py and test_batch_reservations.py without editing them.
