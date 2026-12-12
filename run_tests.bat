@echo off
REM رفتن به پوشه اصلی پروژه پیش از اجرای آزمون‌ها
cd /d "%~dp0"
REM تنظیم کدگذاری خروجی ترمینال
chcp 65001 >nul
REM تعیین عنوان پنجره اجرای خودکار آزمون‌ها
title Todo App - Automated Regression Test Suite

echo =======================================================
echo   Todo App - Running Automated Regression Tests
echo =======================================================

REM اجرای تمام بیست آزمون خودکار با نمایش جزئیات هر آزمون
".venv\Scripts\python.exe" -m pytest -v
REM بررسی نتیجه آزمون‌ها؛ در صورت شکست هر آزمون، پیام خطا چاپ می‌شود
if errorlevel 1 (
    echo.
    echo [!] Regression tests FAILED! Please fix errors before committing.
    pause
    exit /b 1
)

REM نمایش پیام موفقیت در صورت پاس شدن تمام آزمون‌ها
echo.
echo [+] All unit, integration, and persistence tests PASSED!
pause
