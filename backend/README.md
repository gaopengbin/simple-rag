# Simple RAG - 知识库问答系统

基于 FastAPI + Celery + Chroma + Ollama 的 RAG 系统

## 快速启动

### 方式1：一键启动脚本（推荐）

**Windows批处理版本**：
```bash
# 双击运行或在命令行执行
start_all.bat
```

**Python版本**：
```bash
python start_all.py
```

这个脚本会自动启动：
1. Redis Server (如果未运行)
2. Celery Worker
3. FastAPI Server

按任意键或Ctrl+C停止所有服务。

### 方式2：手动启动

```bash
# 终端1：启动Redis
redis-server

# 终端2：启动Celery Worker
celery -A celery_app worker --loglevel=info --pool=solo

# 终端3：启动FastAPI
python main.py
```

### 停止服务

```bash
# 双击运行
stop_all.bat
```

## 访问地址

- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **前端界面**: http://localhost:5175 (需单独启动前端项目)

## 前端项目启动

```bash
cd ../simple-rag-frontend
npm run dev
```

## 功能说明

### 1. 文档上传
- 支持 .txt 文件上传
- 自动分块和向量化处理
- Redis缓存优化（7天有效期）
- 实时进度显示

### 2. 向量检索
- 基于Chroma向量数据库
- 使用nomic-embed-text模型（768维）
- 返回最相关的文档片段

### 3. AI生成答案
- 集成Ollama本地LLM
- 支持多种模型（qwen2.5:7b/14b/32b）
- 基于检索结果生成答案

## 技术栈

**后端**:
- FastAPI 0.109.0 - Web框架
- Celery 5.3.6 - 异步任务队列
- Redis 5.0.1 - 消息队列和缓存
- Chromadb 0.4.22 - 向量数据库
- Ollama - 本地LLM服务

**前端**:
- React 18 + TypeScript
- Vite 7 - 构建工具
- Tailwind CSS 3 - 样式
- shadcn/ui - 组件库
- Lucide React - 图标

## 项目结构

```
Simple_RAG/
├── main.py              # FastAPI应用
├── tasks.py             # Celery任务（带缓存）
├── celery_app.py        # Celery配置
├── embedder.py          # 文本分块和Embedding
├── vector_store.py      # Chroma封装
├── llm.py               # Ollama LLM调用
├── start_all.bat        # 一键启动脚本（Windows）
├── start_all.py         # 一键启动脚本（Python）
├── stop_all.bat         # 停止所有服务
├── chroma_data/         # 向量数据库持久化
└── static/              # Web界面（HTML版本）
```

## 常见问题

### Q: Redis连接失败
确保Redis服务已启动：`redis-server`

### Q: Celery Worker无法启动
检查Redis是否运行，或使用 `--pool=solo` 参数

### Q: 上传文件没有进度
检查Celery Worker日志，确认任务是否被消费

### Q: AI生成答案失败
确认Ollama服务运行且模型已下载：`ollama list`

## 开发说明

### 安装依赖
```bash
pip install -r requirements.txt
```

### 测试API
```bash
python test_api.py      # 测试API接口
python test_celery.py   # 测试Celery任务
python test_llm.py      # 测试LLM生成
```

### 查看Celery任务
访问 Flower (可选)：
```bash
pip install flower
celery -A celery_app flower
# 访问 http://localhost:5555
```

## License

MIT
