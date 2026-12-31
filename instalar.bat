@echo off
rem Crea el entorno en .venv, instala lo necesario y corre las pruebas. No toca el Python global.
cd /d "%~dp0"
if not exist .venv (
  py -3.12 -m venv .venv || goto :falla
)
.venv\Scripts\python -m pip install --disable-pip-version-check -r requirements.txt || goto :falla
.venv\Scripts\python -m guardian preparar || goto :falla
.venv\Scripts\python -m pytest pruebas -q || goto :falla
echo.
echo Listo. Ahora pon la clave del operador:
.venv\Scripts\python -m guardian clave
pause
exit /b 0
:falla
echo Algo fallo. Copia lo que salio arriba.
pause
exit /b 1
