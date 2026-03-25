@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo [开发模式] 启动后端热重载服务...

if not exist "venv\Scripts\python.exe" (
    echo [错误] 未找到虚拟环境，请先运行 start.bat
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
pip install -q -r backend\requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 9132 --reload
