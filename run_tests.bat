@echo off
cd /d "%~dp0"
chcp 65001 >nul
title Todo App - Automated Regression Test Suite (Sprint 2 Action Item)

echo =======================================================
echo   Todo App - Running Automated Regression Tests
echo =======================================================

".venv\Scripts\python.exe" -m pytest -v
if errorlevel 1 (
    echo.
    echo [!] Regression tests FAILED! Please fix errors before committing.
    pause
    exit /b 1
)

echo.
echo [+] All unit, integration, and persistence tests PASSED!
pause
