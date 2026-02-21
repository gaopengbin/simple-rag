"""
Simple RAG API 完整测试
测试流程：上传文档 → 等待处理 → 搜索查询
"""
import requests
import time
import json

BASE_URL = "http://localhost:8000"

def print_separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_upload():
    """测试1: 上传文档"""
    print_separator("测试1: 上传文档")
    
    # 创建测试文档
    test_content = """
    RAG（Retrieval Augmented Generation）是一种结合检索和生成的技术。
    它通过检索相关文档来增强大语言模型的生成能力。
    RAG的核心流程包括：文档分块、向量化、检索和生成。
    
    向量数据库用于存储文档的语义向量表示。
    常见的向量数据库有Chroma、Qdrant、Pinecone等。
    向量检索使用余弦相似度来衡量语义相关性。
    
    FastAPI是一个现代的Python Web框架。
    它支持异步处理和自动API文档生成。
    Celery是一个分布式任务队列系统。
    """ * 3  # 重复3次，产生足够的内容
    
    # 保存为临时文件并上传
    with open("test_document.txt", "w", encoding="utf-8") as f:
        f.write(test_content)
    
    with open("test_document.txt", "rb") as f:
        files = {"file": ("test_document.txt", f, "text/plain")}
        response = requests.post(f"{BASE_URL}/documents", files=files)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 上传成功!")
        print(f"  Task ID: {result['task_id']}")
        print(f"  文件名: {result['filename']}")
        print(f"  大小: {result['size']} 字符")
        return result['task_id']
    else:
        print(f"❌ 上传失败: {response.text}")
        return None

def test_task_status(task_id):
    """测试2: 查询任务状态"""
    print_separator("测试2: 查询任务状态")
    
    print(f"Task ID: {task_id}")
    print("等待任务完成...\n")
    
    max_attempts = 60  # 最多等待60秒
    for i in range(max_attempts):
        response = requests.get(f"{BASE_URL}/task/{task_id}")
        
        if response.status_code == 200:
            result = response.json()
            state = result['state']
            
            if state == 'PROCESSING':
                progress = result.get('progress', 0)
                step = result.get('step', '处理中...')
                print(f"  [{i+1}s] 进度: {progress}% - {step}")
                
            elif state == 'SUCCESS':
                print(f"\n✅ 任务完成!")
                task_result = result['result']
                print(f"  Doc ID: {task_result['doc_id']}")
                print(f"  文件名: {task_result['filename']}")
                print(f"  Chunks: {task_result['chunks_count']}")
                print(f"  字符数: {task_result['total_chars']}")
                return task_result['doc_id']
                
            elif state == 'FAILURE':
                print(f"\n❌ 任务失败: {result.get('error', 'Unknown error')}")
                return None
                
            elif state == 'PENDING':
                print(f"  [{i+1}s] 任务等待中...")
        
        time.sleep(1)
    
    print(f"\n⏱️ 超时: 任务未在{max_attempts}秒内完成")
    return None

def test_search():
    """测试3: 搜索查询"""
    print_separator("测试3: 向量检索")
    
    # 测试多个查询
    queries = [
        "什么是RAG？",
        "向量数据库有哪些？",
        "FastAPI的特点",
    ]
    
    for query in queries:
        print(f"\n🔍 查询: {query}")
        
        response = requests.get(f"{BASE_URL}/search", params={
            "query": query,
            "top_k": 3
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"  返回结果数: {result['result_count']}")
            
            for idx, res in enumerate(result['results'], 1):
                print(f"\n  结果 {idx}:")
                print(f"    相似度: {res['similarity']:.4f}")
                print(f"    文件: {res['filename']} (chunk {res['chunk_index']})")
                print(f"    内容: {res['text'][:100]}...")
        else:
            print(f"  ❌ 搜索失败: {response.text}")

def main():
    print("\n" + "🚀 " * 20)
    print("  Simple RAG API - 完整测试")
    print("🚀 " * 20)
    
    # 检查API是否运行
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code != 200:
            print("❌ API服务未启动，请先运行: python main.py")
            return
    except requests.RequestException:
        print("❌ 无法连接到API服务，请确认:")
        print("   1. FastAPI已启动: python main.py")
        print("   2. Celery Worker已启动: celery -A tasks worker --pool=solo")
        return
    
    # 测试流程
    task_id = test_upload()
    if not task_id:
        return
    
    time.sleep(1)
    
    doc_id = test_task_status(task_id)
    if not doc_id:
        return
    
    time.sleep(1)
    
    test_search()
    
    print_separator("✅ 所有测试完成!")

if __name__ == "__main__":
    main()
