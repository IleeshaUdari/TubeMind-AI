@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File "%~dp0launch_app.ps1"
pause
