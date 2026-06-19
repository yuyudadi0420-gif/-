@echo off
chcp 65001 >nul
echo ========================================
echo   智慧零售交易系统 启动中...
echo ========================================
echo.
echo 后端 API: http://localhost:8000
echo 前端页面: http://localhost:5173
echo API文档:  http://localhost:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo ----------------------------------------

start "后端服务" cmd /k "cd /d %~dp0backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 2 /nobreak >nul
start "前端服务" cmd /k "cd /d %~dp0frontend && npm run dev"
timeout /t 3 /nobreak >nul
start http://localhost:5173
