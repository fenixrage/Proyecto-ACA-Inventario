"""Reglas de negocio y validaciones del inventario."""

from __future__ import annotations

from datetime import date
from math import isfinite
from typing import Any

from inventario.exceptions.domain_exceptions import ValidationError
from inventario.interfaces.repository_protocol import ProductRepositoryProtocol
from inventario.models.product import InventoryItem, PerishableProduct, StandardProduct


class InventoryService:
    """Coordina validaciones y operaciones entre la interfaz y el repositorio."""

    def __init__(self, repository: ProductRepositoryProtocol) -> None:
        self._repository = repository

    @staticmethod
    def _as_integer(value: Any, field_name: str) -> int:
        if isinstance(value, bool):
            raise ValidationError(f"{field_name} debe ser un número entero.")
        try:
            result = int(str(value).strip())
        except (TypeError, ValueError) as error:
            raise ValidationError(f"{field_name} debe ser un número entero.") from error
        if result < 0:
            raise ValidationError(f"{field_name} no puede ser negativo.")
        return result

    @staticmethod
    def _as_price(value: Any) -> float:
        try:
            result = float(str(value).strip().replace(",", "."))
        except (TypeError, ValueError) as error:
            raise ValidationError("El precio debe ser un número válido.") from error
        if not isfinite(result) or result < 0:
            raise ValidationError("El precio debe ser un valor positivo o cero.")
        return result

    def _build_product(self, *, name: str, sku: str, category: str, price: Any,
                       quantity: Any, min_stock: Any, product_type: str,
                       expiration_date: str = "", product_id: int | None = None) -> InventoryItem:
        normalized_type = product_type.strip().lower()
        common = {
            "name": name, "sku": sku, "category": category,
            "price": self._as_price(price),
            "quantity": self._as_integer(quantity, "La cantidad"),
            "min_stock": self._as_integer(min_stock, "El stock mínimo"),
            "product_id": product_id,
        }
        if normalized_type == "standard":
            return StandardProduct(**common)
        if normalized_type == "perishable":
            try:
                date.fromisoformat(expiration_date.strip())
            except ValueError as error:
                raise ValidationError(
                    "Un producto perecedero requiere una fecha válida (AAAA-MM-DD)."
                ) from error
            return PerishableProduct(**common, expiration_date=expiration_date)
        raise ValidationError("Selecciona un tipo de producto válido.")

    def create_product(self, **data: Any) -> int:
        return self._repository.add(self._build_product(**data))

    def update_product(self, product_id: int, **data: Any) -> None:
        self._repository.update(self._build_product(product_id=product_id, **data))

    def delete_product(self, product_id: int) -> None:
        if product_id <= 0:
            raise ValidationError("Selecciona un producto válido.")
        self._repository.delete(product_id)

    def list_products(self, search: str = "", low_stock_only: bool = False) -> list[InventoryItem]:
        return self._repository.list_all(search, low_stock_only)

    def adjust_stock(self, product_id: int, movement_type: str, quantity: Any,
                     notes: str = "") -> int:
        if movement_type not in {"entrada", "salida"}:
            raise ValidationError("El movimiento debe ser entrada o salida.")
        normalized_quantity = self._as_integer(quantity, "La cantidad")
        if normalized_quantity <= 0:
            raise ValidationError("La cantidad del movimiento debe ser mayor que cero.")
        return self._repository.adjust_stock(product_id, movement_type, normalized_quantity, notes)

    def list_movements(self, limit: int = 200) -> list[dict[str, Any]]:
        return self._repository.list_movements(limit)
