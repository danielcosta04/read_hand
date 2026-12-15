@echo off
cd /d "%~dp0"
.venv\Scripts\python -m pip install pyinstaller || goto erro
.venv\Scripts\python -m PyInstaller --noconfirm --onefile --noconsole --collect-all mediapipe --name DetectorDeMao mao.py || goto erro
if exist mao.task copy /y mao.task dist\
echo Pronto: dist\DetectorDeMao.exe
pause
exit /b
:erro
echo Falhou. Rode 1_instalar.bat antes.
pause
