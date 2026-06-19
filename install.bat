@echo off
chcp 65001 >nul
echo ========================================
echo   智慧零售交易系统 - 安装依赖
echo ========================================
echo.

echo [1/3] 安装 Python 后端依赖...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo 错误: Python 依赖安装失败，请确保已安装 Python 3.9+
    pause
    exit /b 1
)
cd ..

echo.
echo [2/3] 安装 Node.js 前端依赖...
cd frontend
npm install
if errorlevel 1 (
    echo 错误: Node.js 依赖安装失败，请确保已安装 Node.js 18+
    pause
    exit /b 1
)
cd ..

echo.
echo [3/3] 导入示例数据...
cd backend
python seed_data.py
cd ..

echo.
echo ========================================
echo   安装完成！运行 start.bat 启动系统
echo ========================================
pause
