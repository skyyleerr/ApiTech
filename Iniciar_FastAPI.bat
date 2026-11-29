@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (
  echo No se encontro .venv. Instala primero los requisitos.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
python -m uvicorn sensor_api.app:app --host 127.0.0.1 --port 8080
pause
