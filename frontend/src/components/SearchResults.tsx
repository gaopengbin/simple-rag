import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { FileText } from 'lucide-react'

interface SearchResult {
  text: string
  filename: string
  chunk_index: number
  similarity: number
  doc_id: string
}

interface SearchResultsProps {
  results: SearchResult[]
}

export function SearchResults({ results }: SearchResultsProps) {
  if (results.length === 0) {
    return null
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>检索结果</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {results.map((result, index) => (
            <div
              key={index}
              className="p-4 border border-slate-200 rounded-lg hover:bg-slate-50 transition-colors"
            >
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center gap-2 text-sm text-slate-600">
                  <FileText className="h-4 w-4" />
                  <span className="font-medium">{result.filename}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="outline" className="font-mono text-xs">
                    片段{index + 1}
                  </Badge>
                  <Badge variant="secondary">
                    相似度: {(result.similarity * 100).toFixed(1)}%
                  </Badge>
                </div>
              </div>
              <p className="text-sm text-slate-700 leading-relaxed">
                {result.text}
              </p>
              <p className="text-xs text-slate-500 mt-2">
                chunk #{result.chunk_index}
              </p>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
