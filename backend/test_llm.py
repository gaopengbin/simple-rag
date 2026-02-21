"""
测试 LLM 生成功能
"""
import requests

BASE_URL = "http://localhost:8000"

def test_search_with_llm():
    """测试带LLM生成的搜索"""
    print("=" * 60)
    print("  测试：搜索 + LLM生成答案")
    print("=" * 60)
    
    queries = [
        "什么是RAG？",
        "向量数据库有哪些？",
        "FastAPI的特点是什么？"
    ]
    
    for query in queries:
        print(f"\n🔍 查询: {query}")
        print("-" * 60)
        
        # 1. 先测试普通搜索
        response = requests.get(f"{BASE_URL}/search", params={
            "query": query,
            "top_k": 3,
            "generate": False
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 检索完成: {result['result_count']} 条结果")
            for i, item in enumerate(result['results'], 1):
                print(f"   [{i}] 相似度 {item['similarity']:.2f}: {item['text'][:80]}...")
        else:
            print(f"❌ 检索失败: {response.text}")
            continue
        
        # 2. 测试带LLM生成
        print(f"\n🤖 LLM生成中...")
        response = requests.get(f"{BASE_URL}/search", params={
            "query": query,
            "top_k": 3,
            "generate": True,
            "model": "qwen2.5:7b"
        })
        
        if response.status_code == 200:
            result = response.json()
            if "answer" in result:
                print(f"✅ 答案生成完成:")
                print(f"   模型: {result.get('model', 'unknown')}")
                print(f"   答案: {result['answer']}")
                if result.get('generation_error'):
                    print(f"   ⚠️  错误: {result['generation_error']}")
            else:
                print("⚠️  未生成答案")
        else:
            print(f"❌ 生成失败: {response.text}")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    test_search_with_llm()
