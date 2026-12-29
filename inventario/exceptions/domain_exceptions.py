"""Excepciones propias del dominio de inventario."""


class InventoryError(Exception):
    """Clase base para errores controlados de la aplicación."""


class ValidationError(InventoryError):
    """Un dato no cumple las reglas del negocio."""


class DuplicateSKUError(InventoryError):
    """El código SKU ya está registrado."""


class ProductNotFoundError(InventoryError):
    """No existe el producto solicitado."""


class InsufficientStockError(InventoryError):
    """Una salida supera las existencias disponibles."""


class PersistenceError(InventoryError):
    """Se produjo un problema al guardar o consultar información."""
