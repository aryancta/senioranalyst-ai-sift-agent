'use client'

import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Case } from '@/lib/types'
import { formatDate } from '@/lib/utils'
import { Clock, Shield, Zap, AlertTriangle } from 'lucide-react'

interface StatusBannerProps {
  case: Case
}

export function StatusBanner({ case: caseData }: StatusBannerProps) {
  // Calculate progress based on completed phases
  const completedPhases = caseData.phases.filter(p => p.status === 'completed').length
  const totalPhases = caseData.phases.length
  const progress = (completedPhases / totalPhases) * 100
  
  // Get current phase info
  const currentPhase = caseData.phases.find(p => p.name === caseData.current_phase)
  
  const getStatusContent = () => {
    switch (caseData.status) {
      case 'running':
        return {
          icon: <Zap className="h-5 w-5 text-blue-500" />,
          title: 'Investigation Running',
          description: `Currently executing ${caseData.current_phase.replace('_', ' ')} phase`,
          color: 'border-blue-200 bg-blue-50/10'
        }
      case 'completed':
        return {
          icon: <Shield className="h-5 w-5 text-green-500" />,
          title: 'Investigation Completed',
          description: 'All phases completed successfully. Report generated.',
          color: 'border-green-200 bg-green-50/10'
        }
      case 'error':
        return {
          icon: <AlertTriangle className="h-5 w-5 text-red-500" />,
          title: 'Investigation Failed',
          description: 'Error occurred during investigation execution',
          color: 'border-red-200 bg-red-50/10'
        }
      default:
        return {
          icon: <Clock className="h-5 w-5 text-yellow-500" />,
          title: 'Investigation Pending',
          description: 'Waiting to start autonomous investigation',
          color: 'border-yellow-200 bg-yellow-50/10'
        }
    }
  }
  
  const statusContent = getStatusContent()
  
  return (
    <div className={`border-b ${statusContent.color}`}>
      <div className="container mx-auto px-4 py-4">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          {/* Status info */}
          <div className="flex items-center space-x-4">
            {statusContent.icon}
            <div>
              <h3 className="font-semibold">{statusContent.title}</h3>
              <p className="text-sm text-muted-foreground">
                {statusContent.description}
              </p>
            </div>
          </div>
          
          {/* Progress and stats */}
          <div className="flex flex-col lg:items-end space-y-2 min-w-0 lg:min-w-[300px]">
            {/* Progress bar */}
            {caseData.status === 'running' && (
              <div className="w-full lg:w-64">
                <div className="flex justify-between text-xs text-muted-foreground mb-1">
                  <span>Progress</span>
                  <span>{Math.round(progress)}%</span>
                </div>
                <Progress value={progress} className="h-2" />
              </div>
            )}
            
            {/* Stats */}
            <div className="flex items-center space-x-4 text-sm text-muted-foreground">
              <div className="flex items-center space-x-1">
                <Badge variant="outline" className="text-xs">
                  {completedPhases}/{totalPhases}
                </Badge>
                <span>phases</span>
              </div>
              
              <div className="flex items-center space-x-1">
                <Badge variant="outline" className="text-xs">
                  {caseData.stats.self_checks}
                </Badge>
                <span>self-checks</span>
              </div>
              
              <div>
                Updated: {formatDate(caseData.updated_at)}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}