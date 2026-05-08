@echo off
REM 启动 Chromium 浏览器并开启调试端口（保留已有Profile和登录状态）
REM 使用前确保已关闭所有 Chromium 窗口

set BROWSER=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe
set USER_DATA=%LOCALAPPDATA%\Google\Chrome\User Data

if not exist "%BROWSER%" (
    echo [ERROR] Chromium not found at "%BROWSER%"
    echo Please update the path in this script.
    pause
    exit /b 1
)

echo Starting Chromium with remote debugging on port 9222 ...
echo Please log in to your institution portal if needed.
echo.
start "" "%BROWSER%" --remote-debugging-port=9222 --user-data-dir="%USER_DATA%"
