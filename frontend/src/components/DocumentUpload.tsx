import { useDocumentUpload } from '@/hooks/useDocumentUpload'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Upload, FileText, CheckCircle, AlertCircle } from 'lucide-react'

export function DocumentUpload() {
  const { file, uploading, progress, result, error, upload } = useDocumentUpload()

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      upload(selectedFile)
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const droppedFile = e.dataTransfer.files[0]
    if (droppedFile) {
      upload(droppedFile)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>文档上传</CardTitle>
        <CardDescription>上传文本文件进行向量化处理</CardDescription>
      </CardHeader>
      <CardContent>
        <div
          className="border-2 border-dashed border-slate-300 rounded-lg p-8 text-center hover:border-slate-400 transition-colors cursor-pointer"
          onDragOver={handleDragOver}
          onDrop={handleDrop}
          onClick={() => document.getElementById('file-input')?.click()}
        >
          <Upload className="mx-auto h-12 w-12 text-slate-400 mb-4" />
          <p className="text-sm text-slate-600 mb-2">
            点击或拖拽文件到此处上传
          </p>
          <p className="text-xs text-slate-500">
            支持 .txt 文件
          </p>
          <input
            id="file-input"
            type="file"
            accept=".txt"
            className="hidden"
            onChange={handleFileSelect}
            disabled={uploading}
          />
        </div>

        {file && (
          <div className="mt-4">
            <div className="flex items-center gap-2 text-sm text-slate-700 mb-2">
              <FileText className="h-4 w-4" />
              <span>{file.name}</span>
            </div>

            {uploading && (
              <div className="space-y-2">
                <Progress value={progress} />
                <p className="text-xs text-slate-500 text-center">
                  处理中... {progress}%
                </p>
              </div>
            )}

            {result && (
              <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <CheckCircle className="h-5 w-5 text-green-600" />
                  <span className="font-medium text-green-900">处理完成</span>
                  {result.status === 'cached' && (
                    <Badge variant="secondary">缓存命中</Badge>
                  )}
                </div>
                <div className="text-sm text-green-800 space-y-1">
                  <p>文档ID: {result.doc_id}</p>
                  <p>分块数: {result.chunks_count}</p>
                  <p>总字符数: {result.total_chars}</p>
                </div>
              </div>
            )}

            {error && (
              <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                <div className="flex items-center gap-2">
                  <AlertCircle className="h-5 w-5 text-red-600" />
                  <span className="font-medium text-red-900">{error}</span>
                </div>
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
