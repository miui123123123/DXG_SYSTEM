@echo off
title frida-server.exe Check
cls

cd /d "%~dp0"

if not exist "frida-server.exe" (
    echo [!] frida-server.exe not found
    pause
    exit /b 1
)

for %%A in (frida-server.exe) do set SIZE=%%~zA
set /a SIZE_MB=%SIZE%/1048576

echo.
echo   File: frida-server.exe
echo   Size: %SIZE_MB% MB
echo.

if %SIZE_MB% GEQ 40 if %SIZE_MB% LEQ 150 (
    echo   [OK] Size is valid (expected 40-150 MB)
) else (
    echo   [!] Size looks wrong
    echo   Expected 40-150 MB
)

echo.
pause
