'use client'

import useSWR from 'swr'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { api } from '@/lib/api'
import { formatDate, getStatusBadgeVariant } from '@/lib/utils'
import { Shield, AlertTriangle, Eye, Loader2 } from 'lucide-react'

interface FindingsTabProps {
  caseId: string
}

export function FindingsTab({ caseId }: FindingsTabProps) {
  const { data, isLoading, error } = useSWR(
    `/api/cases/${caseId}/findings`,
    () => api.getFindings(caseId)
  )
  
  const findings = data?.findings || []
  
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
          <p>Failed to load findings</p>
        </CardContent>
      </Card>
    )
  }
  
  if (findings.length === 0) {
    return (
      <Card>
        <CardContent className="text-center py-12">
          <Eye className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
          <h3 className="text-lg font-medium mb-2">No Findings Yet</h3>
          <p className="text-muted-foreground">
            Findings will appear here as the investigation progresses
          </p>
        </CardContent>
      </Card>
    )
  }
  
  // Group findings by status
  const confirmedFindings = findings.filter(f => f.status === 'confirmed')
  const inferredFindings = findings.filter(f => f.status === 'inferred')
  const retractedFindings = findings.filter(f => f.status === 'retracted')
  
  return (
    <div className="space-y-6">
      {/* Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-green-600">Confirmed Findings</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{confirmedFindings.length}</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-yellow-600">Inferred Findings</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{inferredFindings.length}</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-red-600">Retracted Findings</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{retractedFindings.length}</div>
          </CardContent>
        </Card>
      </div>
      
      {/* Findings list */}
      <div className="space-y-4">
        {/* Confirmed findings */}
        {confirmedFindings.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold mb-4 flex items-center">
              <Shield className="h-5 w-5 mr-2 text-green-500" />
              Confirmed Findings
            </h3>
            <div className="space-y-3">
              {confirmedFindings.map((finding) => (
                <Card key={finding.id} className="border-green-200">
                  <CardHeader className="pb-3">
                    <div className="flex items-start justify-between">
                      <CardTitle className="text-base">{finding.title}</CardTitle>
                      <div className="flex items-center space-x-2">
                        <Badge variant="success">CONFIRMED</Badge>
                        <Badge variant="outline">{Math.round(finding.confidence * 100)}%</Badge>
                      </div>
                    </div>
                    <CardDescription>
                      {finding.category.replace('_', ' ').toLowerCase()} • {formatDate(finding.created_at)}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm mb-3">{finding.description}</p>
                    <div className="flex items-center space-x-2">
                      <Progress value={finding.confidence * 100} className="flex-1 h-2" />
                      <span className="text-xs text-muted-foreground w-12">
                        {Math.round(finding.confidence * 100)}%
                      </span>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}
        
        {/* Inferred findings */}
        {inferredFindings.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold mb-4 flex items-center">
              <AlertTriangle className="h-5 w-5 mr-2 text-yellow-500" />
              Inferred Findings
            </h3>
            <div className="space-y-3">
              {inferredFindings.map((finding) => (
                <Card key={finding.id} className="border-yellow-200">
                  <CardHeader className="pb-3">
                    <div className="flex items-start justify-between">
                      <CardTitle className="text-base">{finding.title}</CardTitle>
                      <div className="flex items-center space-x-2">
                        <Badge variant="warning">INFERRED</Badge>
                        <Badge variant="outline">{Math.round(finding.confidence * 100)}%</Badge>
                      </div>
                    </div>
                    <CardDescription>
                      {finding.category.replace('_', ' ').toLowerCase()} • {formatDate(finding.created_at)}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm mb-3">{finding.description}</p>
                    <div className="flex items-center space-x-2">
                      <Progress value={finding.confidence * 100} className="flex-1 h-2" />
                      <span className="text-xs text-muted-foreground w-12">
                        {Math.round(finding.confidence * 100)}%
                      </span>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}