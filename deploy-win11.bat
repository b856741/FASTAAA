@echo off
setlocal EnableDelayedExpansion

echo =========================================
echo  GemioERP(TM) Deployment Script (Win11)
echo =========================================
echo.

:: Get current directory and handle paths with spaces/brackets
set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"

:: Step 1: Create Virtual Environment
echo [1/4] Checking Python Virtual Environment...
if not exist "%BACKEND%\venv" (
    echo     Creating venv...
    python -m venv "%BACKEND%\venv"
    if errorlevel 1 (
        echo [ERROR] Failed to create venv. Is Python installed?
        pause
        exit /b 1
    )
    echo     Venv created successfully.
) else (
    echo     Venv already exists.
)

:: Step 2: Install Dependencies
echo [2/4] Installing requirements...
pushd "%BACKEND%"
"venv\Scripts\pip" install --upgrade pip -q
"venv\Scripts\pip" install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install packages.
    popd
    pause
    exit /b 1
)
popd
echo     Dependencies installed.

:: Step 3: Setup Environment Variables
echo [3/4] Checking .env file...
if not exist "%BACKEND%\.env" (
    copy "%BACKEND%\.env.example" "%BACKEND%\.env" >nul
    echo     .env created from template.
) else (
    echo     .env already exists.
)

:: Step 4: Firewall Configuration
echo [4/4] Configuring Firewall (Port 8090)...
netsh advfirewall firewall delete rule name="GemioERP 8090" >nul 2>&1
netsh advfirewall firewall add rule name="GemioERP 8090" protocol=TCP dir=in localport=8090 action=allow >nul
echo     Firewall rule updated.

echo.
echo =========================================
echo  DEPLOYMENT COMPLETE
echo.
echo  To start the system:
echo    cd backend
echo    venv\Scripts\python main.py
echo =========================================
echo.
pause
