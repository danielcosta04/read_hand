@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv || goto erro
.venv\Scripts\python -m pip install -r requirements.txt || goto erro
echo Instalado. Agora abra 2_abrir.bat
pause
exit /b
:erro
echo Falhou. Confira se o Python 3.12 esta instalado.
pause
