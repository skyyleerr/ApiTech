@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (
  echo No se encontro .venv. Ejecuta primero la instalacion del proyecto.
  pause
  exit /b 1
)
if not exist ".env" (
  echo No existe .env. Copia .env.example a .env y configura tu base de datos.
  pause
  exit /b 1
)
python preparar_multiempresa.py
if errorlevel 1 (
  pause
  exit /b 1
)
start "ApiTech FastAPI - Sensores" cmd /k ""%~dp0Iniciar_FastAPI.bat""
timeout /t 2 /nobreak >nul
start "ApiTech Django - Portal" cmd /k ""%~dp0Iniciar_Django.bat""
timeout /t 2 /nobreak >nul
start "ApiTech - Sincronizacion automatica" cmd /k ""%~dp0Iniciar_Monitoreo.bat""
echo.
echo Se abrieron tres ventanas: FastAPI, Django y sincronizacion automatica.
echo No cierres esas ventanas mientras uses el sistema.
echo Portal: http://127.0.0.1:8000/
echo API:   http://127.0.0.1:8080/docs
