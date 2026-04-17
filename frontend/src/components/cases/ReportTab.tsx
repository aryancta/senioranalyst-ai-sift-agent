'use client'

import useSWR from 'swr'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { api } from '@/lib/api'
import { Download, Loader2, AlertTriangle, FileText } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

interface ReportTabProps {
  caseId: string
}

export function ReportTab({ caseId }: ReportTabProps) {
  const { data, isLoading, error } = useSWR(
    `/api/cases/${caseId}/report`,
    () => api.getReport(caseId),
    { 
      shouldRetryOnError: false, // Don't retry if report doesn't exist yet
      revalidateOnFocus: false
    }
  )
  
  const handleDownload = () => {
    if (data?.content_markdown) {
      const blob = new Blob([data.content_markdown], { type: 'text/markdown' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `case-${caseId}-report.md`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    }
  }
  
  if (isLoading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-primary" />
            <p className="text-muted-foreground">Loading report...</p>
          </div>
        </CardContent>
      </Card>
    )
  }
  
  if (error || !data) {
    return (
      <Card>
        <CardContent className="text-center py-12">
          <FileText className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
          <h3 className="text-lg font-medium mb-2">Report Not Available</h3>
          <p className="text-muted-foreground mb-4">
            The investigation report will be generated after the REPORTING phase completes.
          </p>
          <p className="text-sm text-muted-foreground">
            Reports include executive summary, detailed findings, timeline analysis, 
            and recommended next steps with full evidence traceability.
          </p>
        </CardContent>
      </Card>
    )
  }
  
  return (
    <div className="space-y-6">
      {/* Report header */}
      <Card>
        <CardContent className="flex items-center justify-between p-6">
          <div>
            <h3 className="text-lg font-semibold">Investigation Report</h3>
            <p className="text-sm text-muted-foreground">
              Generated on {new Date(data.generated_at).toLocaleString()}
            </p>
          </div>
          
          <Button onClick={handleDownload}>
            <Download className="h-4 w-4 mr-2" />
            Download Markdown
          </Button>
        </CardContent>
      </Card>
      
      {/* Report content */}
      <Card>
        <CardContent className="p-6">
          <div className="prose prose-slate dark:prose-invert max-w-none">
            <ReactMarkdown>{data.content_markdown}</ReactMarkdown>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}