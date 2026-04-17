'use client'

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  Play, 
  Loader2,
  Shield,
  Users,
  Download,
  AlertTriangle,
  Network,
  FileX
} from 'lucide-react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'

export function DemoCasesSection() {
  const [loading, setLoading] = useState<string | null>(null)
  const router = useRouter()
  
  const demoCases = [
    {
      id: 'demo-ransomware',
      title: 'Ransomware on Workstation',
      description: 'Complete ransomware attack simulation with file encryption, persistence mechanisms, and C2 communication.',
      icon: Shield,
      category: 'Malware Analysis',
      severity: 'Critical',
      highlights: [
        'PowerShell obfuscation & execution',
        'Service installation for persistence', 
        'External C2 communications',
        'File encryption indicators',
        'YARA rule matches'
      ],
      estimatedTime: '2-3 minutes'
    },
    {
      id: 'demo-lateral-movement',
      title: 'Lateral Movement Investigation',
      description: 'Multi-host compromise scenario showing attacker movement from initial access through domain escalation.',
      icon: Network,
      category: 'Advanced Persistent Threat',
      severity: 'High', 
      highlights: [
        'Credential theft & reuse',
        'Remote process execution',
        'Cross-host timeline correlation',
        'Privilege escalation',
        'Domain admin compromise'
      ],
      estimatedTime: '3-4 minutes'
    },
    {
      id: 'demo-insider-threat',
      title: 'Insider Threat Data Exfiltration',
      description: 'Malicious insider scenario with unusual file access patterns and suspicious network transfers.',
      icon: Users,
      category: 'Insider Threat',
      severity: 'Medium',
      highlights: [
        'Unusual off-hours activity',
        'Large file access patterns',
        'Data staging behavior',
        'External upload attempts',
        'User behavior analysis'
      ],
      estimatedTime: '2-3 minutes'
    }
  ]
  
  const handleRunDemo = async (demoId: string) => {
    setLoading(demoId)
    try {
      const response = await api.runDemoCase(demoId)
      // Redirect to case detail page
      router.push(`/cases/${response.case_id}`)
    } catch (error) {
      console.error('Failed to run demo case:', error)
    } finally {
      setLoading(null)
    }
  }
  
  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'destructive'
      case 'high': return 'warning' 
      case 'medium': return 'secondary'
      default: return 'outline'
    }
  }
  
  return (
    <section id="demo-cases" className="py-20 px-4 bg-muted/10">
      <div className="container mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-4">
            Try <span className="text-gradient">Demo Cases</span>
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
            Experience the autonomous investigation capabilities with pre-built scenarios. 
            Watch the agent work through real-world attack patterns in real-time.
          </p>
        </div>
        
        <div className="grid lg:grid-cols-3 gap-8 mb-12">
          {demoCases.map((demoCase) => {
            const Icon = demoCase.icon
            const isLoading = loading === demoCase.id
            
            return (
              <Card key={demoCase.id} className="glass h-full flex flex-col">
                <CardHeader>
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 bg-primary/20 rounded-lg">
                        <Icon className="h-6 w-6 text-primary" />
                      </div>
                      <div>
                        <Badge variant={getSeverityColor(demoCase.severity)} className="text-xs">
                          {demoCase.severity}
                        </Badge>
                      </div>
                    </div>
                    <Badge variant="outline" className="text-xs">
                      {demoCase.category}
                    </Badge>
                  </div>
                  
                  <CardTitle className="text-xl">{demoCase.title}</CardTitle>
                  <CardDescription className="text-base leading-relaxed">
                    {demoCase.description}
                  </CardDescription>
                </CardHeader>
                
                <CardContent className="flex-1 flex flex-col">
                  <div className="mb-6">
                    <h4 className="font-medium mb-3 text-sm">Investigation Highlights:</h4>
                    <ul className="space-y-2">
                      {demoCase.highlights.map((highlight, idx) => (
                        <li key={idx} className="flex items-start text-sm text-muted-foreground">
                          <div className="h-1.5 w-1.5 rounded-full bg-primary mt-2 mr-3 flex-shrink-0" />
                          {highlight}
                        </li>
                      ))}
                    </ul>
                  </div>
                  
                  <div className="mt-auto space-y-4">
                    <div className="flex items-center justify-between text-sm text-muted-foreground">
                      <span>Estimated runtime:</span>
                      <span className="font-medium">{demoCase.estimatedTime}</span>
                    </div>
                    
                    <Button 
                      className="w-full" 
                      onClick={() => handleRunDemo(demoCase.id)}
                      disabled={isLoading}
                    >
                      {isLoading ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Starting Investigation...
                        </>
                      ) : (
                        <>
                          <Play className="h-4 w-4 mr-2" />
                          Run Demo Case
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
        
        {/* Demo info */}
        <div className="glass p-6 rounded-lg max-w-4xl mx-auto">
          <div className="flex items-start space-x-4">
            <AlertTriangle className="h-6 w-6 text-yellow-500 flex-shrink-0 mt-1" />
            <div>
              <h3 className="font-semibold mb-2">Demo Mode Information</h3>
              <div className="text-muted-foreground space-y-2 text-sm">
                <p>
                  Demo cases use pre-recorded MCP responses to simulate realistic investigation scenarios 
                  without requiring a live SANS SIFT environment. All features work identically to live mode.
                </p>
                <div className="flex flex-wrap gap-4 mt-4 text-xs">
                  <span>✓ Real-time phase progression</span>
                  <span>✓ Interactive evidence graph</span>
                  <span>✓ Full investigation reports</span>
                  <span>✓ Self-correction cycles</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}