from celery_app import celery_app
from embedder import chunk_text, embed_batch, get_text_hash
from vector_store import get_vector_store
import logging
import uuid
import redis
import json
import os

REDIS_HOST = os.environ.get('REDIS_HOST', '127.0.0.1')
REDIS_PORT = int(os.environ.get('REDIS_PORT', '6379'))
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=2, decode_responses=True)

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="simple_rag.process_document")
def process_document(self, text: str, filename: str):
    """
    异步处理文档

    参数:
        self: Celery任务实例
        text: 文档文本
        filename: 文件名

    返回:
        {
            "doc_id": "xxx",
            "filename": "xxx.txt",
            "chunks_count": 10,
            "total_chars": 5000
        }
    """
    try:
        # 计算文本hash
        text_hash = get_text_hash(text)
        cache_key = f"doc_process:{text_hash}"

        # 检查缓存
        cached_data = redis_client.get(cache_key)
        if cached_data:
            result = json.loads(cached_data)
            result["status"] = "cached"
            logger.info(
                f"命中缓存! {filename}, doc_id={result['doc_id']}, {result['chunks_count']}个chunk"
            )
            return result

        # 生成新的doc_id
        doc_id = str(uuid.uuid4())

        # 1. 更新状态：分块中
        self.update_state(
            state="PROCESSING",
            meta={"step": "文本分块中...", "progress": 10, "doc_id": doc_id},
        )

        # 执行分块
        chunks = chunk_text(text)
        logger.info(f"文档分块完成: {filename}, {len(chunks)}个chunk")

        if len(chunks) == 0:
            raise ValueError("文档分块失败，没有生成任何chunk")

        # 2. 更新状态：向量化中
        self.update_state(
            state="PROCESSING",
            meta={
                "step": f"生成Embedding向量 (0/{len(chunks)})",
                "progress": 30,
                "doc_id": doc_id,
            },
        )

        # 执行Embedding（带进度回调）
        def on_embed_progress(current, total):
            # 进度从30%到70%之间按比例更新
            progress = 30 + int((current / total) * 40)
            self.update_state(
                state="PROCESSING",
                meta={
                    "step": f"生成Embedding向量 ({current}/{total})",
                    "progress": progress,
                    "doc_id": doc_id,
                },
            )

        embeddings = embed_batch(chunks, progress_callback=on_embed_progress)
        logger.info(f"Embedding生成完成: {len(embeddings)}个向量")

        # 3. 更新状态：存储中
        self.update_state(
            state="PROCESSING",
            meta={"step": "存储到向量数据库...", "progress": 70, "doc_id": doc_id},
        )

        # 存储到Chroma
        store = get_vector_store()
        count = store.add_documents(
            chunks=chunks, embeddings=embeddings, doc_id=doc_id, filename=filename
        )

        logger.info(f"文档处理完成: {filename}, doc_id={doc_id}, {count}个chunk")

        # 构建返回结果
        result = {
            "doc_id": doc_id,
            "filename": filename,
            "chunks_count": count,
            "total_chars": len(text),
            "status": "success",
        }

        # 缓存结果（有效期7天）
        redis_client.setex(cache_key, 86400 * 7, json.dumps(result))
        logger.info(f"结果已缓存: {cache_key}, 过期时间7天")

        # 返回结果
        return result

    except Exception as e:
        logger.error(f"文档处理失败: {filename}, 错误: {str(e)}")

        # 重试（指数退避：10s, 20s, 40s）
        raise self.retry(exc=e, countdown=2**self.request.retries * 10)


@celery_app.task(name="simple_rag.test_task")
def test_task(x: int, y: int):
    """测试任务"""
    logger.info(f"执行测试任务: {x} + {y}")
    import time

    time.sleep(2)  # 模拟耗时操作
    result = x + y
    logger.info(f"测试任务完成: {result}")
    return result
