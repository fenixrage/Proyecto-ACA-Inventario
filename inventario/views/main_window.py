"""Interfaz gráfica de escritorio construida con Tkinter y ttk."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from inventario.exceptions.domain_exceptions import InventoryError
from inventario.models.product import InventoryItem
from inventario.services.inventory_service import InventoryService


class InventoryApp:
    """Ventana principal: catálogo, movimientos y resumen del inventario."""

    def __init__(self, root: tk.Tk, service: InventoryService) -> None:
        self.root = root
        self.service = service
        self.selected_product_id: int | None = None
        self.search_var = tk.StringVar()
        self.low_stock_var = tk.BooleanVar(value=False)
        self._configure_window()
        self._build_layout()
        self.refresh_all()

    def _configure_window(self) -> None:
        self.root.title("Inventario Fácil | Gestión de inventario")
        self.root.geometry("1120x720")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f3f6fb")
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#f3f6fb")
        style.configure("Card.TFrame", background="#ffffff", relief="flat")
        style.configure("Title.TLabel", background="#f3f6fb", foreground="#172554",
                        font=("Segoe UI", 22, "bold"))
        style.configure("Subtitle.TLabel", background="#f3f6fb", foreground="#64748b",
                        font=("Segoe UI", 10))
        style.configure("CardValue.TLabel", background="#ffffff", foreground="#0f172a",
                        font=("Segoe UI", 19, "bold"))
        style.configure("CardCaption.TLabel", background="#ffffff", foreground="#64748b",
                        font=("Segoe UI", 9))
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"))

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=22)
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 16))
        ttk.Label(header, text="Inventario Fácil", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Control sencillo de productos, existencias y movimientos",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(3, 0))

        cards = ttk.Frame(container)
        cards.pack(fill="x", pady=(0, 16))
        self.total_value = self._create_card(cards, "Productos registrados", 0)
        self.stock_value = self._create_card(cards, "Unidades disponibles", 1)
        self.low_value = self._create_card(cards, "Productos con existencias bajas", 2)

        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill="both", expand=True)
        self.products_tab = ttk.Frame(self.notebook, padding=14)
        self.movements_tab = ttk.Frame(self.notebook, padding=14)
        self.notebook.add(self.products_tab, text="  Productos  ")
        self.notebook.add(self.movements_tab, text="  Movimientos  ")
        self._build_products_tab()
        self._build_movements_tab()

        self.status_var = tk.StringVar(value="Listo")
        ttk.Label(container, textvariable=self.status_var, style="Subtitle.TLabel").pack(
            anchor="w", pady=(10, 0)
        )

    def _create_card(self, parent: ttk.Frame, caption: str, column: int) -> ttk.Label:
        parent.columnconfigure(column, weight=1)
        card = ttk.Frame(parent, style="Card.TFrame", padding=14)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 8, 8))
        value = ttk.Label(card, text="0", style="CardValue.TLabel")
        value.pack(anchor="w")
        ttk.Label(card, text=caption, style="CardCaption.TLabel").pack(anchor="w", pady=(3, 0))
        return value

    def _build_products_tab(self) -> None:
        toolbar = ttk.Frame(self.products_tab)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Label(toolbar, text="Buscar:").pack(side="left")
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=30)
        search.pack(side="left", padx=(7, 12))
        search.bind("<KeyRelease>", lambda _event: self.refresh_products())
        ttk.Checkbutton(toolbar, text="Solo existencias bajas", variable=self.low_stock_var,
                        command=self.refresh_products).pack(side="left")
        ttk.Button(toolbar, text="Limpiar", command=self._clear_filters).pack(side="left", padx=8)
        ttk.Button(toolbar, text="Actualizar", command=self.refresh_all).pack(side="right")

        actions = ttk.Frame(self.products_tab)
        actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="＋ Nuevo producto", style="Accent.TButton",
                   command=self._new_product).pack(side="left", padx=(0, 7))
        ttk.Button(actions, text="Editar", command=self._edit_product).pack(side="left", padx=4)
        ttk.Button(actions, text="Eliminar", command=self._delete_product).pack(side="left", padx=4)
        ttk.Button(actions, text="Registrar entrada o salida", command=self._stock_movement).pack(side="left", padx=4)

        columns = ("id", "sku", "name", "category", "type", "price", "quantity", "minimum", "status")
        self.products_tree = ttk.Treeview(self.products_tab, columns=columns, show="headings", selectmode="browse")
        headings = {
            "id": "N.º", "sku": "Código", "name": "Producto", "category": "Categoría",
            "type": "Tipo", "price": "Precio", "quantity": "Existencias",
            "minimum": "Existencias mínimas", "status": "Estado",
        }
        widths = {"id": 48, "sku": 100, "name": 190, "category": 125, "type": 95,
                  "price": 100, "quantity": 82, "minimum": 130, "status": 105}
        for column in columns:
            self.products_tree.heading(column, text=headings[column])
            self.products_tree.column(column, width=widths[column], anchor="center")
        self.products_tree.column("name", anchor="w")
        self.products_tree.pack(fill="both", expand=True)
        self.products_tree.bind("<Double-1>", lambda _event: self._edit_product())
        self.products_tree.tag_configure("low", foreground="#b45309")
        self.products_tree.tag_configure("expired", foreground="#b91c1c")

    def _build_movements_tab(self) -> None:
        ttk.Label(self.movements_tab, text="Historial de entradas y salidas",
                  font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 10))
        columns = ("date", "product", "sku", "type", "quantity", "before", "after", "notes")
        self.movements_tree = ttk.Treeview(self.movements_tab, columns=columns, show="headings")
        headings = {"date": "Fecha", "product": "Producto", "sku": "Código", "type": "Movimiento",
                    "quantity": "Cantidad", "before": "Existencias anteriores", "after": "Existencias nuevas", "notes": "Observaciones"}
        widths = {"date": 145, "product": 165, "sku": 95, "type": 100, "quantity": 75,
                  "before": 130, "after": 130, "notes": 190}
        for column in columns:
            self.movements_tree.heading(column, text=headings[column])
            self.movements_tree.column(column, width=widths[column], anchor="center")
        self.movements_tree.column("product", anchor="w")
        self.movements_tree.column("notes", anchor="w")
        self.movements_tree.pack(fill="both", expand=True)

    def _clear_filters(self) -> None:
        self.search_var.set("")
        self.low_stock_var.set(False)
        self.refresh_products()

    def _selected_id(self) -> int | None:
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showinfo("Selecciona un producto", "Primero selecciona un producto de la tabla.")
            return None
        return int(self.products_tree.item(selection[0], "values")[0])

    def refresh_all(self) -> None:
        self.refresh_products()
        self.refresh_movements()
        products = self.service.list_products()
        self.total_value.configure(text=str(len(products)))
        self.stock_value.configure(text=str(sum(product.quantity for product in products)))
        self.low_value.configure(text=str(sum(product.is_low_stock for product in products)))
        self.status_var.set(f"Información actualizada: {len(products)} producto(s) registrado(s).")

    def refresh_products(self) -> None:
        try:
            products = self.service.list_products(self.search_var.get(), self.low_stock_var.get())
            self.products_tree.delete(*self.products_tree.get_children())
            for product in products:
                tag = "expired" if product.stock_status() == "Vencido" else (
                    "low" if product.is_low_stock else ""
                )
                self.products_tree.insert("", "end", values=(
                    product.id, product.sku, product.name, product.category,
                    "Perecedero" if product.product_type == "perishable" else "Estándar",
                    self._format_currency(product.price), product.quantity, product.min_stock,
                    product.stock_status(),
                ), tags=(tag,) if tag else ())
        except InventoryError as error:
            messagebox.showerror("Error de consulta", str(error))

    def refresh_movements(self) -> None:
        try:
            movements = self.service.list_movements()
            self.movements_tree.delete(*self.movements_tree.get_children())
            for item in movements:
                self.movements_tree.insert("", "end", values=(
                    item["created_at"], item["product_name"], item["sku"],
                    item["movement_type"].capitalize(), item["quantity"],
                    item["previous_stock"], item["new_stock"], item["notes"],
                ))
        except InventoryError as error:
            messagebox.showerror("Error de consulta", str(error))

    @staticmethod
    def _format_currency(value: float) -> str:
        return f"$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def _new_product(self) -> None:
        self._open_product_dialog()

    def _edit_product(self) -> None:
        product_id = self._selected_id()
        if product_id is None:
            return
        product = next((p for p in self.service.list_products() if p.id == product_id), None)
        if product is None:
            messagebox.showerror("Producto no encontrado", "Actualiza la tabla e inténtalo de nuevo.")
            return
        self._open_product_dialog(product)

    def _open_product_dialog(self, product: InventoryItem | None = None) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Editar producto" if product else "Nuevo producto")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        frame = ttk.Frame(dialog, padding=18)
        frame.pack(fill="both", expand=True)

        values = {
            "name": product.name if product else "",
            "sku": product.sku if product else "",
            "category": product.category if product else "",
            "price": str(product.price) if product else "0",
            "quantity": str(product.quantity) if product else "0",
            "min_stock": str(product.min_stock) if product else "5",
            "product_type": ("Perecedero" if product.product_type == "perishable" else "Estándar") if product else "Estándar",
            "expiration_date": product.expiration_date or "" if product else "",
        }
        variables = {key: tk.StringVar(value=value) for key, value in values.items()}
        fields = [
            ("Nombre", "name"), ("Código de producto", "sku"), ("Categoría", "category"),
            ("Precio (COP)", "price"), ("Existencias iniciales", "quantity"),
            ("Existencias mínimas", "min_stock"),
        ]
        for row, (label, key) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 12))
            ttk.Entry(frame, textvariable=variables[key], width=32).grid(row=row, column=1, sticky="ew", pady=5)

        type_row = len(fields)
        ttk.Label(frame, text="Tipo de producto").grid(row=type_row, column=0, sticky="w", pady=5, padx=(0, 12))
        type_combo = ttk.Combobox(frame, textvariable=variables["product_type"],
                                  values=("Estándar", "Perecedero"), state="readonly", width=29)
        type_combo.grid(row=type_row, column=1, sticky="ew", pady=5)
        exp_row = type_row + 1
        ttk.Label(frame, text="Fecha de vencimiento (AAAA-MM-DD)").grid(row=exp_row, column=0, sticky="w", pady=5, padx=(0, 12))
        expiration_entry = ttk.Entry(frame, textvariable=variables["expiration_date"], width=32)
        expiration_entry.grid(row=exp_row, column=1, sticky="ew", pady=5)

        def update_expiration_state(*_args: object) -> None:
            state = "normal" if variables["product_type"].get() == "Perecedero" else "disabled"
            expiration_entry.configure(state=state)
        variables["product_type"].trace_add("write", update_expiration_state)
        update_expiration_state()

        def save() -> None:
            try:
                payload = {key: variable.get() for key, variable in variables.items()}
                payload["product_type"] = {
                    "Estándar": "standard",
                    "Perecedero": "perishable",
                }[payload["product_type"]]
                if product is None:
                    self.service.create_product(**payload)
                else:
                    self.service.update_product(product.id, **payload)
                dialog.destroy()
                self.refresh_all()
                self.status_var.set("Producto guardado correctamente.")
            except InventoryError as error:
                messagebox.showerror("No se pudo guardar", str(error), parent=dialog)
            except (ValueError, TypeError) as error:
                messagebox.showerror("Datos no válidos", str(error), parent=dialog)

        buttons = ttk.Frame(frame)
        buttons.grid(row=exp_row + 1, column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(buttons, text="Cancelar", command=dialog.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="Guardar", style="Accent.TButton", command=save).pack(side="right")
        frame.columnconfigure(1, weight=1)
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _delete_product(self) -> None:
        product_id = self._selected_id()
        if product_id is None:
            return
        if not messagebox.askyesno("Confirmar eliminación",
                                   "¿Deseas eliminar el producto seleccionado?\n\nLos movimientos históricos se conservarán."):
            return
        try:
            self.service.delete_product(product_id)
            self.refresh_all()
            self.status_var.set("Producto eliminado correctamente.")
        except InventoryError as error:
            messagebox.showerror("No se pudo eliminar", str(error))

    def _stock_movement(self) -> None:
        product_id = self._selected_id()
        if product_id is None:
            return
        product = next((p for p in self.service.list_products() if p.id == product_id), None)
        if product is None:
            messagebox.showerror("Producto no encontrado", "Actualiza la tabla e inténtalo de nuevo.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Registrar movimiento de inventario")
        dialog.transient(self.root)
        dialog.grab_set()
        frame = ttk.Frame(dialog, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=f"{product.name}  ·  Existencias actuales: {product.quantity}",
                  font=("Segoe UI", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        movement_type = tk.StringVar(value="entrada")
        quantity = tk.StringVar(value="1")
        notes = tk.StringVar()
        ttk.Label(frame, text="Tipo de movimiento").grid(row=1, column=0, sticky="w", pady=5, padx=(0, 12))
        ttk.Combobox(frame, textvariable=movement_type, values=("entrada", "salida"),
                     state="readonly", width=25).grid(row=1, column=1, sticky="ew", pady=5)
        ttk.Label(frame, text="Cantidad").grid(row=2, column=0, sticky="w", pady=5, padx=(0, 12))
        ttk.Entry(frame, textvariable=quantity).grid(row=2, column=1, sticky="ew", pady=5)
        ttk.Label(frame, text="Observaciones").grid(row=3, column=0, sticky="w", pady=5, padx=(0, 12))
        ttk.Entry(frame, textvariable=notes).grid(row=3, column=1, sticky="ew", pady=5)

        def save_movement() -> None:
            try:
                new_stock = self.service.adjust_stock(product_id, movement_type.get(), quantity.get(), notes.get())
                dialog.destroy()
                self.refresh_all()
                self.status_var.set(f"Movimiento registrado. Nuevas existencias: {new_stock}.")
            except InventoryError as error:
                messagebox.showerror("No se pudo registrar el movimiento", str(error), parent=dialog)

        buttons = ttk.Frame(frame)
        buttons.grid(row=4, column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(buttons, text="Cancelar", command=dialog.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="Registrar", style="Accent.TButton", command=save_movement).pack(side="right")
        frame.columnconfigure(1, weight=1)
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{max(x, 0)}+{max(y, 0)}")
