@echo off
REM تنظیم مسیر اجرای دستورها به پوشه اصلی محل قرارگیری همین فایل
cd /d "%~dp0"
REM تنظیم کدگذاری صفحه کلید و ترمینال برای نمایش صحیح متن‌ها
chcp 65001 >nul
REM تعیین عنوان پنجره مشکی اجرای برنامه
title Todo App - Automatic Launcher

echo =======================================================
echo   Todo App - Automatic Setup and Launcher
echo =======================================================

REM بررسی اینکه آیا محیط مجازی و کتابخانه‌های پایتون از قبل نصب شده‌اند یا نه
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, sqlalchemy" >nul 2>nul
if errorlevel 1 (
    REM اگر کتابخانه‌ها آماده نبودند، محیط مجازی تازه روی این سیستم ساخته می‌شود
    echo [*] Setting up Python virtual environment and dependencies...
    python -m venv --clear .venv
    if errorlevel 1 (
        REM اگر اصلاً پایتون روی سیستم نصب نباشد پیام خطا نمایش داده می‌شود
        echo [!] Error: Python 3.10+ is not installed or not in PATH.
        pause
        exit /b 1
    )
    REM به‌روزرسانی ابزار نصب پکیج‌ها و نصب تمام پیش‌نیازها از فایل نیازمندی‌ها
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>nul
    ".venv\Scripts\pip.exe" install -r requirements.txt
    if errorlevel 1 (
        echo [!] Error installing dependencies from requirements.txt
        pause
        exit /b 1
    )
    echo [+] Environment setup complete!
)

REM اجرای اسکریپت هوشمند برای پیدا کردن پورت آزاد و باز کردن خودکار مرورگر
echo [*] Starting Todo App server...
".venv\Scripts\python.exe" run.py
REM نگه داشتن پنجره ترمینال بعد از بسته شدن سرور برای دیدن پیام‌های احتمالی
pause
