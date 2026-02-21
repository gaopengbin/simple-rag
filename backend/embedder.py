import requests
import hashlib
import logging
import os

logger = logging.getLogger(__name__)

# Ollama API地址（支持环境变量，Docker中使用 host.docker.internal 或 ollama 服务名）
OLLAMA_API = os.environ.get('OLLAMA_HOST', 'http://localhost:11434')
EMBEDDING_MODEL = os.environ.get('EMBEDDING_MODEL', 'nomic-embed-text')


def chunk_text(
    text: str, chunk_size: int = 500, overlap: int = 50, min_chunk_size: int = 50
) -> list[str]:
    """
    文本分块

    参数:
        text: 原始文本
        chunk_size: 每个chunk的目标字符数
        overlap: 重叠字符数
        min_chunk_size: 最小chunk大小（更小的会被丢弃）

    返回:
        chunks列表
    """
    text = text.strip()

    if len(text) == 0:
        return []

    chunks = []
    start = 0

    while start < len(text):
        # 提取chunk
        end = start + chunk_size
        chunk = text[start:end].strip()

        # 只保留足够长的chunk
        if len(chunk) >= min_chunk_size:
            chunks.append(chunk)
        else:
            # 记录被过滤的chunk
            logger.debug(f"过滤掉太短的chunk: {len(chunk)}字符 < {min_chunk_size}")

        # 移动窗口
        start += chunk_size - overlap

        # 如果start已经到末尾或超出，退出循环
        if start >= len(text):
            break

    logger.info(
        f"文本分块完成: {len(text)}字符 -> {len(chunks)}个chunk (最小{min_chunk_size}字符)"
    )
    return chunks


def embed_text(text: str) -> list[float]:
    """
    调用Ollama生成Embedding

    参数:
        text: 要向量化的文本

    返回:
        768维向量列表
    """
    try:
        response = requests.post(
            f"{OLLAMA_API}/api/embeddings",
            json={"model": EMBEDDING_MODEL, "prompt": text},
            timeout=30,  # 30秒超时
        )

        if response.status_code == 200:
            embedding = response.json()["embedding"]
            return embedding
        else:
            error_msg = f"Ollama API错误: {response.status_code} - {response.text}"
            logger.error(error_msg)
            raise Exception(error_msg)

    except requests.exceptions.ConnectionError:
        error_msg = "无法连接到Ollama服务，请确认Ollama已启动"
        logger.error(error_msg)
        raise Exception(error_msg)
    except requests.exceptions.Timeout:
        error_msg = "Ollama API超时，请稍后重试"
        logger.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        logger.error(f"Embedding生成失败: {str(e)}")
        raise


def embed_batch(texts: list[str], progress_callback=None) -> list[list[float]]:
    """
    批量生成Embedding

    参数:
        texts: 文本列表
        progress_callback: 进度回调函数 callback(current, total)

    返回:
        向量列表
    """
    embeddings = []
    total = len(texts)

    for i, text in enumerate(texts):
        embedding = embed_text(text)
        embeddings.append(embedding)
        
        # 每5个或最后一个打日志
        if (i + 1) % 5 == 0 or i == total - 1:
            logger.info(f"Embedding进度: {i+1}/{total}")
        
        # 进度回调
        if progress_callback:
            progress_callback(i + 1, total)

    return embeddings


def get_text_hash(text: str) -> str:
    """
    生成文本的MD5哈希（用于缓存Key）

    参数:
        text: 文本

    返回:
        16位哈希字符串
    """
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:16]


# ===== 测试代码 =====
if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("测试1: 文本分块")
    print("=" * 50)

    test_text = """
    RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合了信息检索和文本生成的技术。
    它通过从大规模知识库中检索相关信息，然后将这些信息作为上下文提供给语言模型，
    从而生成更准确、更有依据的答案。
    
    RAG的核心优势在于：
    1. 减少幻觉：通过检索真实文档，降低模型编造信息的风险
    2. 知识更新：无需重新训练模型，更新知识库即可
    3. 可溯源：可以追踪答案来源，提高可信度
    
    RAG系统通常包括三个主要组件：
    - 文档处理：将文档切分成chunk并向量化
    - 向量检索：根据query找到最相关的chunk
    - 答案生成：LLM基于检索结果生成答案
    """

    chunks = chunk_text(test_text.strip(), 100, 20)
    print(f"\n原文长度: {len(test_text)}字符")
    print(f"分块数量: {len(chunks)}")

    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i+1} ({len(chunk)}字符):")
        print(chunk[:100] + "..." if len(chunk) > 100 else chunk)

    print("\n" + "=" * 50)
    print("测试2: Ollama Embedding")
    print("=" * 50)

    test_query = "什么是RAG"
    print(f"\n测试文本: {test_query}")

    try:
        vector = embed_text(test_query)
        print(f"向量维度: {len(vector)}")
        print(f"前10个值: {vector[:10]}")
        print(f"向量范围: [{min(vector):.4f}, {max(vector):.4f}]")

        print("\n✅ Embedding测试成功！")

    except Exception as e:
        print(f"\n❌ Embedding测试失败: {str(e)}")
        print("\n请检查:")
        print("1. Ollama是否运行: ollama list")
        print("2. nomic模型是否存在: ollama pull nomic-embed-text")
        print("3. API是否可访问: curl http://localhost:11434/api/embeddings")

    print("\n" + "=" * 50)
