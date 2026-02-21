from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from celery_app import celery_app
from tasks import process_document
from embedder import embed_text, get_text_hash
from vector_store import get_vector_store
from llm import generate_answer
import logging
import os
import json
import redis

# Redis缓存客户端（与tasks.py共用db=2）
REDIS_HOST = os.environ.get('REDIS_HOST', '127.0.0.1')
REDIS_PORT = int(os.environ.get('REDIS_PORT', '6379'))
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=2, decode_responses=True)


# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="Simple RAG API", description="一个简单的RAG知识库系统", version="1.0.0"
)

# 挂载静态文件
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 跨域配置（如果需要前端）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===== 接口1: 首页 =====
@app.get("/")
def home():
    """首页，返回Web界面"""
    static_file = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(static_file):
        return FileResponse(static_file)
    else:
        return {
            "name": "Simple RAG API",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "docs": "/docs",
                "upload": "POST /documents",
                "task_status": "GET /task/{task_id}",
                "search": "GET /search?query=xxx&top_k=5",
            },
        }


# ===== 接口1b: API信息 =====
@app.get("/api")
def api_info():
    """API信息接口"""
    return {
        "name": "Simple RAG API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "upload": "POST /documents",
            "task_status": "GET /task/{task_id}",
            "search": "GET /search?query=xxx&top_k=5",
        },
    }


# ===== 接口2: 上传文档 =====
@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    """
    上传文档进行处理

    支持格式：txt, md
    返回：task_id用于查询处理状态
    """
    try:
        # 1. 验证文件类型
        allowed_extensions = [".txt", ".md"]
        file_ext = "." + file.filename.split(".")[-1].lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件格式，仅支持: {', '.join(allowed_extensions)}",
            )

        # 2. 读取文件内容
        content = await file.read()
        text = content.decode("utf-8")

        logger.info(f"接收文档: {file.filename}, 大小: {len(text)}字符")

        # 3. 验证内容不为空
        if len(text.strip()) < 10:
            raise HTTPException(
                status_code=400, detail="文件内容太短，至少需要10个字符"
            )

        # 4. 检查缓存（命中则直接返回，不走Celery）
        text_hash = get_text_hash(text)
        cache_key = f"doc_process:{text_hash}"
        cached_data = redis_client.get(cache_key)
        if cached_data:
            result = json.loads(cached_data)
            result["status"] = "cached"
            logger.info(f"命中缓存! {file.filename}, doc_id={result['doc_id']}")
            return {
                "status": "cached",
                "message": "文档已处理过（缓存命中）",
                "result": result,
                "filename": file.filename,
                "size": len(text),
            }

        # 5. 提交异步任务处理
        task = process_document.delay(text, file.filename)
        
        logger.info(f"文档处理任务已提交: task_id={task.id}, filename={file.filename}")

        # 6. 返回task_id
        return {
            "status": "processing",
            "message": "文档已提交处理",
            "task_id": task.id,
            "filename": file.filename,
            "size": len(text),
            "check_status_url": f"/task/{task.id}"
        }

    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="文件编码错误，请使用UTF-8编码")
    except Exception as e:
        logger.error(f"上传文档失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


# ===== 接口3: 查询任务状态 =====
@app.get("/task/{task_id}")
def get_task_status(task_id: str):
    """
    查询任务状态和进度
    
    参数:
    - task_id: 任务ID
    
    返回:
    - state: PENDING(等待), PROCESSING(处理中), SUCCESS(成功), FAILURE(失败)
    - progress: 进度百分比(0-100)
    - result: 成功时的结果
    """
    try:
        task = celery_app.AsyncResult(task_id)
        
        response = {
            "task_id": task_id,
            "state": task.state,
        }
        
        if task.state == 'PENDING':
            response["message"] = "任务等待中..."
            response["progress"] = 0
            
        elif task.state == 'PROCESSING':
            info = task.info or {}
            response["progress"] = info.get('progress', 0)
            response["step"] = info.get('step', '处理中...')
            response["message"] = info.get('step', '处理中...')
            
        elif task.state == 'SUCCESS':
            response["progress"] = 100
            response["message"] = "处理完成"
            response["result"] = task.result
            
        elif task.state == 'FAILURE':
            response["progress"] = 0
            response["message"] = "处理失败"
            response["error"] = str(task.info)
            
        else:
            response["message"] = f"未知状态: {task.state}"
            
        return response
        
    except Exception as e:
        logger.error(f"查询任务状态失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ===== 接口4: 搜索查询 =====
@app.get("/search")
def search(query: str, top_k: int = 5, generate: bool = False, model: str = "qwen2.5:7b"):
    """
    向量检索查询

    参数：
    - query: 查询问题
    - top_k: 返回结果数量（默认5）
    - generate: 是否使用LLM生成答案（默认false）
    - model: LLM模型名称（默认qwen2.5:7b）
    
    返回：
    - query: 原始查询
    - results: 相关文档片段列表
    - answer: AI生成的答案（当generate=true时）
    """
    try:
        # 1. 验证查询内容
        if not query or len(query.strip()) < 2:
            raise HTTPException(status_code=400, detail="查询内容至少需要2个字符")

        logger.info(f"收到查询: {query}, top_k={top_k}, generate={generate}")

        # 2. 生成查询向量
        query_vector = embed_text(query)
        logger.info(f"查询向量生成完成: {len(query_vector)}维")

        # 3. 向量检索
        store = get_vector_store()
        results = store.search(
            query_embedding=query_vector,
            top_k=top_k
        )
        
        logger.info(f"检索完成: 返回{len(results)}条结果")

        # 4. 格式化结果
        formatted_results = []
        contexts = []  # 用于LLM生成
        
        for result in results:
            formatted_results.append({
                "text": result["text"],
                "filename": result["metadata"]["filename"],
                "chunk_index": result["metadata"]["chunk_index"],
                "similarity": result["score"],
                "doc_id": result["metadata"]["doc_id"]
            })
            contexts.append(result["text"])

        response = {
            "query": query,
            "top_k": top_k,
            "result_count": len(formatted_results),
            "results": formatted_results
        }
        
        # 5. 如果需要生成答案
        if generate and contexts:
            logger.info(f"开始生成答案，使用 {len(contexts)} 个上下文")
            llm_result = generate_answer(query, contexts, model=model)
            response["answer"] = llm_result.get("answer")
            response["model"] = llm_result.get("model")
            response["generation_error"] = llm_result.get("error")
        
        return response
        
    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


# ===== 启动命令（在文件底部） =====
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app", host="0.0.0.0", port=8000, reload=True  # 开发模式，代码改动自动重启
    )
