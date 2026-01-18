@echo off
chcp 65001 > nul
echo ---------------------------------------------------
echo 正在啟動部落格系統... (Starting Blog System...)
echo 紅色警告文字是正常的開發模式提示，請不用擔心。
echo (The red warning text is normal for dev mode.)
echo.
echo 正在自動開啟瀏覽器...
echo ---------------------------------------------------
cd /d "%~dp0"
call venv\Scripts\activate
timeout /t 3 > nul
start http://127.0.0.1:5000
python app.py
pause
