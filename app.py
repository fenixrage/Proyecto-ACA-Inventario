"""Punto de entrada de Inventario Fácil."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from inventario.database.connection import DatabaseManager
from inventario.repositories.product_repository import ProductRepository
from inventario.services.inventory_service import InventoryService
from inventario.views.main_window import InventoryApp


def main() -> None:
    """Inicializa SQLite y muestra la aplicación de escritorio."""
    try:
        database = DatabaseManager()
        database.initialize()
        service = InventoryService(ProductRepository(database))
        root = tk.Tk()
        InventoryApp(root, service)
        root.mainloop()
    except Exception as error:  # Última barrera para errores de inicialización.
        messagebox.showerror("No se pudo iniciar Inventario Fácil", str(error))
        raise


if __name__ == "__main__":
    main()
