@echo off
chcp 65001 >nul
echo ========================================
echo   Starting Simple RAG Services...
echo ========================================
echo.

REM 设置项目路径和虚拟环境
set PROJECT_DIR=%~dp0
set VENV=%PROJECT_DIR%venv\Scripts
set PYTHON=%VENV%\python.exe
set CELERY=%VENV%\celery.exe

REM ========== 1. 检查Docker Redis ==========
docker ps --filter "name=simple-rag-redis" --format "{{.Status}}" | findstr "Up" >nul 2>&1
if "%ERRORLEVEL%"=="0" (
    echo [OK] Redis container is running
) else (
    echo [..] Starting Redis container...
    docker start simple-rag-redis >nul 2>&1
    if "%ERRORLEVEL%"=="0" (
        echo [OK] Redis container started
    ) else (
        echo [..] Creating Redis container...
        docker run -d --name simple-rag-redis -p 6379:6379 redis:latest
    )
    timeout /t 2 /nobreak >nul
)

REM ========== 2. 启动Celery Worker ==========
echo [..] Starting Celery Worker...
start "Celery Worker" cmd /k "cd /d %PROJECT_DIR% && "%CELERY%" -A celery_app worker --loglevel=info --pool=solo --without-mingle --without-gossip --without-heartbeat"
timeout /t 3 /nobreak >nul
echo [OK] Celery Worker started

REM ========== 3. 启动FastAPI ==========
echo [..] Starting FastAPI Server...
start "FastAPI Server" cmd /k "cd /d %PROJECT_DIR% && "%PYTHON%" main.py"
echo [OK] FastAPI Server started

echo.
echo ========================================
echo   All services started!
echo ========================================
echo   Redis         : docker (simple-rag-redis)
echo   Celery Worker : check "Celery Worker" window
echo   FastAPI       : http://localhost:8000
echo   API Docs      : http://localhost:8000/docs
echo   Frontend      : http://localhost:5175
echo ========================================
echo.
echo Press any key to stop Celery and FastAPI...
pause >nul

echo.
echo Stopping services...
taskkill /FI "WINDOWTITLE eq Celery Worker*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq FastAPI Server*" /F >nul 2>&1
echo Done!
