@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo Set up .venv first. See mechanical\README.md.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" mechanical\src\previews.py
if errorlevel 1 (
    echo Preview build failed. See details above.
    pause
    exit /b 1
)
start "" "mechanical\build\index.html"
