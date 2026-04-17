'use client'

import useSWR from 'swr'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { api } from '@/lib/api'
import { Case } from '@/lib/types'
import { formatDate, getStatusBadgeVariant } from '@/lib/utils'
import { 
  TrendingUp, 
  Shield, 
  AlertTriangle, 
  Clock, 
  Target,
  FileSearch,
  Activity,
  CheckCircle2
} from 'lucide-react'

interface OverviewTabProps {
  caseId: string
  case: Case
}

export function OverviewTab({ caseId, case: caseData }: OverviewTabProps) {
  const { data: findingsData } = useSWR(
    `/api/cases/${caseId}/findings`,
    () => api.getFindings(caseId)
  )
  
  const { data: toolRunsData } = useSWR(
    `/api/cases/${caseId}/tool-runs`,
    () => api.getToolRuns(caseId)
  )
  
  const findings = findingsData?.findings || []
  const toolRuns = toolRunsData?.tool_runs || []
  
  // Calculate statistics
  const highConfidenceFindings = findings.filter(f => f.confidence > 0.7)
  const recentActivity = toolRuns
    .filter(t => t.completed_at)
    .sort((a, b) => new Date(b.completed_at!).getTime() - new Date(a.completed_at!).getTime())
    .slice(0, 5)
  
  const phaseProgress = (caseData.phases.filter(p => p.status === 'completed').length / caseData.phases.length) * 100
  
  return (
    <div className="space-y-6">
      {/* Summary cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Findings</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{caseData.stats.findings_total}</div>
            <p className="text-xs text-muted-foreground">
              {caseData.stats.findings_confirmed} confirmed, {caseData.stats.findings_inferred} inferred
            </p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Confidence</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-500">{highConfidenceFindings.length}</div>
            <p className="text-xs text-muted-foreground">
              Findings with >70% confidence
            </p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Tool Executions</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{toolRuns.length}</div>
            <p className="text-xs text-muted-foreground">
              {toolRuns.filter(t => t.status === 'success').length} successful
            </p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Self-Check Cycles</CardTitle>
            <CheckCircle2 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-500">{caseData.stats.self_checks}</div>
            <p className="text-xs text-muted-foreground">
              Consistency validations
            </p>
          </CardContent>
        </Card>
      </div>
      
      {/* Progress and status */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <TrendingUp className="h-5 w-5" />
              <span>Investigation Progress</span>
            </CardTitle>
            <CardDescription>
              Current phase: {caseData.current_phase.replace('_', ' ').toUpperCase()}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span>Overall Progress</span>
                <span>{Math.round(phaseProgress)}%</span>
              </div>
              <Progress value={phaseProgress} />
            </div>
            
            <div className="space-y-3">
              {caseData.phases.map((phase, index) => (
                <div key={phase.name} className="flex items-center justify-between text-sm">
                  <div className="flex items-center space-x-2">
                    <span className="w-2 h-2 rounded-full bg-primary" />
                    <span>{phase.name.replace('_', ' ').toUpperCase()}</span>
                  </div>
                  <Badge variant={getStatusBadgeVariant(phase.status)} className="text-xs">
                    {phase.status.toUpperCase()}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5" />
              <span>Recent Activity</span>
            </CardTitle>
            <CardDescription>
              Latest tool executions and findings
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {recentActivity.length > 0 ? (
                recentActivity.map((run) => (
                  <div key={run.id} className="flex items-center justify-between text-sm">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 rounded-full bg-blue-500" />
                      <span className="font-mono text-xs">{run.function_name}</span>
                    </div>
                    <span className="text-muted-foreground">
                      {formatDate(run.completed_at!)}
                    </span>
                  </div>
                ))
              ) : (
                <div className="text-center text-muted-foreground py-4">
                  No activity recorded yet
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
      
      {/* Key findings preview */}
      {highConfidenceFindings.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <AlertTriangle className="h-5 w-5 text-yellow-500" />
              <span>High-Priority Findings</span>
            </CardTitle>
            <CardDescription>
              Findings with high confidence scores requiring attention
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {highConfidenceFindings.slice(0, 3).map((finding) => (
                <div key={finding.id} className="flex items-start justify-between p-4 border rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <h4 className="font-medium">{finding.title}</h4>
                      <Badge variant={getStatusBadgeVariant(finding.status)}>
                        {finding.status.toUpperCase()}
                      </Badge>
                    </div>
                    <p className="text-sm text-muted-foreground line-clamp-2">
                      {finding.description}
                    </p>
                    <div className="flex items-center space-x-2 mt-2">
                      <span className="text-xs text-muted-foreground">
                        Confidence: {Math.round(finding.confidence * 100)}%
                      </span>
                      <span className="text-xs text-muted-foreground">•</span>
                      <span className="text-xs text-muted-foreground">
                        {finding.category.replace('_', ' ').toLowerCase()}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}