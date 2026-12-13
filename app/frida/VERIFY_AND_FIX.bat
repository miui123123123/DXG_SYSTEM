@echo off
chcp 65001 >nul
title DXG — Verify frida-server.exe
color 0E
cls

echo ╔══════════════════════════════════════════════════════════╗
echo ║   DXG — Frida Server Verifier                            ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

:: ============================================
:: STEP 1: Check current state
:: ============================================
echo [1/5] Current folder contents:
echo.
dir /b
echo.

:: ============================================
:: STEP 2: Check if frida.xz exists
:: ============================================
if not exist "frida.xz" (
    if exist "frida-server.exe" (
        echo [+] frida.xz not needed - frida-server.exe exists
        goto :verify_exe
    )
    echo [!] Neither frida.xz nor frida-server.exe found!
    echo     Download from: https://github.com/frida/frida/releases
    pause
    exit /b 1
)

echo [2/5] Found frida.xz
echo.

:: ============================================
:: STEP 3: Check if 7-Zip is installed
:: ============================================
set SEVENZIP=""
if exist "C:\Program Files\7-Zip\7z.exe" set SEVENZIP="C:\Program Files\7-Zip\7z.exe"
if exist "C:\Program Files (x86)\7-Zip\7z.exe" set SEVENZIP="C:\Program Files (x86)\7-Zip\7z.exe"

if %SEVENZIP%=="" (
    echo [!] 7-Zip not found!
    echo.
    echo     Please install 7-Zip first:
    echo     https://www.7-zip.org/download.html
    echo.
    echo     Or use WinRAR to extract frida.xz manually:
    echo     Right-click frida.xz -^> Extract Here
    echo.
    pause
    exit /b 1
)

echo [3/5] Extracting frida.xz with 7-Zip...
echo.

:: Delete old files first
if exist "frida-server.exe" del /q "frida-server.exe"
if exist "frida-server-*.exe" del /q "frida-server-*.exe"

:: Extract
%SEVENZIP% x frida.xz -y >nul 2>&1
if errorlevel 1 (
    echo [!] Extraction failed!
    pause
    exit /b 1
)

echo [+] Extracted. Files now:
dir /b frida-server*
echo.

:: ============================================
:: STEP 4: Rename to frida-server.exe
:: ============================================
echo [4/5] Renaming to frida-server.exe...

:: Find extracted file (could be any name)
for %%f in (frida-server-*.exe) do (
    if not "%%f"=="frida-server.exe" (
        move /Y "%%f" "frida-server.exe" >nul 2>&1
    )
)

:verify_exe
:: ============================================
:: STEP 5: Verify size
:: ============================================
echo.
echo [5/5] Verifying frida-server.exe...
echo.

if not exist "frida-server.exe" (
    echo [!] ERROR: frida-server.exe not found
    pause
    exit /b 1
)

:: Get file size
for %%A in (frida-server.exe) do set SIZE=%%~zA
set /a SIZE_MB=%SIZE%/1048576

echo   File: frida-server.exe
echo   Size: %SIZE_MB% MB (%SIZE% bytes)
echo.

:: Check size ranges
if %SIZE% LSS 1000000 (
    echo   [✗] FILE TOO SMALL - extraction failed!
    echo   Expected: ~50-100 MB
    echo   Got:      %SIZE_MB% MB
    echo.
    echo   Deleting broken file...
    del /q frida-server.exe
    echo.
    echo   Please re-extract manually:
    echo   Right-click frida.xz -^> 7-Zip -^> Extract Here
    pause
    exit /b 1
)

if %SIZE_MB% LSS 40 (
    echo   [!] File is small (%SIZE_MB% MB). Might be corrupted.
    echo   Expected: 50-100 MB
) else if %SIZE_MB% GTR 150 (
    echo   [!] File is large (%SIZE_MB% MB). Unusual.
    echo   Expected: 50-100 MB
) else (
    echo   [✓] Size looks correct! (%SIZE_MB% MB)
)

:: ============================================
:: STEP 6: Verify it's a valid PE executable
:: ============================================
echo.
echo [*] Checking file format...

:: Read first 2 bytes (should be "MZ")
set /p FIRST_BYTES=<nul
for /f "tokens=*" %%a in ('powershell -Command "(Get-Content -Path 'frida-server.exe' -Encoding Byte -TotalCount 2) -join ','" 2^>nul') do set FIRST_BYTES=%%a

if "%FIRST_BYTES%"=="77,90" (
    echo   [✓] Valid PE executable (MZ header)
) else (
    echo   [!] Warning: not a standard PE file
    echo   First bytes: %FIRST_BYTES%
)

:: ============================================
:: STEP 7: Try to run --version
:: ============================================
echo.
echo [*] Testing execution (frida-server --version)...
echo.

frida-server.exe --version 2>nul
if errorlevel 1 (
    echo   [!] Could not run --version
    echo   This might be normal (frida-server is a server, not CLI)
    echo.
    echo   Trying another check...
    frida-server.exe -h 2>nul | findstr /i "frida" >nul
    if errorlevel 1 (
        echo   [!] File might not be frida-server
    ) else (
        echo   [✓] File responds
    )
) else (
    echo   [✓] File runs!
)

:: ============================================
:: FINAL
:: ============================================
echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║   VERIFICATION COMPLETE                                  ║
echo ╚══════════════════════════════════════════════════════════╝
echo.
echo   File: frida-server.exe
echo   Size: %SIZE_MB% MB
echo   Path: %cd%\frida-server.exe
echo.
echo   Status: READY
echo.
echo   You can now run: run_gui.bat
echo.
pause
