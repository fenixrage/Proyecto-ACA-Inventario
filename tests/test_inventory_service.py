"""Pruebas automatizadas de las reglas del inventario."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from inventario.database.connection import DatabaseManager
from inventario.exceptions.domain_exceptions import DuplicateSKUError, InsufficientStockError, ValidationError
from inventario.repositories.product_repository import ProductRepository
from inventario.services.inventory_service import InventoryService


class InventoryServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        database = DatabaseManager(Path(self.temp_dir.name) / "test_inventory.db")
        database.initialize()
        self.service = InventoryService(ProductRepository(database))

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def create_sample(self, **overrides: object) -> int:
        data = {
            "name": "Teclado mecánico", "sku": "TEC-001", "category": "Periféricos",
            "price": 120000, "quantity": 10, "min_stock": 2,
            "product_type": "standard", "expiration_date": "",
        }
        data.update(overrides)
        return self.service.create_product(**data)

    def test_create_and_search_product(self) -> None:
        product_id = self.create_sample()
        results = self.service.list_products(search="TEC-001")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, product_id)
        self.assertEqual(results[0].quantity, 10)

    def test_duplicate_sku_is_rejected(self) -> None:
        self.create_sample()
        with self.assertRaises(DuplicateSKUError):
            self.create_sample(name="Otro teclado", sku="tec-001")

    def test_stock_entry_and_output_are_recorded(self) -> None:
        product_id = self.create_sample()
        self.service.adjust_stock(product_id, "entrada", 5, "Compra")
        self.service.adjust_stock(product_id, "salida", 3, "Venta")
        product = self.service.list_products()[0]
        self.assertEqual(product.quantity, 12)
        self.assertEqual(len(self.service.list_movements()), 2)

    def test_output_cannot_make_stock_negative(self) -> None:
        product_id = self.create_sample(quantity=2)
        with self.assertRaises(InsufficientStockError):
            self.service.adjust_stock(product_id, "salida", 3)
        self.assertEqual(self.service.list_products()[0].quantity, 2)

    def test_update_and_delete_product(self) -> None:
        product_id = self.create_sample()
        self.service.update_product(
            product_id, name="Teclado actualizado", sku="TEC-001", category="Periféricos",
            price=135000, quantity=8, min_stock=3, product_type="standard", expiration_date="",
        )
        self.assertEqual(self.service.list_products()[0].name, "Teclado actualizado")
        self.service.delete_product(product_id)
        self.assertEqual(self.service.list_products(), [])

    def test_perishable_product_requires_expiration(self) -> None:
        product_id = self.create_sample(
            name="Leche", sku="ALI-001", category="Alimentos", product_type="perishable",
            expiration_date="2099-12-31",
        )
        self.assertEqual(self.service.list_products()[0].id, product_id)

    def test_negative_price_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            self.create_sample(price=-1)

    def test_invalid_expiration_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            self.create_sample(product_type="perishable", expiration_date="31/12/2099")

    def test_low_stock_status_uses_spanish_label(self) -> None:
        self.create_sample(quantity=1, min_stock=2)
        product = self.service.list_products()[0]
        self.assertEqual(product.stock_status(), "Existencias bajas")

    def test_expired_perishable_status_is_displayed_in_spanish(self) -> None:
        self.create_sample(
            name="Producto vencido",
            sku="VEN-001",
            category="Alimentos",
            product_type="perishable",
            expiration_date="2000-01-01",
        )
        product = self.service.list_products()[0]
        self.assertEqual(product.stock_status(), "Vencido")


if __name__ == "__main__":
    unittest.main()
