from tasks import test_task, process_document
import time

print("=" * 50)
print("测试1: 简单任务")
print("=" * 50)

# 提交任务
result = test_task.delay(10, 20)
print(f"任务已提交, task_id: {result.id}")
print(f"任务状态: {result.state}")

# 等待结果
print("等待任务完成...")
while not result.ready():
    print(f"状态: {result.state}")
    time.sleep(1)

print(f"任务完成! 结果: {result.result}")
print(f"最终状态: {result.state}")

print("\n" + "=" * 50)
print("测试2: 文档处理任务")
print("=" * 50)

test_text = """
RAG是检索增强生成技术，通过检索相关文档来增强LLM的生成能力。
它包括三个主要步骤：文档分块、向量化存储、检索和生成。
向量数据库用于高效地存储和检索语义向量。
""" * 5  # 重复5次，生成足够长的文本

task = process_document.delay(test_text, "test_doc.txt")
print(f"文档处理任务已提交, task_id: {task.id}")

# 轮询状态
while not task.ready():
    if task.state == 'PROCESSING':
        info = task.info
        print(f"进度: {info.get('progress', 0)}% - {info.get('step', 'processing')}")
    else:
        print(f"状态: {task.state}")
    time.sleep(1)

if task.successful():
    result = task.result
    print(f"\n✅ 文档处理成功!")
    print(f"  doc_id: {result['doc_id']}")
    print(f"  文件名: {result['filename']}")
    print(f"  chunk数: {result['chunks_count']}")
    print(f"  字符数: {result['total_chars']}")
else:
    print(f"\n❌ 任务失败: {task.info}")

print("\n" + "=" * 50)