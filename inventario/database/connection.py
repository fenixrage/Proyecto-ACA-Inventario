"""Administración de conexiones SQLite y ubicación de datos locales."""

from __future__ import annotations

import os
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


def get_resource_path(relative_path: str) -> Path:
    """Resuelve recursos en ejecución normal y dentro de PyInstaller."""
    bundle_root = getattr(sys, "_MEIPASS", None)
    base_path = Path(bundle_root) if bundle_root else Path(__file__).resolve().parents[2]
    return base_path / relative_path


class DatabaseManager:
    """Centraliza las conexiones SQLite y la inicialización del esquema."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            data_root = Path(os.environ.get("LOCALAPPDATA", Path.home()))
            data_dir = data_root / "InventarioFacil"
            data_dir.mkdir(parents=True, exist_ok=True)
            self.db_path = data_dir / "inventario.db"
        else:
            self.db_path = Path(db_path)
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        schema_path = get_resource_path("sql/schema.sql")
        if not schema_path.is_file():
            raise FileNotFoundError(f"No se encontró el esquema SQL: {schema_path}")
        schema = schema_path.read_text(encoding="utf-8")
        with self.connection() as connection:
            connection.executescript(schema)
