'use client'

import useSWR from 'swr'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/api'
import { formatDate, getStatusColor } from '@/lib/utils'
import { ScrollText, Loader2, AlertTriangle, Info, AlertCircle, XCircle } from 'lucide-react'

interface LogsTabProps {
  caseId: string
}

export function LogsTab({ caseId }: LogsTabProps) {
  const { data, isLoading, error } = useSWR(
    `/api/cases/${caseId}/logs`,
    () => api.getLogs(caseId),
    { refreshInterval: 2000 } // Refresh every 2 seconds for live logs
  )
  
  const logs = data?.logs || []
  
  const getLogIcon = (level: string) => {
    switch (level.toLowerCase()) {
      case 'error':
        return <XCircle className="h-4 w-4 text-red-500" />
      case 'warning':
        return <AlertCircle className="h-4 w-4 text-yellow-500" />
      default:
        return <Info className="h-4 w-4 text-blue-500" />
    }
  }
  
  if (isLoading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-primary" />
            <p className="text-muted-foreground">Loading logs...</p>
          </div>
        </CardContent>
      </Card>
    )
  }
  
  if (error) {
    return (
      <Card>
        <CardContent className="text-center py-12">
          <AlertTriangle className="h-8 w-8 mx-auto mb-4 text-destructive" />
          <p>Failed to load logs</p>
        </CardContent>
      </Card>
    )
  }
  
  if (logs.length === 0) {
    return (
      <Card>
        <CardContent className="text-center py-12">
          <ScrollText className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
          <h3 className="text-lg font-medium mb-2">No Logs Yet</h3>
          <p className="text-muted-foreground">
            Agent activity logs will appear here as the investigation progresses
          </p>
        </CardContent>
      </Card>
    )
  }
  
  // Sort by most recent first
  const sortedLogs = [...logs].sort((a, b) => 
    new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
  )
  
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <ScrollText className="h-5 w-5" />
            <span>Agent Activity Logs</span>
          </CardTitle>
          <CardDescription>
            Real-time stream of agent actions, state transitions, and system events
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {sortedLogs.map((log) => (
              <div 
                key={log.id} 
                className="flex items-start space-x-3 p-3 border-l-2 border-l-transparent hover:border-l-primary hover:bg-muted/50 transition-colors"
              >
                <div className="mt-0.5">
                  {getLogIcon(log.level)}
                </div>
                
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-1">
                    <Badge variant="outline" className="text-xs">
                      {log.level.toUpperCase()}
                    </Badge>
                    <span className="text-xs text-muted-foreground">
                      {formatDate(log.timestamp)}
                    </span>
                  </div>
                  
                  <div className="text-sm text-foreground">
                    {log.message}
                  </div>
                  
                  {log.context && Object.keys(log.context).length > 0 && (
                    <details className="mt-2">
                      <summary className="cursor-pointer text-xs text-muted-foreground hover:text-foreground">
                        Show context
                      </summary>
                      <pre className="mt-1 p-2 bg-muted rounded text-xs overflow-auto">
                        {JSON.stringify(log.context, null, 2)}
                      </pre>
                    </details>
                  )}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}