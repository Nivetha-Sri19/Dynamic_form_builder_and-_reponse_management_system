@echo off
start "Backend" cmd /k "cd /d %~dp0backend && call run_backend.bat"
timeout /t 3 /nobreak >nul
start "Frontend" cmd /k "cd /d %~dp0frontend && call run_frontend.bat"
echo Backend and frontend terminals started.
