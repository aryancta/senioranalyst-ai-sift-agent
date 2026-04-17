'use client'

import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Case } from '@/lib/types'
import { formatDate, getStatusBadgeVariant } from '@/lib/utils'
import { ArrowLeft, Download, ExternalLink, PlayCircle, PauseCircle } from 'lucide-react'
import Link from 'next/link'

interface CaseHeaderProps {
  case: Case
}

export function CaseHeader({ case: caseData }: CaseHeaderProps) {
  const handleDownloadReport = () => {
    window.open(`/api/cases/${caseData.id}/report`, '_blank')
  }
  
  return (
    <div className="border-b bg-card">
      <div className="container mx-auto px-4 py-6">
        {/* Breadcrumb */}
        <div className="flex items-center space-x-2 mb-4 text-sm text-muted-foreground">
          <Link href="/cases" className="hover:text-foreground transition-colors">
            Cases
          </Link>
          <span>/</span>
          <span className="text-foreground">{caseData.name}</span>
        </div>
        
        {/* Main header */}
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="flex-1">
            <div className="flex items-center space-x-3 mb-2">
              <h1 className="text-3xl font-bold">{caseData.name}</h1>
              <Badge variant={getStatusBadgeVariant(caseData.status)}>
                {caseData.status.toUpperCase()}
              </Badge>
              <Badge variant={caseData.mode === 'demo' ? 'secondary' : 'outline'}>
                {caseData.mode.toUpperCase()}
              </Badge>
            </div>
            
            <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
              <div>
                <span className="font-medium">ID:</span> {caseData.id.slice(0, 12)}...
              </div>
              <div>
                <span className="font-medium">Created:</span> {formatDate(caseData.created_at)}
              </div>
              <div>
                <span className="font-medium">Updated:</span> {formatDate(caseData.updated_at)}
              </div>
              <div>
                <span className="font-medium">Host Role:</span> {caseData.host_role.replace('_', ' ')}
              </div>
              {caseData.time_range?.start && (
                <div>
                  <span className="font-medium">Time Range:</span> {formatDate(caseData.time_range.start)}
                  {caseData.time_range.end && ` - ${formatDate(caseData.time_range.end)}`}
                </div>
              )}
            </div>
          </div>
          
          {/* Actions */}
          <div className="flex items-center space-x-2">
            <Button variant="ghost" size="sm" asChild>
              <Link href="/cases">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Cases
              </Link>
            </Button>
            
            {caseData.status === 'completed' && (
              <Button variant="outline" size="sm" onClick={handleDownloadReport}>
                <Download className="h-4 w-4 mr-2" />
                Download Report
              </Button>
            )}
            
            {caseData.status === 'running' && (
              <Button variant="outline" size="sm" disabled>
                <PauseCircle className="h-4 w-4 mr-2" />
                Running...
              </Button>
            )}
            
            {caseData.status === 'pending' && (
              <Button size="sm">
                <PlayCircle className="h-4 w-4 mr-2" />
                Start Investigation
              </Button>
            )}
          </div>
        </div>
        
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-6 border-t">
          <div className="text-center">
            <div className="text-2xl font-bold text-primary">{caseData.stats.findings_total}</div>
            <div className="text-sm text-muted-foreground">Total Findings</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-500">{caseData.stats.findings_confirmed}</div>
            <div className="text-sm text-muted-foreground">Confirmed</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-yellow-500">{caseData.stats.findings_inferred}</div>
            <div className="text-sm text-muted-foreground">Inferred</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-500">{caseData.stats.self_checks}</div>
            <div className="text-sm text-muted-foreground">Self-Check Cycles</div>
          </div>
        </div>
      </div>
    </div>
  )
}