@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo No se encontro el entorno .venv. Crea el entorno primero.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --name InventarioFacil --add-data "sql\schema.sql;sql" app.py
if errorlevel 1 goto error
echo.
echo Ejecutable creado en dist\InventarioFacil\InventarioFacil.exe
echo Copia y distribuye la carpeta completa InventarioFacil.
pause
exit /b 0
:error
echo Ocurrio un error al construir el ejecutable.
pause
exit /b 1
