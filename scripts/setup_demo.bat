@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0..\backend"

if not exist .env (
    copy .env.example .env >nul
    echo 已生成 backend\.env，请先修改 DATABASE_URL 中的 MySQL 账号密码，然后重新运行本脚本。
    exit /b 1
)

if not exist .venv\Scripts\python.exe (
    echo 创建后端虚拟环境...
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
)

echo 创建数据库并执行迁移...
.venv\Scripts\python.exe ..\tools\init_demo_db.py
if errorlevel 1 exit /b 1

if "%~1"=="--reset" (
    echo 清空旧数据并写入新的演示数据...
    .venv\Scripts\python.exe ..\tools\seed_demo.py --force
) else (
    echo 写入演示数据...
    .venv\Scripts\python.exe ..\tools\seed_demo.py
)
if errorlevel 1 exit /b 1

echo.
echo 初始化完成。启动方式：
echo   后端：cd backend ^&^& .venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
echo   前端：cd frontend ^&^& npm install ^&^& npm run dev
endlocal
