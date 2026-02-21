import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Search } from 'lucide-react'

interface SearchBoxProps {
  onSearch: (query: string, generate: boolean, model: string) => void
  loading: boolean
}

export function SearchBox({ onSearch, loading }: SearchBoxProps) {
  const [query, setQuery] = useState('')
  const [generate, setGenerate] = useState(false)
  const [model, setModel] = useState('qwen2.5:7b')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (query.trim()) {
      onSearch(query, generate, model)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>知识检索</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="flex gap-2">
            <Input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="输入问题..."
              disabled={loading}
              className="flex-1"
            />
            <Button type="submit" disabled={loading}>
              <Search className="h-4 w-4 mr-2" />
              搜索
            </Button>
          </div>

          <div className="flex items-center gap-4 text-sm">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={generate}
                onChange={(e) => setGenerate(e.target.checked)}
                className="rounded"
              />
              <span>AI生成答案</span>
            </label>

            {generate && (
              <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="border border-slate-200 rounded-md px-3 py-1"
              >
                <option value="qwen2.5:7b">qwen2.5:7b</option>
                <option value="qwen2.5:14b">qwen2.5:14b</option>
                <option value="qwen2.5:32b">qwen2.5:32b</option>
              </select>
            )}
          </div>
        </form>
      </CardContent>
    </Card>
  )
}
