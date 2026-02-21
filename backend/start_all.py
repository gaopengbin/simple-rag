"""
一键启动 Simple RAG 所有服务
用法：python start_all.py
"""
import subprocess
import sys
import time
import os
import signal

processes = []

def check_redis():
    """检查Redis是否运行"""
    try:
        import redis
        client = redis.Redis(host='localhost', port=6379, db=0)
        client.ping()
        print("✓ Redis already running")
        return True
    except:
        return False

def start_redis():
    """启动Redis"""
    if not check_redis():
        print("! Starting Redis...")
        try:
            proc = subprocess.Popen(['redis-server'], 
                                    creationflags=subprocess.CREATE_NEW_CONSOLE)
            processes.append(proc)
            time.sleep(2)
        except FileNotFoundError:
            print("⚠ Redis not found. Please install Redis or start manually.")
            return False
    return True

def start_celery():
    """启动Celery Worker"""
    print("! Starting Celery Worker...")
    proc = subprocess.Popen(
        [sys.executable, '-m', 'celery', '-A', 'celery_app', 
         'worker', '--loglevel=info', '--pool=solo'],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    processes.append(proc)
    time.sleep(3)

def start_fastapi():
    """启动FastAPI"""
    print("! Starting FastAPI...")
    proc = subprocess.Popen(
        [sys.executable, 'main.py'],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    processes.append(proc)

def cleanup(signum=None, frame=None):
    """清理所有进程"""
    print("\n\nStopping all services...")
    for proc in processes:
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except:
            proc.kill()
    print("Done!")
    sys.exit(0)

if __name__ == "__main__":
    # 注册信号处理
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)
    
    try:
        print("=" * 50)
        print("Starting Simple RAG Services...")
        print("=" * 50)
        print()
        
        # 启动服务
        if not start_redis():
            print("Failed to start Redis. Exiting...")
            sys.exit(1)
        
        start_celery()
        start_fastapi()
        
        print()
        print("=" * 50)
        print("All services started!")
        print("=" * 50)
        print("FastAPI      : http://localhost:8000")
        print("API Docs     : http://localhost:8000/docs")
        print("Frontend     : http://localhost:5175")
        print("=" * 50)
        print()
        print("Press Ctrl+C to stop all services...")
        
        # 保持运行
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        cleanup()
