"""
LLM 生成模块 - 使用 Ollama
"""
import requests
import logging
import os
from typing import List, Dict

logger = logging.getLogger(__name__)

# Ollama 配置（支持环境变量，Docker中使用 host.docker.internal 或 ollama 服务名）
OLLAMA_BASE_URL = os.environ.get('OLLAMA_HOST', 'http://localhost:11434')
DEFAULT_MODEL = os.environ.get('LLM_MODEL', 'qwen2.5:7b')


def generate_answer(query: str, contexts: List[str], model: str = DEFAULT_MODEL) -> Dict:
    """
    基于检索上下文生成答案
    
    参数:
        query: 用户问题
        contexts: 检索到的相关文档片段列表
        model: Ollama 模型名称
        
    返回:
        包含answer和sources的字典
    """
    # 构建 Prompt
    context_text = "\n\n".join([f"[文档片段 {i+1}]\n{ctx}" for i, ctx in enumerate(contexts)])
    
    prompt = f"""你是一个智能问答助手。请根据提供的文档内容回答用户问题。

参考文档：
{context_text}

用户问题：{query}

请根据上述文档内容回答问题。如果文档中没有相关信息，请说"根据提供的文档，我无法回答这个问题"。
回答要简洁准确，直接给出答案，不要重复文档内容。

回答："""

    try:
        logger.info(f"调用 Ollama 生成答案，模型: {model}")
        
        # 调用 Ollama API
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,  # 不使用流式输出
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 500,
                }
            },
            timeout=60
        )
        
        response.raise_for_status()
        result = response.json()
        
        answer = result.get("response", "").strip()
        
        logger.info(f"生成答案完成，长度: {len(answer)} 字符")
        
        return {
            "answer": answer,
            "model": model,
            "context_count": len(contexts)
        }
        
    except requests.exceptions.Timeout:
        logger.error("Ollama 请求超时")
        return {
            "answer": "抱歉，AI 生成超时，请稍后重试",
            "error": "timeout"
        }
    except requests.exceptions.ConnectionError:
        logger.error("无法连接到 Ollama，请确认服务是否启动")
        return {
            "answer": "错误：无法连接到 Ollama 服务，请确认 Ollama 是否运行",
            "error": "connection_failed"
        }
    except Exception as e:
        logger.error(f"生成答案失败: {str(e)}")
        return {
            "answer": f"生成答案时出错: {str(e)}",
            "error": str(e)
        }


def generate_answer_stream(query: str, contexts: List[str], model: str = DEFAULT_MODEL):
    """
    流式生成答案（可选功能）
    
    参数:
        query: 用户问题
        contexts: 检索到的相关文档片段列表
        model: Ollama 模型名称
        
    返回:
        生成器，逐个返回生成的文本片段
    """
    context_text = "\n\n".join([f"[文档片段 {i+1}]\n{ctx}" for i, ctx in enumerate(contexts)])
    
    prompt = f"""你是一个智能问答助手。请根据提供的文档内容回答用户问题。

参考文档：
{context_text}

用户问题：{query}

请根据上述文档内容回答问题。回答要简洁准确。

回答："""

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": True,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                }
            },
            stream=True,
            timeout=60
        )
        
        response.raise_for_status()
        
        for line in response.iter_lines():
            if line:
                import json
                data = json.loads(line)
                if "response" in data:
                    yield data["response"]
                    
    except Exception as e:
        logger.error(f"流式生成失败: {str(e)}")
        yield f"[错误: {str(e)}]"


# 测试代码
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # 测试生成
    test_contexts = [
        "RAG是检索增强生成技术，通过检索相关文档来增强LLM的生成能力。",
        "向量数据库用于高效地存储和检索语义向量，常见的有Chroma、Qdrant等。"
    ]
    
    result = generate_answer("什么是RAG？", test_contexts)
    print(f"\n答案: {result['answer']}")
    print(f"模型: {result.get('model', 'unknown')}")
    print(f"使用上下文数: {result.get('context_count', 0)}")
