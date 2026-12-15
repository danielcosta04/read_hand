@echo off
cd /d "%~dp0"
.venv\Scripts\python mao.py
if errorlevel 1 pause
