@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo No se encontro el entorno .venv.
    echo Ejecuta: py -3.14 -m venv .venv
    echo Luego: .venv\Scripts\activate
    pause
    exit /b 1
)
".venv\Scripts\python.exe" app.py
if errorlevel 1 pause
endlocal
