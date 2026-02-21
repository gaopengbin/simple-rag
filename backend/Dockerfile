# ==========================
# Simple RAG Backend Dockerfile
# ==========================
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖（chromadb 需要 build 工具）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY celery_app.py .
COPY tasks.py .
COPY main.py .
COPY embedder.py .
COPY llm.py .
COPY vector_store.py .

# 复制静态文件（如有）
COPY static/ ./static/

# 创建数据目录
RUN mkdir -p /app/chroma_data

# 环境变量（默认值适配 Docker 网络）
ENV REDIS_HOST=redis
ENV REDIS_PORT=6379
ENV OLLAMA_HOST=http://host.docker.internal:11434
ENV EMBEDDING_MODEL=nomic-embed-text
ENV LLM_MODEL=qwen2.5:7b
ENV CHROMA_DATA_DIR=/app/chroma_data

# 暴露端口
EXPOSE 8000

# 默认启动 FastAPI（Celery Worker 在 docker-compose 中用不同 command 启动）
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
