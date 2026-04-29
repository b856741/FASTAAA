@echo off
chcp 65001 >nul

set SERVICE_NAME=GemioERP
set ROOT=%~dp0
set BACKEND=%ROOT%backend
set PYTHON=%BACKEND%\venv\Scripts\python.exe
set LOG_DIR=%ROOT%logs

echo 安裝 Windows 服務：%SERVICE_NAME%
echo.

:: 確認 NSSM 存在
where nssm >nul 2>&1
if errorlevel 1 (
    echo 錯誤：找不到 nssm.exe
    echo 請先下載 NSSM：https://nssm.cc/download
    echo 並將 nssm.exe 加入 PATH
    pause
    exit /b 1
)

:: 確認 venv 已建立
if not exist "%PYTHON%" (
    echo 錯誤：找不到 venv，請先執行 deploy-win11.bat
    pause
    exit /b 1
)

:: 確認 logs 資料夾
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"

:: 安裝服務
nssm install %SERVICE_NAME% "%PYTHON%" -m uvicorn main:app --host 0.0.0.0 --port 8090
nssm set %SERVICE_NAME% AppDirectory "%BACKEND%"
nssm set %SERVICE_NAME% AppStdout "%LOG_DIR%\service.log"
nssm set %SERVICE_NAME% AppStderr "%LOG_DIR%\service_err.log"
nssm set %SERVICE_NAME% Start SERVICE_AUTO_START
nssm set %SERVICE_NAME% DisplayName "GemioERP - CoreLink AI"
nssm start %SERVICE_NAME%

echo.
echo 服務 [%SERVICE_NAME%] 已安裝並啟動
echo.
echo 管理指令：
echo   nssm start   %SERVICE_NAME%
echo   nssm stop    %SERVICE_NAME%
echo   nssm restart %SERVICE_NAME%
echo   nssm remove  %SERVICE_NAME% confirm
echo.
pause
