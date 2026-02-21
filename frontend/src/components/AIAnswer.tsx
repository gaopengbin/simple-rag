import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Sparkles } from 'lucide-react'

interface AIAnswerProps {
  answer: string
  model: string
}

export function AIAnswer({ answer, model }: AIAnswerProps) {
  if (!answer) {
    return null
  }

  return (
    <Card className="border-blue-200 bg-blue-50">
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-blue-600" />
            <span>AI 回答</span>
          </CardTitle>
          <Badge variant="outline">{model}</Badge>
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-wrap">
          {answer}
        </p>
      </CardContent>
    </Card>
  )
}
