"""Reference implementation for deterministic fixture validation, not agent output."""
import sqlite3
from contextlib import contextmanager


class Conflict(Exception):
    pass


class OutOfStock(Exception):
    pass


class Store:
    def __init__(self, path):
        self.path = path
        with self.transaction() as db:
            db.execute("CREATE TABLE IF NOT EXISTS stock (sku TEXT PRIMARY KEY, qty INTEGER NOT NULL CHECK(qty >= 0))")
            db.execute("CREATE TABLE IF NOT EXISTS reservations (id TEXT PRIMARY KEY, sku TEXT NOT NULL REFERENCES stock(sku), qty INTEGER NOT NULL CHECK(qty > 0), cancelled INTEGER NOT NULL DEFAULT 0)")
            db.execute("CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, cancelled INTEGER NOT NULL DEFAULT 0 CHECK(cancelled IN (0, 1)))")
            db.execute("CREATE TABLE IF NOT EXISTS order_items (order_id TEXT NOT NULL REFERENCES orders(id), sku TEXT NOT NULL REFERENCES stock(sku), qty INTEGER NOT NULL CHECK(qty > 0), PRIMARY KEY(order_id, sku))")

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=15)
        try:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def stock(self, sku, quantity):
        if type(quantity) is not int or quantity < 0:
            raise ValueError("invalid stock")
        with self.transaction() as db:
            db.execute("INSERT INTO stock VALUES (?, ?)", (sku, quantity))

    def available(self, sku):
        with self.transaction() as db:
            row = db.execute("SELECT qty FROM stock WHERE sku=?", (sku,)).fetchone()
            return row[0] if row else 0

    def reserve(self, key, sku, quantity):
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("invalid quantity")
        with self.transaction() as db:
            row = db.execute("SELECT sku, qty, cancelled FROM reservations WHERE id=?", (key,)).fetchone()
            if row:
                if row != (sku, quantity, 0):
                    raise Conflict(key)
                return key
            self._take_stock(db, sku, quantity)
            db.execute("INSERT INTO reservations(id, sku, qty) VALUES (?, ?, ?)", (key, sku, quantity))
            return key

    def cancel(self, key):
        with self.transaction() as db:
            row = db.execute("SELECT sku, qty, cancelled FROM reservations WHERE id=?", (key,)).fetchone()
            if row is None:
                raise Conflict(key)
            if not row[2]:
                db.execute("UPDATE reservations SET cancelled=1 WHERE id=?", (key,))
                db.execute("UPDATE stock SET qty=qty+? WHERE sku=?", (row[1], row[0]))


    @staticmethod
    def _take_stock(db: sqlite3.Connection, sku: str, quantity: int) -> None:
        if db.execute("UPDATE stock SET qty=qty-? WHERE sku=? AND qty>=?", (quantity, sku, quantity)).rowcount != 1:
            raise OutOfStock(sku)

    @staticmethod
    def _check_key(key: str) -> None:
        if not isinstance(key, str) or not key.strip():
            raise ValueError("invalid order key")

    def reserve_order(self, key: str, items: list[tuple[str, int]]) -> str:
        """Reserve all distinct SKUs atomically; an identical replay is a no-op."""
        self._check_key(key)
        if not isinstance(items, list) or not items:
            raise ValueError("empty or invalid order")
        unique = {}
        for item in items:
            if not isinstance(item, (list, tuple)) or len(item) != 2:
                raise ValueError("invalid order item")
            sku, quantity = item
            if (not isinstance(sku, str) or not sku.strip() or sku in unique
                    or type(quantity) is not int or not 0 < quantity < 2**63):
                raise ValueError("invalid or duplicate order item")
            unique[sku] = quantity
        canonical = sorted(unique.items())
        with self.transaction() as db:
            order = db.execute("SELECT cancelled FROM orders WHERE id=?", (key,)).fetchone()
            if order is not None:
                saved = db.execute("SELECT sku, qty FROM order_items WHERE order_id=? ORDER BY sku", (key,)).fetchall()
                if order[0] or saved != canonical:
                    raise Conflict(key)
                return key
            db.execute("INSERT INTO orders(id) VALUES (?)", (key,))
            for sku, quantity in canonical:
                self._take_stock(db, sku, quantity)
                db.execute("INSERT INTO order_items VALUES (?, ?, ?)", (key, sku, quantity))
            return key

    def cancel_order(self, key: str) -> None:
        """Restore each reserved quantity once; retain the durable replay record."""
        self._check_key(key)
        with self.transaction() as db:
            order = db.execute("SELECT cancelled FROM orders WHERE id=?", (key,)).fetchone()
            if order is None:
                raise Conflict(key)
            if order[0]:
                return
            rows = db.execute("SELECT sku, qty FROM order_items WHERE order_id=?", (key,)).fetchall()
            for sku, quantity in rows:
                db.execute("UPDATE stock SET qty=qty+? WHERE sku=?", (quantity, sku))
            db.execute("UPDATE orders SET cancelled=1 WHERE id=?", (key,))
