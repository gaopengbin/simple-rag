// API 基础配置（Docker部署时为空，通过nginx反代；本地开发时指向后端）
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

// 上传文档
export async function uploadDocument(file: File) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE_URL}/documents`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    throw new Error('上传失败')
  }

  return response.json()
}

// 查询任务状态
export async function getTaskStatus(taskId: string) {
  const response = await fetch(`${API_BASE_URL}/task/${taskId}`)
  
  if (!response.ok) {
    throw new Error('查询失败')
  }

  return response.json()
}

// 搜索
export async function search(query: string, generate: boolean = false, model: string = 'qwen2.5:7b') {
  const params = new URLSearchParams({
    query,
    generate: generate.toString(),
    model,
  })

  const response = await fetch(`${API_BASE_URL}/search?${params}`)
  
  if (!response.ok) {
    throw new Error('搜索失败')
  }

  return response.json()
}
