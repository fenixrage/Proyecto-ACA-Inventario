# Inventario Fácil

Aplicación de escritorio para gestionar el inventario de un pequeño negocio. Está construida en Python con Tkinter y SQLite y organiza el código por capas para facilitar su mantenimiento.

## Funcionalidades

- Registro, consulta, actualización y eliminación de productos (CRUD).
- Búsqueda por nombre, SKU o categoría y filtro de stock bajo.
- Entradas y salidas de mercancía con historial de movimientos.
- Validación de datos, prevención de stock negativo y control de SKU duplicados.
- Tipos de producto estándar y perecedero con validación de fecha de vencimiento.
- Resumen de productos registrados, unidades y alertas de stock bajo.

## Tecnologías

- Python 3.14 (también puede ejecutarse en versiones compatibles de Python 3).
- Tkinter/ttk para la GUI.
- SQLite (`sqlite3`) para persistencia local.
- `unittest` para pruebas automatizadas.
- PyInstaller para empaquetar la aplicación en Windows.

## Requisitos

- Windows 10/11 de 64 bits.
- Python instalado para ejecutar desde el código fuente.
- Tkinter disponible en la instalación de Python.

## Ejecución desde código fuente

En PowerShell, desde la carpeta del proyecto:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python app.py
```

Si PowerShell bloquea la activación del entorno en la sesión actual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

La aplicación usa únicamente la biblioteca estándar para ejecutarse. PyInstaller se instala para construir el ejecutable:

```powershell
python -m pip install -r requirements.txt
```

## Base de datos

La base SQLite se crea automáticamente en `%LOCALAPPDATA%\InventarioFacil\inventario.db`. El esquema se encuentra en `sql/schema.sql`. Cada computador utiliza su propia base local; no se debe sincronizar el archivo `.db` mediante Git.

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

## Construir ejecutable de Windows

```powershell
pyinstaller --noconfirm --clean --windowed --name InventarioFacil --add-data "sql/schema.sql;sql" app.py
```

El ejecutable se genera en `dist\InventarioFacil\InventarioFacil.exe` (modo carpeta). Se recomienda probar esta carpeta completa en otro equipo Windows. Para un único archivo se puede usar `--onefile`, tras validar primero el modo carpeta.

## Estructura

```text
app.py
inventario/
  database/       Conexiones e inicialización SQLite
  exceptions/     Excepciones propias
  interfaces/     Contratos mediante Protocol
  models/         Entidades y jerarquía POO
  repositories/   Consultas SQL (DAO/Repository)
  services/       Reglas de negocio y validación
  views/          Interfaz gráfica Tkinter
sql/              Esquema de base de datos
 tests/            Pruebas automatizadas
 docs/             Documentación UML
```

## Arquitectura y principios POO

- Encapsulamiento: atributos internos y propiedades validadas en `InventoryItem`.
- Abstracción: clase abstracta `InventoryItem` y contrato `ProductRepositoryProtocol`.
- Herencia: `StandardProduct` y `PerishableProduct` extienden `InventoryItem`.
- Polimorfismo: cada subtipo implementa `stock_status()` según sus reglas.
- Bajo acoplamiento: el servicio depende de un `Protocol`; la GUI depende del servicio y no conoce SQL.
