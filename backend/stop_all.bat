@echo off
echo Stopping Simple RAG Services...
echo.

REM 停止Python进程（FastAPI和Celery）
echo Stopping FastAPI and Celery...
taskkill /FI "WINDOWTITLE eq FastAPI Server*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Celery Worker*" /F >nul 2>&1

REM 如果需要停止Redis（通常保持运行）
REM taskkill /IM redis-server.exe /F >nul 2>&1

echo.
echo Done! All services stopped.
pause
