@echo off
chcp 65001 >nul
cd /d "%~dp0..\frontend"
echo [构建] 前端打包中...

if not exist "node_modules" (
    echo [安装] 首次构建，安装依赖...
    call npm install
)

call npm run build

if %errorlevel% neq 0 (
    echo [错误] 前端构建失败
    pause
    exit /b 1
)

echo [成功] 前端已构建到 frontend\dist
