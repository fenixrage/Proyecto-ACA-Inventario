"""Modelo de productos: abstracción, encapsulamiento, herencia y polimorfismo."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from math import isfinite
from typing import Any

from inventario.exceptions.domain_exceptions import ValidationError


class InventoryItem(ABC):
    """Entidad abstracta que encapsula los datos comunes del inventario."""

    def __init__(
        self,
        name: str,
        sku: str,
        category: str,
        price: float,
        quantity: int,
        min_stock: int = 5,
        product_id: int | None = None,
    ) -> None:
        self._id = product_id
        self.name = name
        self.sku = sku
        self.category = category
        self.price = price
        self.quantity = quantity
        self.min_stock = min_stock

    @property
    def id(self) -> int | None:
        return self._id

    @id.setter
    def id(self, value: int | None) -> None:
        if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value <= 0):
            raise ValidationError("El identificador del producto no es válido.")
        self._id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        normalized = str(value).strip()
        if not normalized:
            raise ValidationError("El nombre del producto es obligatorio.")
        self._name = normalized

    @property
    def sku(self) -> str:
        return self._sku

    @sku.setter
    def sku(self, value: str) -> None:
        normalized = str(value).strip().upper()
        if not normalized:
            raise ValidationError("El código SKU es obligatorio.")
        self._sku = normalized

    @property
    def category(self) -> str:
        return self._category

    @category.setter
    def category(self, value: str) -> None:
        normalized = str(value).strip()
        if not normalized:
            raise ValidationError("La categoría es obligatoria.")
        self._category = normalized

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        try:
            normalized = float(value)
        except (TypeError, ValueError) as error:
            raise ValidationError("El precio debe ser un número válido.") from error
        if not isfinite(normalized) or normalized < 0:
            raise ValidationError("El precio no puede ser negativo.")
        self._price = normalized

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if isinstance(value, bool):
            raise ValidationError("La cantidad debe ser un número entero.")
        try:
            normalized = int(value)
        except (TypeError, ValueError) as error:
            raise ValidationError("La cantidad debe ser un número entero.") from error
        if normalized < 0 or str(value).strip() != str(normalized):
            raise ValidationError("La cantidad no puede ser negativa y debe ser entera.")
        self._quantity = normalized

    @property
    def min_stock(self) -> int:
        return self._min_stock

    @min_stock.setter
    def min_stock(self, value: int) -> None:
        if isinstance(value, bool):
            raise ValidationError("El stock mínimo debe ser un número entero.")
        try:
            normalized = int(value)
        except (TypeError, ValueError) as error:
            raise ValidationError("El stock mínimo debe ser un número entero.") from error
        if normalized < 0 or str(value).strip() != str(normalized):
            raise ValidationError("El stock mínimo no puede ser negativo y debe ser entero.")
        self._min_stock = normalized

    @property
    def is_low_stock(self) -> bool:
        return self.quantity <= self.min_stock

    @property
    def stock_value(self) -> float:
        return self.price * self.quantity

    @property
    @abstractmethod
    def product_type(self) -> str:
        """Identificador persistible del tipo de producto."""

    @abstractmethod
    def stock_status(self) -> str:
        """Devuelve el estado visible del producto."""

    @property
    def expiration_date(self) -> str | None:
        return None

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "sku": self.sku,
            "category": self.category,
            "price": self.price,
            "quantity": self.quantity,
            "min_stock": self.min_stock,
            "product_type": self.product_type,
            "expiration_date": self.expiration_date,
        }


class StandardProduct(InventoryItem):
    """Producto sin fecha de vencimiento."""

    @property
    def product_type(self) -> str:
        return "standard"

    def stock_status(self) -> str:
        return "Existencias bajas" if self.is_low_stock else "Disponible"


class PerishableProduct(InventoryItem):
    """Producto que requiere fecha de vencimiento."""

    def __init__(
        self,
        name: str,
        sku: str,
        category: str,
        price: float,
        quantity: int,
        min_stock: int = 5,
        expiration_date: str = "",
        product_id: int | None = None,
    ) -> None:
        super().__init__(name, sku, category, price, quantity, min_stock, product_id)
        self.expiration_date = expiration_date

    @property
    def product_type(self) -> str:
        return "perishable"

    @property
    def expiration_date(self) -> str:
        return self._expiration_date

    @expiration_date.setter
    def expiration_date(self, value: str) -> None:
        normalized = str(value).strip()
        if not normalized:
            raise ValidationError("Los productos perecederos necesitan fecha de vencimiento.")
        try:
            date.fromisoformat(normalized)
        except ValueError as error:
            raise ValidationError("La fecha debe tener el formato AAAA-MM-DD.") from error
        self._expiration_date = normalized

    def stock_status(self) -> str:
        if date.fromisoformat(self.expiration_date) < date.today():
            return "Vencido"
        return "Existencias bajas" if self.is_low_stock else "Disponible"
