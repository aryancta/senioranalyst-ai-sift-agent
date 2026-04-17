'use client'

import { Badge } from '@/components/ui/badge'
import { Phase } from '@/lib/types'
import { formatDate, getStatusColor } from '@/lib/utils'
import { 
  CheckCircle, 
  Circle, 
  Loader2, 
  XCircle, 
  Search,
  Scope,
  Microscope,
  GitMerge,
  FileText 
} from 'lucide-react'

interface PhaseStepperProps {
  phases: Phase[]
  currentPhase: string
}

const phaseIcons = {
  triage: Search,
  scoping: Scope,
  deep_analysis: Microscope,
  synthesis: GitMerge,
  reporting: FileText,
}

const phaseColors = {
  triage: 'text-blue-500',
  scoping: 'text-green-500',
  deep_analysis: 'text-orange-500',
  synthesis: 'text-purple-500',
  reporting: 'text-cyan-500',
}

export function PhaseStepper({ phases, currentPhase }: PhaseStepperProps) {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-6 w-6 text-green-500" />
      case 'in_progress':
        return <Loader2 className="h-6 w-6 text-blue-500 animate-spin" />
      case 'error':
        return <XCircle className="h-6 w-6 text-red-500" />
      default:
        return <Circle className="h-6 w-6 text-muted-foreground" />
    }
  }
  
  return (
    <div className="w-full">
      {/* Desktop horizontal stepper */}
      <div className="hidden lg:flex justify-between items-center">
        {phases.map((phase, index) => {
          const Icon = phaseIcons[phase.name as keyof typeof phaseIcons] || Circle
          const isActive = phase.name === currentPhase
          const colorClass = phaseColors[phase.name as keyof typeof phaseColors] || 'text-muted-foreground'
          
          return (
            <div key={phase.name} className="flex items-center flex-1">
              {/* Phase indicator */}
              <div className={`flex items-center space-x-3 ${isActive ? 'scale-110' : ''} transition-transform`}>
                <div className="relative">
                  {getStatusIcon(phase.status)}
                  <Icon className={`h-3 w-3 absolute -bottom-1 -right-1 ${colorClass} bg-background rounded-full`} />
                </div>
                
                <div className="text-left">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className={`font-semibold ${isActive ? 'text-foreground' : 'text-muted-foreground'}`}>
                      {phase.name.replace('_', ' ').toUpperCase()}
                    </span>
                    <Badge variant="outline" className="text-xs">
                      {index + 1}
                    </Badge>
                  </div>
                  
                  {phase.started_at && (
                    <div className="text-xs text-muted-foreground">
                      Started: {formatDate(phase.started_at)}
                    </div>
                  )}
                  
                  {phase.completed_at && (
                    <div className="text-xs text-green-600">
                      Completed: {formatDate(phase.completed_at)}
                    </div>
                  )}
                </div>
              </div>
              
              {/* Connector line */}
              {index < phases.length - 1 && (
                <div className="flex-1 h-px bg-border mx-4" />
              )}
            </div>
          )
        })}
      </div>
      
      {/* Mobile vertical stepper */}
      <div className="lg:hidden space-y-4">
        {phases.map((phase, index) => {
          const Icon = phaseIcons[phase.name as keyof typeof phaseIcons] || Circle
          const isActive = phase.name === currentPhase
          const colorClass = phaseColors[phase.name as keyof typeof phaseColors] || 'text-muted-foreground'
          
          return (
            <div key={phase.name} className="flex items-start space-x-4">
              <div className="flex flex-col items-center">
                <div className="relative">
                  {getStatusIcon(phase.status)}
                  <Icon className={`h-3 w-3 absolute -bottom-1 -right-1 ${colorClass} bg-background rounded-full`} />
                </div>
                {index < phases.length - 1 && (
                  <div className="w-px h-8 bg-border mt-2" />
                )}
              </div>
              
              <div className="flex-1 pb-4">
                <div className="flex items-center space-x-2 mb-1">
                  <span className={`font-semibold ${isActive ? 'text-foreground' : 'text-muted-foreground'}`}>
                    {phase.name.replace('_', ' ').toUpperCase()}
                  </span>
                  <Badge variant="outline" className="text-xs">
                    {index + 1}
                  </Badge>
                </div>
                
                <div className="text-sm text-muted-foreground space-y-1">
                  {phase.started_at && (
                    <div>Started: {formatDate(phase.started_at)}</div>
                  )}
                  {phase.completed_at && (
                    <div className="text-green-600">Completed: {formatDate(phase.completed_at)}</div>
                  )}
                  {phase.status === 'in_progress' && (
                    <div className="text-blue-500">In progress...</div>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}