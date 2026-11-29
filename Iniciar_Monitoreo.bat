@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (
  echo No se encontro .venv. Crea y activa el entorno e instala requirements primero.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
echo Sincronizador de sensores iniciado. Deja esta ventana abierta.
echo Para detenerlo, pulsa Ctrl+C.
python manage.py sincronizar_sensores --continuo --intervalo 10
pause
