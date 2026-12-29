<div align="center">
  <img src="docs/assets/banner-inventario.svg" alt="Inventario Fácil — control de productos, existencias y movimientos" width="100%">

  <p><strong>Control sencillo de inventario para pequeños negocios y emprendimientos.</strong></p>

  <p>
    <a href="https://github.com/fenixrage/Proyecto-ACA-Inventario/releases"><img src="https://img.shields.io/badge/Descargar-Windows-2563EB?style=for-the-badge&logo=windows&logoColor=white" alt="Descargar para Windows"></a>
    <a href="https://github.com/fenixrage/Proyecto-ACA-Inventario"><img src="https://img.shields.io/badge/Código-Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Código Python"></a>
    <a href="https://github.com/fenixrage/Proyecto-ACA-Inventario/issues"><img src="https://img.shields.io/badge/Soporte-GitHub%20Issues-475569?style=for-the-badge&logo=github" alt="Soporte"></a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
    <img src="https://img.shields.io/badge/Interfaz-Tkinter-0F766E" alt="Tkinter">
    <img src="https://img.shields.io/badge/Base%20de%20datos-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
    <img src="https://img.shields.io/badge/Plataforma-Windows%2010%20%7C%2011-0078D4?logo=windows&logoColor=white" alt="Windows 10 y 11">
  </p>

  <p>
    <a href="#funcionalidades">Funcionalidades</a> ·
    <a href="#instalación">Instalación</a> ·
    <a href="docs/GUIA_DE_USO.md">Guía de uso</a> ·
    <a href="#desarrollo">Desarrollo</a>
  </p>
</div>

---

## Conoce Inventario Fácil

**Inventario Fácil** es una aplicación de escritorio que ayuda a organizar productos y controlar sus existencias desde un computador Windows. Está pensada para pequeños negocios, emprendimientos y personas que necesitan una herramienta directa para registrar artículos, actualizar cantidades y consultar los movimientos del inventario.

La aplicación trabaja con una base de datos SQLite almacenada localmente. No requiere una cuenta, conexión permanente a Internet ni un servidor para sus operaciones habituales.

## Vista previa

<div align="center">
  <img src="docs/capturas/interfaz-principal.webp" alt="Ventana principal de Inventario Fácil con el catálogo de productos" width="94%">
  <p><em>Catálogo de productos, búsqueda, resumen de existencias y acciones principales.</em></p>
</div>

<div align="center">
  <img src="docs/capturas/historial-movimientos.webp" alt="Historial de entradas y salidas del inventario" width="94%">
  <p><em>Historial de movimientos con cantidades anteriores y nuevas.</em></p>
</div>

## Funcionalidades

| Área | Qué permite hacer |
|---|---|
| Catálogo | Crear, consultar, editar y eliminar productos. |
| Búsqueda | Filtrar por nombre, código o categoría. |
| Existencias | Consultar cantidades disponibles y configurar un nivel mínimo. |
| Alertas | Identificar productos con existencias iguales o inferiores al mínimo. |
| Movimientos | Registrar entradas y salidas con cantidad y observaciones. |
| Historial | Consultar cuándo se hizo cada movimiento y cómo cambió la cantidad. |
| Perecederos | Registrar fecha de vencimiento y distinguir productos vencidos. |
| Resumen | Visualizar productos registrados, unidades disponibles y alertas. |

Al eliminar un producto, sus movimientos históricos se conservan para mantener la trazabilidad de las operaciones.

## Instalación

### Opción 1: usar la aplicación para Windows

1. Abre la sección [Releases](https://github.com/fenixrage/Proyecto-ACA-Inventario/releases).
2. Descarga el archivo ZIP de la versión más reciente.
3. Descomprime el paquete en una carpeta local.
4. Conserva completa la carpeta `InventarioFacil` y sus archivos de soporte.
5. Ejecuta `InventarioFacil.exe`.

**No necesitas instalar Python** para utilizar la versión compilada. No muevas el ejecutable fuera de la carpeta extraída ni distribuyas únicamente el `.exe`.

> **Importante:** utiliza el paquete publicado en la sección oficial de Releases. Antes de trabajar con información real, abre la aplicación y comprueba que pueda crear registros y conservarlos al reiniciarse.

### Opción 2: ejecutar desde el código fuente

Requisitos:

- Windows 10 u 11 de 64 bits.
- Python 3.14 de 64 bits con Tkinter disponible.
- Git para clonar el repositorio.

Clona el proyecto y entra en su carpeta:

```powershell
git clone https://github.com/fenixrage/Proyecto-ACA-Inventario.git
cd Proyecto-ACA-Inventario
```

Crea y activa un entorno virtual:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si PowerShell impide activar el entorno en la sesión actual, permite la ejecución solo durante esa sesión y vuelve a activarlo:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Instala las herramientas del proyecto e inicia la aplicación:

```powershell
python -m pip install -r requirements.txt
python app.py
```

También puedes ejecutar `run.bat` desde la carpeta del proyecto después de crear el entorno virtual.

## Guía rápida

1. **Registrar:** en la pestaña *Productos*, pulsa *Nuevo producto* y completa el nombre, código, categoría, precio, existencias y mínimo.
2. **Elegir tipo:** selecciona *Estándar* o *Perecedero*. Para los perecederos, indica la fecha con formato `AAAA-MM-DD`.
3. **Buscar:** escribe parte del nombre, código o categoría en el campo de búsqueda. Activa *Solo existencias bajas* para filtrar alertas.
4. **Editar:** selecciona una fila y pulsa *Editar*, o haz doble clic sobre el producto.
5. **Registrar movimientos:** selecciona un producto y pulsa *Registrar entrada o salida*. Indica el tipo, la cantidad y, si lo deseas, una observación.
6. **Consultar historial:** abre la pestaña *Movimientos* para revisar las operaciones registradas.
7. **Eliminar:** selecciona el producto y confirma la eliminación. Sus movimientos anteriores permanecerán en el historial.

La guía completa se encuentra en [`docs/GUIA_DE_USO.md`](docs/GUIA_DE_USO.md).

## Datos y privacidad

La base de datos se crea automáticamente en la carpeta de datos del usuario de Windows:

```text
%LOCALAPPDATA%\InventarioFacil\inventario.db
```

Cada computador mantiene su propia base local. Los datos **no se sincronizan automáticamente** entre equipos y no se envían a un servicio remoto.

Para respaldar la información, cierra la aplicación y copia el archivo `inventario.db` a una ubicación segura. No subas al repositorio bases de datos que contengan información real de un negocio, clientes o proveedores.

## Desarrollo

### Tecnologías

- **Python 3.14:** lenguaje de programación.
- **Tkinter/ttk:** interfaz gráfica de escritorio.
- **SQLite (`sqlite3`):** persistencia local.
- **`unittest`:** pruebas automatizadas.
- **PyInstaller:** empaquetado para Windows.

La aplicación utiliza la biblioteca estándar de Python durante su ejecución. PyInstaller se instala para construir la distribución de Windows.

### Arquitectura

```text
Proyecto-ACA-Inventario/
├── app.py
├── inventario/
│   ├── database/       # Conexiones e inicialización SQLite
│   ├── exceptions/     # Excepciones del dominio
│   ├── interfaces/     # Contratos mediante Protocol
│   ├── models/         # Entidades y jerarquía de productos
│   ├── repositories/   # Consultas y persistencia
│   ├── services/       # Reglas de negocio y validaciones
│   └── views/          # Interfaz gráfica con Tkinter
├── sql/
│   └── schema.sql
├── tests/
├── docs/
│   ├── assets/
│   ├── capturas/
│   ├── GUIA_DE_USO.md
│   └── diagrama_clases.md
├── requirements.txt
├── build_exe.bat
└── README.md
```

### Principios de programación orientada a objetos

- **Encapsulamiento:** las propiedades de las entidades validan sus datos.
- **Abstracción:** `InventoryItem` define el comportamiento común de los productos.
- **Herencia:** `StandardProduct` y `PerishableProduct` especializan `InventoryItem`.
- **Polimorfismo:** cada tipo de producto determina su estado de existencias mediante su propia implementación de `stock_status()`.
- **Bajo acoplamiento:** `InventoryService` depende del contrato `ProductRepositoryProtocol`; la interfaz no realiza consultas SQL directamente.

El diagrama de clases está en [`docs/diagrama_clases.md`](docs/diagrama_clases.md).

### Ejecutar las pruebas

Desde la raíz del proyecto:

```powershell
python -m unittest discover -s tests -v
```

La suite incluida contiene pruebas de creación y búsqueda, códigos duplicados, entradas y salidas, prevención de existencias negativas, actualización, eliminación, productos perecederos y mensajes de estado.

### Construir el ejecutable

Con el entorno virtual activo:

```powershell
python -m pip install -r requirements.txt
.\build_exe.bat
```

El resultado se genera en:

```text
dist\InventarioFacil\InventarioFacil.exe
```

Distribuye la carpeta completa `dist\InventarioFacil`. Antes de publicar una nueva versión, verifica el ejecutable en otro computador Windows y comprueba que la base local se cree y conserve información después de cerrar y volver a abrir la aplicación.

## Excepciones y validaciones

La aplicación define excepciones propias para comunicar errores de dominio:

- `ValidationError`: datos que no cumplen las reglas.
- `DuplicateSKUError`: código de producto duplicado.
- `ProductNotFoundError`: producto que ya no existe.
- `InsufficientStockError`: salida superior a las existencias disponibles.
- `PersistenceError`: problema al guardar o consultar datos.

También controla errores nativos de conversión y de SQLite. Las operaciones de modificación de existencias registran el cambio y el movimiento dentro de una misma transacción.

## Alcance y limitaciones

- Aplicación local para un usuario/equipo a la vez.
- No incluye sincronización en la nube ni trabajo multiusuario en tiempo real.
- No reemplaza un sistema contable, de facturación o de gestión de proveedores.
- Cada computador debe mantener y respaldar sus propios datos.

## Reportar un problema

Para informar un error o proponer una mejora, abre un [GitHub Issue](https://github.com/fenixrage/Proyecto-ACA-Inventario/issues). Incluye la versión, los pasos para reproducirlo y el mensaje recibido. No adjuntes bases de datos con información privada.

## Licencia y reutilización

Este repositorio es público para consulta. Actualmente no se ha especificado una licencia de código abierto. La visibilidad pública de GitHub no otorga por sí misma permisos generales para reutilizar, modificar o redistribuir el código. Consulta a los titulares del proyecto antes de hacerlo.

---

<div align="center">
  <strong>Inventario Fácil</strong><br>
  Una herramienta sencilla para mantener el inventario organizado.
</div>
