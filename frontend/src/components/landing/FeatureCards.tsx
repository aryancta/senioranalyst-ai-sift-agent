'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  Shield, 
  GitBranch, 
  Target, 
  RefreshCw, 
  FileText, 
  Zap,
  Network,
  CheckCircle2,
  AlertTriangle
} from 'lucide-react'

export function FeatureCards() {
  const features = [
    {
      icon: Shield,
      title: 'Guardrailed MCP Functions',
      description: '12+ typed forensic functions with strict schemas. No destructive shell access.',
      highlights: [
        'System overview & timelines',
        'Event log analysis', 
        'Malware triage & YARA scanning',
        'Autorun & persistence detection'
      ]
    },
    {
      icon: GitBranch,
      title: 'Investigation State Machine',
      description: 'Mirrors senior analyst workflow with explicit phases and transition rules.',
      highlights: [
        'TRIAGE → SCOPING → DEEP_ANALYSIS',
        'SYNTHESIS → REPORTING',
        'Resume from any phase',
        'Phase-specific tool restrictions'
      ]
    },
    {
      icon: Network,
      title: 'Evidence Graph & Audit Trail',
      description: 'Every conclusion traces back to specific tool runs and evidence nodes.',
      highlights: [
        'Interactive D3.js visualization',
        'Processes, files, logs, network',
        'Full provenance tracking',
        'Machine-readable JSON output'
      ]
    },
    {
      icon: CheckCircle2,
      title: 'Findings Classification',
      description: 'CONFIRMED vs INFERRED with confidence scores and evidence references.',
      highlights: [
        'Confidence scoring 0-100%',
        'MITRE ATT&CK categorization',
        'Evidence cross-references',
        'Uncertainty flagging'
      ]
    },
    {
      icon: RefreshCw,
      title: 'Self-Correction Loops',
      description: 'Detects contradictions, validates hypotheses, and adjusts confidence.',
      highlights: [
        'Consistency validation',
        'Conflicting evidence detection',
        'Targeted re-analysis',
        'Finding retraction capability'
      ]
    },
    {
      icon: Zap,
      title: 'Autonomous Execution',
      description: 'Full end-to-end investigation from case creation to final report.',
      highlights: [
        'Real-time WebSocket updates',
        'CLI and web interface',
        'Report generation',
        'Demo case library'
      ]
    }
  ]
  
  return (
    <section className="py-20 px-4 bg-muted/20">
      <div className="container mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-4">
            Built for <span className="text-gradient">High-Stakes</span> Incident Response
          </h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            Architectural guardrails and explicit workflows ensure reliable, auditable investigations
            that DFIR teams can trust in production environments.
          </p>
        </div>
        
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon
            return (
              <Card key={index} className="glass h-full">
                <CardHeader>
                  <div className="mb-4">
                    <Icon className="h-10 w-10 text-primary" />
                  </div>
                  <CardTitle className="text-xl">{feature.title}</CardTitle>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2">
                    {feature.highlights.map((highlight, idx) => (
                      <li key={idx} className="flex items-start text-sm text-muted-foreground">
                        <div className="h-1.5 w-1.5 rounded-full bg-primary mt-2 mr-3 flex-shrink-0" />
                        {highlight}
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            )
          })}
        </div>
        
        {/* Additional info */}
        <div className="mt-16 text-center">
          <div className="glass p-6 rounded-lg max-w-4xl mx-auto">
            <div className="flex items-center justify-center mb-4">
              <AlertTriangle className="h-6 w-6 text-yellow-500 mr-2" />
              <h3 className="text-xl font-semibold">Why Not Just Give LLM Shell Access?</h3>
            </div>
            <p className="text-muted-foreground leading-relaxed">
              Raw shell access leads to hallucinations, evidence destruction, and poor auditability. 
              SeniorAnalyst-AI uses <strong>typed MCP functions</strong> with strict schemas, 
              <strong>explicit state machines</strong> instead of prompt engineering, 
              and <strong>persistent evidence graphs</strong> for full traceability.
              Every conclusion can be defended in post-incident reviews and legal proceedings.
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}