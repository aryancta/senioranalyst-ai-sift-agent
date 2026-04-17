'use client'

import { Button } from '@/components/ui/button'
import Link from 'next/link'
import { Play, Zap, Shield, Target } from 'lucide-react'

export function Hero() {
  return (
    <section className="py-20 px-4">
      <div className="container mx-auto text-center">
        {/* Main headline */}
        <div className="mb-8">
          <h1 className="text-5xl md:text-7xl font-bold mb-6 leading-tight">
            <span className="text-gradient">Autonomous</span> IR Agent
            <br />
            for <span className="text-gradient">SANS SIFT</span>
          </h1>
          
          <p className="text-xl md:text-2xl text-muted-foreground max-w-3xl mx-auto leading-relaxed">
            Incident responders can't keep up with AI-accelerated attackers. 
            <br />
            <strong className="text-foreground">SeniorAnalyst-AI</strong> thinks like a senior analyst, 
            with guardrails that ensure safe, auditable investigations.
          </p>
        </div>
        
        {/* Problem statement */}
        <div className="mb-12 p-6 glass rounded-lg max-w-4xl mx-auto">
          <div className="flex items-center justify-center mb-4">
            <Zap className="h-6 w-6 text-yellow-500 mr-2" />
            <h2 className="text-xl font-semibold">The Speed Gap</h2>
          </div>
          <p className="text-muted-foreground">
            Adversaries escalate from initial access to domain dominance in <strong>minutes</strong>, 
            while humans are still loading tools and manually pivoting through evidence.
          </p>
        </div>
        
        {/* Key innovations */}
        <div className="grid md:grid-cols-3 gap-6 mb-12 max-w-4xl mx-auto">
          <div className="glass p-6 rounded-lg">
            <Shield className="h-8 w-8 text-primary mx-auto mb-3" />
            <h3 className="font-semibold mb-2">Typed MCP Functions</h3>
            <p className="text-sm text-muted-foreground">
              Safe, high-level forensic operations instead of raw shell access
            </p>
          </div>
          
          <div className="glass p-6 rounded-lg">
            <Target className="h-8 w-8 text-accent mx-auto mb-3" />
            <h3 className="font-semibold mb-2">Evidence Graph</h3>
            <p className="text-sm text-muted-foreground">
              Full auditability - every conclusion traces back to specific evidence
            </p>
          </div>
          
          <div className="glass p-6 rounded-lg">
            <Shield className="h-8 w-8 text-green-500 mx-auto mb-3" />
            <h3 className="font-semibold mb-2">Self-Correction</h3>
            <p className="text-sm text-muted-foreground">
              Architectural guardrails and consistency validation, not prompt magic
            </p>
          </div>
        </div>
        
        {/* Call to action */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
          <Button size="lg" className="glow" asChild>
            <Link href="/cases/new">
              <Target className="h-5 w-5 mr-2" />
              Start New Investigation
            </Link>
          </Button>
          
          <Button size="lg" variant="outline" asChild>
            <Link href="#demo-cases">
              <Play className="h-5 w-5 mr-2" />
              Run Demo Case
            </Link>
          </Button>
        </div>
        
        {/* Tech stack indicator */}
        <div className="mt-16 text-center">
          <p className="text-sm text-muted-foreground mb-4">
            Built with modern stack for production deployment
          </p>
          <div className="flex flex-wrap justify-center items-center gap-6 text-xs text-muted-foreground">
            <span>FastAPI + Python</span>
            <span>•</span>
            <span>Next.js 14 + TypeScript</span>
            <span>•</span>
            <span>MCP Protocol</span>
            <span>•</span>
            <span>D3.js Visualization</span>
            <span>•</span>
            <span>Docker Deployment</span>
          </div>
        </div>
      </div>
    </section>
  )
}