import { useState, useEffect } from 'react'
import { uploadDocument, getTaskStatus } from '@/lib/api'

export function useDocumentUpload() {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!taskId) return

    const checkStatus = async () => {
      try {
          const data = await getTaskStatus(taskId)
        
        if (data.state === 'SUCCESS') {
          setProgress(100)
          setResult(data.result)
          setUploading(false)
          setTaskId(null)
        } else if (data.state === 'FAILURE') {
          setError('处理失败')
          setUploading(false)
          setTaskId(null)
        } else {
          setProgress(data.progress || 0)
          setTimeout(checkStatus, 500)
        }
      } catch (err) {
        setError('查询失败')
        setUploading(false)
        setTaskId(null)
      }
    }

    checkStatus()
  }, [taskId])

  const upload = async (selectedFile: File) => {
    setFile(selectedFile)
    setUploading(true)
    setProgress(0)
    setError(null)
    setResult(null)

    try {
      const data = await uploadDocument(selectedFile)
      
      // 缓存命中，直接返回结果，不需要轮询
      if (data.status === 'cached') {
        setProgress(100)
        setResult(data.result)
        setUploading(false)
        return
      }
      
      // 新任务，开始轮询
      setTaskId(data.task_id)
    } catch (err) {
      setError('上传失败')
      setUploading(false)
    }
  }

  return {
    file,
    uploading,
    progress,
    result,
    error,
    upload,
  }
}
