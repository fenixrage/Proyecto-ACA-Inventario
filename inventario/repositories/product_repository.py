"""Acceso a datos SQLite mediante el patrón Repository/DAO."""

from __future__ import annotations

import sqlite3
from typing import Any

from inventario.database.connection import DatabaseManager
from inventario.exceptions.domain_exceptions import (
    DuplicateSKUError,
    InsufficientStockError,
    PersistenceError,
    ProductNotFoundError,
)
from inventario.models.product import InventoryItem, PerishableProduct, StandardProduct


class ProductRepository:
    """Encapsula las consultas SQL relacionadas con productos y movimientos."""

    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    @staticmethod
    def _translate_integrity_error(error: sqlite3.IntegrityError) -> PersistenceError:
        if "unique constraint failed: products.sku" in str(error).lower():
            return DuplicateSKUError("Ya existe un producto registrado con ese código de producto.")
        return PersistenceError(f"No fue posible guardar el registro: {error}")

    @staticmethod
    def _row_to_product(row: sqlite3.Row) -> InventoryItem:
        common = {
            "name": row["name"], "sku": row["sku"], "category": row["category"],
            "price": row["price"], "quantity": row["quantity"],
            "min_stock": row["min_stock"], "product_id": row["id"],
        }
        if row["product_type"] == "perishable":
            return PerishableProduct(**common, expiration_date=row["expiration_date"])
        return StandardProduct(**common)

    def add(self, product: InventoryItem) -> int:
        record = product.to_record()
        try:
            with self._database.connection() as connection:
                cursor = connection.execute(
                    """INSERT INTO products
                    (name, sku, category, price, quantity, min_stock, product_type, expiration_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (record["name"], record["sku"], record["category"], record["price"],
                     record["quantity"], record["min_stock"], record["product_type"],
                     record["expiration_date"]),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as error:
            raise self._translate_integrity_error(error) from error
        except sqlite3.Error as error:
            raise PersistenceError(f"Error de base de datos al crear el producto: {error}") from error

    def update(self, product: InventoryItem) -> None:
        if product.id is None:
            raise ProductNotFoundError("No se puede actualizar un producto sin identificador.")
        record = product.to_record()
        try:
            with self._database.connection() as connection:
                cursor = connection.execute(
                    """UPDATE products SET name=?, sku=?, category=?, price=?, quantity=?,
                    min_stock=?, product_type=?, expiration_date=?, updated_at=CURRENT_TIMESTAMP
                    WHERE id=?""",
                    (record["name"], record["sku"], record["category"], record["price"],
                     record["quantity"], record["min_stock"], record["product_type"],
                     record["expiration_date"], product.id),
                )
                if cursor.rowcount == 0:
                    raise ProductNotFoundError("El producto que intentas actualizar ya no existe.")
        except sqlite3.IntegrityError as error:
            raise self._translate_integrity_error(error) from error
        except sqlite3.Error as error:
            raise PersistenceError(f"Error de base de datos al actualizar el producto: {error}") from error

    def delete(self, product_id: int) -> None:
        try:
            with self._database.connection() as connection:
                cursor = connection.execute("DELETE FROM products WHERE id=?", (product_id,))
                if cursor.rowcount == 0:
                    raise ProductNotFoundError("El producto seleccionado no existe.")
        except sqlite3.Error as error:
            raise PersistenceError(f"Error de base de datos al eliminar el producto: {error}") from error

    def get_by_id(self, product_id: int) -> InventoryItem | None:
        try:
            with self._database.connection() as connection:
                row = connection.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
            return self._row_to_product(row) if row else None
        except sqlite3.Error as error:
            raise PersistenceError(f"No fue posible consultar el producto: {error}") from error

    def list_all(self, search: str = "", low_stock_only: bool = False) -> list[InventoryItem]:
        conditions: list[str] = []
        parameters: list[Any] = []
        if search.strip():
            pattern = f"%{search.strip()}%"
            conditions.append("(name LIKE ? OR sku LIKE ? OR category LIKE ?)")
            parameters.extend((pattern, pattern, pattern))
        if low_stock_only:
            conditions.append("quantity <= min_stock")
        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        query = f"SELECT * FROM products {where_clause} ORDER BY name COLLATE NOCASE"
        try:
            with self._database.connection() as connection:
                rows = connection.execute(query, parameters).fetchall()
            return [self._row_to_product(row) for row in rows]
        except sqlite3.Error as error:
            raise PersistenceError(f"No fue posible listar los productos: {error}") from error

    def adjust_stock(self, product_id: int, movement_type: str, quantity: int, notes: str = "") -> int:
        """Cambia las existencias y registra el movimiento en una transacción."""
        try:
            with self._database.connection() as connection:
                row = connection.execute(
                    "SELECT id, name, sku, quantity FROM products WHERE id=?", (product_id,)
                ).fetchone()
                if row is None:
                    raise ProductNotFoundError("El producto seleccionado no existe.")
                previous_stock = int(row["quantity"])
                new_stock = previous_stock + quantity if movement_type == "entrada" else previous_stock - quantity
                if new_stock < 0:
                    raise InsufficientStockError(
                        f"Existencias insuficientes. Disponibles: {previous_stock}."
                    )
                connection.execute(
                    "UPDATE products SET quantity=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (new_stock, product_id),
                )
                connection.execute(
                    """INSERT INTO stock_movements
                    (product_id, product_name, sku, movement_type, quantity,
                     previous_stock, new_stock, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (product_id, row["name"], row["sku"], movement_type, quantity,
                     previous_stock, new_stock, notes.strip()),
                )
                return new_stock
        except (ProductNotFoundError, InsufficientStockError):
            raise
        except sqlite3.Error as error:
            raise PersistenceError(f"No fue posible registrar el movimiento: {error}") from error

    def list_movements(self, limit: int = 200) -> list[dict[str, Any]]:
        try:
            with self._database.connection() as connection:
                rows = connection.execute(
                    """SELECT id, product_name, sku, movement_type, quantity,
                    previous_stock, new_stock, notes, created_at
                    FROM stock_movements ORDER BY id DESC LIMIT ?""", (limit,)
                ).fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as error:
            raise PersistenceError(f"No fue posible consultar los movimientos: {error}") from error
