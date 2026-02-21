import chromadb
import logging
import os
from typing import List, Dict
import uuid

logger = logging.getLogger(__name__)

# Chroma配置（支持环境变量）
PERSIST_DIR = os.environ.get('CHROMA_DATA_DIR', './chroma_data')
COLLECTION_NAME = os.environ.get('CHROMA_COLLECTION', 'documents')


class VectorStore:
    """向量存储管理类"""

    def __init__(self, persist_directory: str = PERSIST_DIR):
        """
        初始化Chroma客户端

        参数:
            persist_directory: 数据持久化目录
        """
        self.client = chromadb.PersistentClient(path=persist_directory)

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}  # 余弦相似度
        )

        logger.info(f"Chroma初始化完成, 数据目录: {persist_directory}")
        logger.info(f"Collection: {COLLECTION_NAME}, 文档数: {self.collection.count()}")

    def add_documents(
        self,
        chunks: List[str],
        embeddings: List[List[float]],
        doc_id: str,
        filename: str,
    ) -> int:
        """
        添加文档chunk到向量数据库

        参数:
            chunks: chunk文本列表
            embeddings: 向量列表
            doc_id: 文档ID
            filename: 文件名

        返回:
            添加的chunk数量
        """
        if len(chunks) != len(embeddings):
            raise ValueError(
                f"chunks数量({len(chunks)})和embeddings数量({len(embeddings)})不匹配"
            )

        # 生成唯一ID
        ids = [f"{doc_id}_{i}" for i in range(len(chunks))]

        # 元数据
        metadatas = [
            {
                "doc_id": doc_id,
                "filename": filename,
                "chunk_index": i,
                "chunk_size": len(chunk),
            }
            for i, chunk in enumerate(chunks)
        ]

        # 添加到Chroma
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,  # Chroma自动存储原文
            metadatas=metadatas,
        )

        logger.info(f"添加文档: {filename}, {len(chunks)}个chunk, doc_id={doc_id}")
        return len(chunks)

    def search(
        self, query_embedding: List[float], top_k: int = 5, filter_doc_id: str = None
    ) -> List[Dict]:
        """
        向量检索

        参数:
            query_embedding: 查询向量
            top_k: 返回结果数量
            filter_doc_id: 可选，只搜索特定文档

        返回:
            结果列表，每个结果包含：text, score, metadata
        """
        # 构建查询参数
        query_params = {"query_embeddings": [query_embedding], "n_results": top_k}

        # 可选：只搜索特定文档
        if filter_doc_id:
            query_params["where"] = {"doc_id": filter_doc_id}

        # 执行查询
        results = self.collection.query(**query_params)

        # 格式化结果
        formatted_results = []

        if results["ids"] and len(results["ids"][0]) > 0:
            for i in range(len(results["ids"][0])):
                formatted_results.append(
                    {
                        "id": results["ids"][0][i],
                        "text": results["documents"][0][i],
                        "score": 1 - results["distances"][0][i],  # 距离转相似度
                        "metadata": results["metadatas"][0][i],
                    }
                )

        logger.info(f"检索完成: top_k={top_k}, 返回{len(formatted_results)}条结果")
        return formatted_results

    def delete_document(self, doc_id: str) -> int:
        """
        删除指定文档的所有chunk

        参数:
            doc_id: 文档ID

        返回:
            删除的chunk数量
        """
        # 查找该文档的所有chunk ID
        results = self.collection.get(where={"doc_id": doc_id})

        if results["ids"]:
            self.collection.delete(ids=results["ids"])
            count = len(results["ids"])
            logger.info(f"删除文档: doc_id={doc_id}, {count}个chunk")
            return count
        else:
            logger.warning(f"文档不存在: doc_id={doc_id}")
            return 0

    def get_document_count(self) -> int:
        """获取文档总数"""
        return self.collection.count()

    def peek(self, limit: int = 10) -> Dict:
        """
        查看数据库中的数据（调试用）

        参数:
            limit: 返回的条数

        返回:
            数据快照
        """
        return self.collection.peek(limit=limit)

    def clear(self):
        """清空数据库（危险操作！）"""
        self.client.delete_collection(name=COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
        )
        logger.warning("数据库已清空")


# ===== 便捷函数（全局单例） =====
_vector_store_instance = None


def get_vector_store() -> VectorStore:
    """获取向量存储实例（单例模式）"""
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = VectorStore()
    return _vector_store_instance


# ===== 测试代码 =====
if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("测试1: 初始化Chroma")
    print("=" * 50)

    # 创建向量存储
    store = VectorStore()
    print(f"当前文档数: {store.get_document_count()}")

    print("\n" + "=" * 50)
    print("测试2: 添加测试数据")
    print("=" * 50)

    # 模拟数据
    test_doc_id = str(uuid.uuid4())
    test_chunks = [
        "RAG是检索增强生成技术，结合了信息检索和文本生成。",
        "向量数据库用于存储文档的Embedding向量，支持相似度检索。",
        "LangChain是一个LLM应用开发框架，简化了RAG系统的构建。",
    ]

    # 生成模拟向量（实际应该用embedder.py）
    import random

    test_embeddings = [[random.uniform(-1, 1) for _ in range(768)] for _ in test_chunks]

    # 添加文档
    count = store.add_documents(
        chunks=test_chunks,
        embeddings=test_embeddings,
        doc_id=test_doc_id,
        filename="test.txt",
    )
    print(f"✅ 添加成功: {count}个chunk")
    print(f"总文档数: {store.get_document_count()}")

    print("\n" + "=" * 50)
    print("测试3: 查看数据")
    print("=" * 50)

    data = store.peek(limit=3)
    print(f"文档数量: {len(data['ids'])}")
    for i, (id, doc, meta) in enumerate(
        zip(data["ids"], data["documents"], data["metadatas"])
    ):
        print(f"\nChunk {i+1}:")
        print(f"  ID: {id}")
        print(f"  文本: {doc}")
        print(f"  元数据: {meta}")

    print("\n" + "=" * 50)
    print("测试4: 向量检索")
    print("=" * 50)

    # 生成查询向量
    query_embedding = [random.uniform(-1, 1) for _ in range(768)]

    # 搜索
    results = store.search(query_embedding=query_embedding, top_k=2)

    print(f"检索结果数: {len(results)}")
    for i, result in enumerate(results):
        print(f"\n结果 {i+1}:")
        print(f"  相似度: {result['score']:.4f}")
        print(f"  文本: {result['text']}")
        print(f"  文件: {result['metadata']['filename']}")

    print("\n" + "=" * 50)
    print("测试5: 删除文档")
    print("=" * 50)

    deleted = store.delete_document(test_doc_id)
    print(f"✅ 删除成功: {deleted}个chunk")
    print(f"剩余文档数: {store.get_document_count()}")

    print("\n" + "=" * 50)
    print("✅ 所有测试完成！")
    print("=" * 50)
