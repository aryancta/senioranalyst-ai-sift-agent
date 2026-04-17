'use client'

import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { 
  Search, 
  Scope, 
  Microscope, 
  GitMerge, 
  FileText,
  ArrowRight
} from 'lucide-react'

export function HowItWorks() {
  const phases = [
    {
      name: 'TRIAGE',
      icon: Search,
      title: 'System Triage',
      description: 'Basic system overview, user enumeration, and initial timeline extraction',
      tools: ['get_system_overview', 'extract_mft_timeline', 'list_users'],
      color: 'bg-blue-500'
    },
    {
      name: 'SCOPING', 
      icon: Scope,
      title: 'Scope Analysis',
      description: 'Persistence mechanisms, autoruns, and program execution artifacts',
      tools: ['list_autoruns', 'analyze_prefetch', 'list_scheduled_tasks'],
      color: 'bg-green-500'
    },
    {
      name: 'DEEP_ANALYSIS',
      icon: Microscope,
      title: 'Deep Analysis',
      description: 'Event log analysis, malware triage, and YARA scanning',
      tools: ['parse_windows_event_logs', 'triage_suspicious_binaries', 'yara_scan_path'],
      color: 'bg-orange-500'
    },
    {
      name: 'SYNTHESIS',
      icon: GitMerge, 
      title: 'Synthesis',
      description: 'Cross-correlation, consistency validation, and hypothesis testing',
      tools: ['self_check_routines', 'finding_generation', 'cross_correlation'],
      color: 'bg-purple-500'
    },
    {
      name: 'REPORTING',
      icon: FileText,
      title: 'Reporting',
      description: 'Generate human-readable report and machine-readable audit trail',
      tools: ['report_generation', 'evidence_graph_export', 'audit_log'],
      color: 'bg-cyan-500'
    }
  ]
  
  return (
    <section className="py-20 px-4">
      <div className="container mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-4">
            <span className="text-gradient">Senior Analyst</span> Workflow
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
            The investigation follows a disciplined 5-phase approach that mirrors how experienced 
            DFIR practitioners work. Each phase has specific tools, transition criteria, and self-check routines.
          </p>
        </div>
        
        {/* Phase flow visualization */}
        <div className="relative">
          {/* Desktop horizontal layout */}
          <div className="hidden lg:flex items-center justify-between mb-16">
            {phases.map((phase, index) => (
              <div key={phase.name} className="flex items-center">
                <Card className="glass w-64 h-48 relative overflow-hidden group hover:glow transition-all duration-300">
                  <CardContent className="p-6 h-full flex flex-col">
                    {/* Phase indicator */}
                    <div className="flex items-center justify-between mb-4">
                      <Badge variant="outline" className="text-xs font-mono">
                        {index + 1}. {phase.name}
                      </Badge>
                      <div className={`p-2 rounded-full ${phase.color}/20`}>
                        <phase.icon className={`h-5 w-5 text-${phase.color.split('-')[1]}-500`} />
                      </div>
                    </div>
                    
                    {/* Content */}
                    <h3 className="font-semibold mb-2">{phase.title}</h3>
                    <p className="text-sm text-muted-foreground mb-4 flex-1">
                      {phase.description}
                    </p>
                    
                    {/* Tools */}
                    <div className="space-y-1">
                      {phase.tools.slice(0, 2).map((tool) => (
                        <div key={tool} className="text-xs font-mono bg-muted/50 px-2 py-1 rounded">
                          {tool}
                        </div>
                      ))}
                      {phase.tools.length > 2 && (
                        <div className="text-xs text-muted-foreground">
                          +{phase.tools.length - 2} more...
                        </div>
                      )}
                    </div>
                  </CardContent>
                  
                  {/* Hover effect */}
                  <div className={`absolute inset-0 ${phase.color}/5 opacity-0 group-hover:opacity-100 transition-opacity`} />
                </Card>
                
                {/* Arrow */}
                {index < phases.length - 1 && (
                  <ArrowRight className="h-6 w-6 text-muted-foreground mx-4" />
                )}
              </div>
            ))}
          </div>
          
          {/* Mobile vertical layout */}
          <div className="lg:hidden space-y-6">
            {phases.map((phase, index) => (
              <div key={phase.name}>
                <Card className="glass">
                  <CardContent className="p-6">
                    <div className="flex items-start space-x-4">
                      <div className={`p-3 rounded-full ${phase.color}/20 flex-shrink-0`}>
                        <phase.icon className={`h-6 w-6 text-${phase.color.split('-')[1]}-500`} />
                      </div>
                      
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <Badge variant="outline" className="text-xs font-mono">
                            {index + 1}. {phase.name}
                          </Badge>
                        </div>
                        
                        <h3 className="font-semibold mb-2">{phase.title}</h3>
                        <p className="text-sm text-muted-foreground mb-4">
                          {phase.description}
                        </p>
                        
                        <div className="flex flex-wrap gap-2">
                          {phase.tools.map((tool) => (
                            <span key={tool} className="text-xs font-mono bg-muted/50 px-2 py-1 rounded">
                              {tool}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
                
                {index < phases.length - 1 && (
                  <div className="flex justify-center my-4">
                    <ArrowRight className="h-6 w-6 text-muted-foreground rotate-90" />
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
        
        {/* Key principles */}
        <div className="mt-16 grid md:grid-cols-3 gap-8">
          <Card className="glass text-center p-6">
            <h3 className="font-semibold mb-2 text-primary">Explicit Transitions</h3>
            <p className="text-sm text-muted-foreground">
              Phases advance based on completion criteria, not arbitrary LLM decisions
            </p>
          </Card>
          
          <Card className="glass text-center p-6">
            <h3 className="font-semibold mb-2 text-accent">Tool Restrictions</h3>
            <p className="text-sm text-muted-foreground">
              Each phase limits available functions to prevent random tool thrashing
            </p>
          </Card>
          
          <Card className="glass text-center p-6">
            <h3 className="font-semibold mb-2 text-green-500">Resume Capability</h3>
            <p className="text-sm text-muted-foreground">
              Investigation can resume from any phase if interrupted or failed
            </p>
          </Card>
        </div>
      </div>
    </section>
  )
}