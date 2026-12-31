@echo off
rem Broker, puente y panel juntos. Sin la placa: iniciar.bat SIMULADOR
cd /d "%~dp0"
if not exist .venv (echo Corre primero instalar.bat & pause & exit /b 1)
if "%~1"=="" (.venv\Scripts\python -m guardian todo) else (.venv\Scripts\python -m guardian todo --puerto %1)
pause
