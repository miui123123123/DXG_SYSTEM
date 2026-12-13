@echo off
chcp 437 >nul
setlocal enabledelayedexpansion
title DXG MASTER
color 0E

:: Force change to script directory
pushd "%~dp0"
cd /d "%CD%"

:: ============================================================
:: SETUP
:: ============================================================
set "ROOT=%CD%"
set "LOGDIR=%ROOT%\DIAGNOSTICS"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"

set "ENV_LOG=%LOGDIR%\ENVIRONMENT.TXT"
set "BUILD_LOG=%LOGDIR%\BUILD.TXT"
set "RUN_LOG=%LOGDIR%\RUN.TXT"
set "ERROR_LOG=%LOGDIR%\ERRORS.TXT"

:: Clear logs
> "%ENV_LOG%" echo.
> "%BUILD_LOG%" echo.
> "%RUN_LOG%" echo.
> "%ERROR_LOG%" echo.

cls
echo ============================================================
echo   DXG MASTER
echo ============================================================
echo.
echo   Folder: %ROOT%
echo   Time:   %DATE% %TIME%
echo.

:: ============================================================
:: MENU
:: ============================================================
echo ============================================================
echo   MENU
echo ============================================================
echo.
echo     [1] Check environment
echo     [2] Build EXE
echo     [3] Run EXE
echo     [4] Do EVERYTHING
echo     [0] Exit
echo.
set /p CHOICE="Enter choice: "

if "%CHOICE%"=="0" goto :done

:: ============================================================
:: ENVIRONMENT
:: ============================================================
echo.
echo ============================================================
echo   ENVIRONMENT CHECK
echo ============================================================
echo.

echo === DXG ENVIRONMENT === > "%ENV_LOG%"
echo Date: %DATE% %TIME% >> "%ENV_LOG%"
echo Folder: %ROOT% >> "%ENV_LOG%"
echo. >> "%ENV_LOG%"

echo [*] Python...
where python >nul 2>&1
if errorlevel 1 (
    echo   [X] Python NOT in PATH
    echo Python: NOT FOUND >> "%ENV_LOG%"
) else (
    for /f "delims=" %%P in ('where python') do (
        echo   [OK] %%P
        echo Python: %%P >> "%ENV_LOG%"
    )
    python --version >> "%ENV_LOG%" 2>&1
    python --version
)

echo.
echo [*] pip...
python -m pip --version >> "%ENV_LOG%" 2>&1
echo   [OK] pip checked

echo.
echo [*] PyInstaller...
python -m PyInstaller --version > "%TEMP%\pyi.txt" 2>&1
set /p PYI=<"%TEMP%\pyi.txt"
if "!PYI!"=="" (
    echo   [X] PyInstaller NOT installed
    echo PyInstaller: NOT INSTALLED >> "%ENV_LOG%"
) else (
    echo   [OK] PyInstaller: !PYI!
    echo PyInstaller: !PYI! >> "%ENV_LOG%"
)

echo.
echo [*] PySide6...
python -c "import PySide6; print(PySide6.__version__)" > "%TEMP%\ps.txt" 2>&1
set /p PS=<"%TEMP%\ps.txt"
if "!PS!"=="" (
    echo   [X] PySide6 NOT installed
    echo PySide6: NOT INSTALLED >> "%ENV_LOG%"
) else (
    echo   [OK] PySide6: !PS!
    echo PySide6: !PS! >> "%ENV_LOG%"
)

echo.
echo [*] Files...
for %%F in (
    "launch_gui_pro.py"
    "greaper.py"
    "dxg_loader.py"
    "src\gui_pro\main_window.py"
    "src\gui_pro\error_handler.py"
) do (
    if exist "%%~F" (
        echo   [OK] %%~F
    ) else (
        echo   [X] %%~F
    )
)

echo.
echo Environment saved: %ENV_LOG%
echo.

if "%CHOICE%"=="1" goto :done

:: ============================================================
:: BUILD
:: ============================================================
if "%CHOICE%"=="3" goto :run_only

echo.
echo ============================================================
echo   BUILDING
echo ============================================================
echo.
echo   This takes 5-15 minutes...
echo.

echo === BUILD LOG === > "%BUILD_LOG%"
echo Started: %DATE% %TIME% >> "%BUILD_LOG%"
echo. >> "%BUILD_LOG%"

if exist "build" rmdir /s /q "build" >nul 2>&1
if exist "dist" rmdir /s /q "dist" >nul 2>&1
if exist "DXG.spec" del /q "DXG.spec" >nul 2>&1

python -m PyInstaller --onedir --name "DXG" --console --noconfirm --clean --add-data "greaper.py;." --add-data "dxg_loader.py;." --add-data "launch_gui_pro.py;." --add-data "src;src" --add-data "app;app" --hidden-import=gui_pro --hidden-import=gui_pro.error_handler --hidden-import=gui_pro.main_window --hidden-import=gui_pro.menu_bar --hidden-import=gui_pro.toolbar --hidden-import=gui_pro.ultimate --hidden-import=gui_pro.license --hidden-import=gui_pro.security --hidden-import=customtkinter --hidden-import=tkinter --hidden-import=frida --hidden-import=capstone --hidden-import=keystone --hidden-import=rich --hidden-import=pefile --hidden-import=psutil --hidden-import=PIL --hidden-import=darkdetect --hidden-import=PySide6 --hidden-import=PySide6.QtCore --hidden-import=PySide6.QtGui --hidden-import=PySide6.QtWidgets --hidden-import=PySide6.QtSvg --collect-all customtkinter --collect-all PySide6 launch_gui_pro.py >> "%BUILD_LOG%" 2>&1

set BUILD_CODE=!errorlevel!
echo.
echo Build exit code: !BUILD_CODE!
echo Build exit code: !BUILD_CODE! >> "%BUILD_LOG%"

if exist "dist\DXG\DXG.exe" (
    echo.
    echo   [OK] DXG.exe BUILT!
    echo.
    if exist "app" xcopy /E /I /Q /Y "app" "dist\DXG\app" >nul 2>&1
    if exist "src" xcopy /E /I /Q /Y "src" "dist\DXG\src" >nul 2>&1
    if exist "greaper.py" copy /Y "greaper.py" "dist\DXG\" >nul 2>&1
    if exist "dxg_loader.py" copy /Y "dxg_loader.py" "dist\DXG\" >nul 2>&1
    if exist "launch_gui_pro.py" copy /Y "launch_gui_pro.py" "dist\DXG\" >nul 2>&1
    
    echo Copying Python DLL...
    for /f "delims=" %%P in ('where python 2^>nul') do (
        for %%D in ("%%P") do (
            if exist "%%~dpDpython3*.dll" (
                for %%F in ("%%~dpDpython3*.dll") do (
                    if not exist "dist\DXG\_internal\%%~nxF" copy /Y "%%~fF" "dist\DXG\_internal\" >nul 2>&1
                )
                for %%F in ("%%~dpDvcruntime*.dll") do (
                    if not exist "dist\DXG\_internal\%%~nxF" copy /Y "%%~fF" "dist\DXG\_internal\" >nul 2>&1
                )
            )
        )
    )
    
    copy /Y "%~f0" "dist\DXG\MASTER.bat" >nul 2>&1
) else (
    echo   [X] BUILD FAILED
    echo.
    echo   Last 30 lines of build log:
    echo   --------------------------------------------------------
    powershell -Command "Get-Content '%BUILD_LOG%' -Tail 30"
    echo   --------------------------------------------------------
)

if "%CHOICE%"=="2" goto :done

:: ============================================================
:: RUN
:: ============================================================
:run_only
echo.
echo ============================================================
echo   RUNNING
echo ============================================================
echo.

set "TARGET="
if exist "dist\DXG\DXG.exe" set "TARGET=%ROOT%\dist\DXG\DXG.exe"
if exist "DXG_Portable\DXG.exe" set "TARGET=%ROOT%\DXG_Portable\DXG.exe"
if exist "DXG.exe" set "TARGET=%ROOT%\DXG.exe"

if "!TARGET!"=="" (
    echo   [X] Cannot find DXG.exe
    goto :done
)

echo   Running: !TARGET!
echo.

echo === RUN LOG === > "%RUN_LOG%"
echo Started: %DATE% %TIME% >> "%RUN_LOG%"
echo EXE: !TARGET! >> "%RUN_LOG%"
echo. >> "%RUN_LOG%"

for %%D in ("!TARGET!") do pushd "%%~dpD"

"!TARGET!" > "%TEMP%\run_out.txt" 2> "%TEMP%\run_err.txt"
set RUN_CODE=!errorlevel!

popd

echo Run exit code: !RUN_CODE! >> "%RUN_LOG%"
echo. >> "%RUN_LOG%"
echo --- STDOUT --- >> "%RUN_LOG%"
type "%TEMP%\run_out.txt" >> "%RUN_LOG%" 2>&1
echo. >> "%RUN_LOG%"
echo --- STDERR --- >> "%RUN_LOG%"
type "%TEMP%\run_err.txt" >> "%RUN_LOG%" 2>&1

copy /Y "%RUN_LOG%" "%ROOT%\RUN_LOG.TXT" >nul 2>&1

echo.
echo   Exit code: !RUN_CODE!
echo.
echo   --- OUTPUT ---
type "%TEMP%\run_out.txt"
echo.
echo   --- ERRORS ---
type "%TEMP%\run_err.txt"

echo.
echo === ERRORS REPORT === > "%ERROR_LOG%"
findstr /I /C:"error" /C:"exception" /C:"traceback" /C:"failed" /C:"cannot" "%TEMP%\run_out.txt" >> "%ERROR_LOG%" 2>&1
findstr /I /C:"error" /C:"exception" /C:"traceback" /C:"failed" /C:"cannot" "%TEMP%\run_err.txt" >> "%ERROR_LOG%" 2>&1

copy /Y "%ERROR_LOG%" "%ROOT%\ERROR_LOG.TXT" >nul 2>&1

for %%A in ("%ERROR_LOG%") do set ESZ=%%~zA
if !ESZ! GTR 50 (
    echo.
    echo   Opening ERROR_LOG.TXT...
    start "" notepad "%ERROR_LOG%"
)

:: ============================================================
:: DONE
:: ============================================================
:done
echo.
echo ============================================================
echo   DONE
echo ============================================================
echo.
echo   Logs saved in: %LOGDIR%
echo     ENVIRONMENT.TXT
echo     BUILD.TXT
echo     RUN.TXT
echo     ERRORS.TXT
echo.
echo   Copies in root:
echo     RUN_LOG.TXT
echo     ERROR_LOG.TXT
echo.
echo   This window stays OPEN.
echo.

popd

pause
exit /b 0
