import { useState } from 'react'
import { DocumentUpload } from './components/DocumentUpload'
import { SearchBox } from './components/SearchBox'
import { SearchResults } from './components/SearchResults'
import { AIAnswer } from './components/AIAnswer'
import { search } from './lib/api'

function App() {
  const [searchResults, setSearchResults] = useState<any[]>([])
  const [aiAnswer, setAiAnswer] = useState('')
  const [currentModel, setCurrentModel] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSearch = async (query: string, generate: boolean, model: string) => {
    setLoading(true)
    setSearchResults([])
    setAiAnswer('')
    setCurrentModel('')

    try {
      const data = await search(query, generate, model)
      setSearchResults(data.results || [])
      if (data.answer) {
        setAiAnswer(data.answer)
        setCurrentModel(model)
      }
    } catch (err) {
      console.error('搜索失败:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 py-8">
      <div className="max-w-4xl mx-auto px-4 space-y-6">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-slate-900 mb-2">
            Simple RAG
          </h1>
          <p className="text-slate-600">
            基于 FastAPI + Celery + Chroma + Ollama 的知识库问答系统
          </p>
        </div>

        <DocumentUpload />
        
        <SearchBox onSearch={handleSearch} loading={loading} />

        {loading && (
          <div className="text-center py-8">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-slate-900"></div>
            <p className="mt-2 text-sm text-slate-600">搜索中...</p>
          </div>
        )}

        {aiAnswer && <AIAnswer answer={aiAnswer} model={currentModel} />}
        
        {searchResults.length > 0 && <SearchResults results={searchResults} />}
      </div>
    </div>
  )
}

export default App
