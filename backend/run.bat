@echo off
cd /d "%~dp0"
chcp 65001 >nul
echo [后端启动中] 请在此窗口查看日志...
..\venv\Scripts\python.exe start.py
pause
