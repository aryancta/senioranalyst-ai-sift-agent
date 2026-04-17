'use client'

import useSWR from 'swr'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/api'
import { formatDate, getStatusBadgeVariant } from '@/lib/utils'
import { Wrench, Loader2, AlertTriangle, Clock } from 'lucide-react'

interface ToolActivityTabProps {
  caseId: string
}

export function ToolActivityTab({ caseId }: ToolActivityTabProps) {
  const { data, isLoading, error } = useSWR(
    `/api/cases/${caseId}/tool-runs`,
    () => api.getToolRuns(caseId)
  )
  
  const toolRuns = data?.tool_runs || []
  
  if (isLoading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </CardContent>
      </Card>
    )
  }
  
  if (error) {
    return (
      <Card>
        <CardContent className="text-center py-12">
          <AlertTriangle className="h-8 w-8 mx-auto mb-4 text-destructive" />
          <p>Failed to load tool activity</p>
        </CardContent>
      </Card>
    )
  }
  
  if (toolRuns.length === 0) {
    return (
      <Card>
        <CardContent className="text-center py-12">
          <Wrench className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
          <h3 className="text-lg font-medium mb-2">No Tool Activity Yet</h3>
          <p className="text-muted-foreground">
            MCP function calls will appear here as the investigation progresses
          </p>
        </CardContent>
      </Card>
    )
  }
  
  // Sort by most recent first
  const sortedRuns = [...toolRuns].sort((a, b) => 
    new Date(b.started_at || 0).getTime() - new Date(a.started_at || 0).getTime()
  )
  
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Wrench className="h-5 w-5" />
            <span>MCP Function Execution Log</span>
          </CardTitle>
          <CardDescription>
            Chronological list of all forensic function calls and their results
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {sortedRuns.map((run) => (
              <div key={run.id} className="border rounded-lg p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <code className="px-2 py-1 bg-muted rounded text-sm font-mono">
                      {run.function_name}
                    </code>
                    <Badge variant={getStatusBadgeVariant(run.status)}>
                      {run.status.toUpperCase()}
                    </Badge>
                  </div>
                  
                  <div className="flex items-center space-x-2 text-sm text-muted-foreground">
                    <Clock className="h-4 w-4" />
                    <span>{formatDate(run.started_at || run.completed_at || '')}</span>
                  </div>
                </div>
                
                {run.output_summary && (
                  <div className="text-sm text-muted-foreground">
                    {run.output_summary}
                  </div>
                )}
                
                {run.error_message && (
                  <div className="text-sm text-red-500 bg-red-50 dark:bg-red-900/20 p-2 rounded">
                    Error: {run.error_message}
                  </div>
                )}
                
                {run.params && Object.keys(run.params).length > 0 && (
                  <details className="text-sm">
                    <summary className="cursor-pointer text-muted-foreground hover:text-foreground">
                      View parameters
                    </summary>
                    <pre className="mt-2 p-2 bg-muted rounded text-xs overflow-auto">
                      {JSON.stringify(run.params, null, 2)}
                    </pre>
                  </details>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}