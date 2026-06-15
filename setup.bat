@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "PYTHON_VERSION=3.13.13"
set "PYTHON_URL=https://www.python.org/ftp/python/%PYTHON_VERSION%/python-%PYTHON_VERSION%-amd64.exe"
set "PYTHON_DIR=%~dp0.python\Python313"
set "PROJECT_PYTHON=%PYTHON_DIR%\python.exe"
set "PYTHON_INSTALLER=%TEMP%\python-%PYTHON_VERSION%-amd64.exe"

echo ==========================================
echo HK Background Remover Setup
echo ==========================================

echo.
echo [1/4] Locating supported Python...
call :find_python
if not defined PYTHON_CMD (
    call :install_project_python
    if !errorlevel! neq 0 exit /b !errorlevel!
)

echo Using Python:
%PYTHON_CMD% --version
if %errorlevel% neq 0 (
    echo Failed to run Python.
    pause
    exit /b 1
)

echo.
echo [2/4] Setting up Python virtual environment...
cd /d "%~dp0backend"
if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe --version >nul 2>&1
    if !errorlevel! neq 0 (
        echo Existing virtual environment is broken. Recreating it...
        rmdir /s /q venv
    ) else (
        venv\Scripts\python.exe -c "import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)" >nul 2>&1
        if !errorlevel! neq 0 (
            echo Existing virtual environment uses an unsupported Python. Recreating it...
            rmdir /s /q venv
        )
    )
)

if not exist "venv" (
    %PYTHON_CMD% -m venv venv
    if !errorlevel! neq 0 (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created.
)

call venv\Scripts\activate

echo.
echo [3/4] Upgrading pip...
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo Failed to upgrade pip.
    pause
    exit /b 1
)

echo.
echo [4/4] Installing lightweight local dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install Python dependencies.
    pause
    exit /b 1
)

cd /d "%~dp0"
if not exist "backend\models\rembg" mkdir "backend\models\rembg"

echo.
echo ==========================================
echo Setup Complete!
echo.
echo Default model: birefnet-general-lite, a newer balanced local model downloaded on first use.
echo Ultra-light option: set RMBG_MODEL=u2netp before running.
echo.
echo If you get a DLL load error, install:
echo Microsoft Visual C++ Redistributable
echo https://aka.ms/vs/17/release/vc_redist.x64.exe
echo.
echo Run run.bat to start the application.
echo ==========================================
pause
exit /b 0

:find_python
set "PYTHON_CMD="

if exist "%PROJECT_PYTHON%" (
    "%PROJECT_PYTHON%" -c "import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD="%PROJECT_PYTHON%""
        exit /b 0
    )
)

where py >nul 2>&1
if %errorlevel% equ 0 (
    py -3.13 -c "import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=py -3.13"
        exit /b 0
    )
    py -3.12 -c "import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=py -3.12"
        exit /b 0
    )
    py -3.11 -c "import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=py -3.11"
        exit /b 0
    )
)

where python >nul 2>&1
if %errorlevel% equ 0 (
    python -c "import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=python"
        exit /b 0
    )
)

exit /b 0

:install_project_python
echo No supported Python 3.11-3.13 was found.
echo Downloading Python %PYTHON_VERSION% from python.org...

powershell -NoProfile -ExecutionPolicy Bypass -Command "try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PYTHON_URL%' -OutFile '%PYTHON_INSTALLER%' } catch { Write-Error $_; exit 1 }"
if %errorlevel% neq 0 (
    echo Failed to download Python installer.
    pause
    exit /b 1
)

echo Installing Python %PYTHON_VERSION% locally to:
echo %PYTHON_DIR%
start /wait "" "%PYTHON_INSTALLER%" /quiet InstallAllUsers=0 TargetDir="%PYTHON_DIR%" Include_launcher=0 Include_test=0 Include_pip=1 Include_tcltk=0 PrependPath=0 Shortcuts=0
if %errorlevel% neq 0 (
    echo Python installer failed.
    pause
    exit /b 1
)

if not exist "%PROJECT_PYTHON%" (
    echo Python install finished, but python.exe was not found at the expected path.
    pause
    exit /b 1
)

set "PYTHON_CMD="%PROJECT_PYTHON%""
exit /b 0
