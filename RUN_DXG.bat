@echo off
setlocal
chcp 65001 >nul
title DXG SYSTEM - GameReaper

cd /d "%~dp0"
echo ============================================================
echo   DXG SYSTEM (GameReaper) - ORIGINAL ENGINE
echo ============================================================

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Install Python 3.12.
    pause
    exit /b 1
)

echo [1/2] Installing DXG Dependencies...
python -m pip install PySide6 psutil rich requests pyelftools capstone pefile >nul 2>&1

echo [2/2] Starting DXG Original Interface...
python src\main.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] DXG crashed! Check errors above.
    pause
)
