'use client'

import { NewCaseForm } from '@/components/cases/NewCaseForm'
import { ArrowLeft, Info } from 'lucide-react'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function NewCasePage() {
  return (
    <div className="container mx-auto py-8 px-4 max-w-4xl">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center space-x-4 mb-4">
          <Button variant="ghost" size="sm" asChild>
            <Link href="/cases">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Cases
            </Link>
          </Button>
        </div>
        
        <h1 className="text-3xl font-bold mb-2">Start New Investigation</h1>
        <p className="text-muted-foreground">
          Create and launch an autonomous incident response investigation
        </p>
      </div>
      
      {/* Information card */}
      <Card className="mb-8 border-blue-200 bg-blue-50/10">
        <CardHeader>
          <CardTitle className="flex items-center text-lg">
            <Info className="h-5 w-5 mr-2 text-blue-500" />
            Investigation Process
          </CardTitle>
          <CardDescription>
            The autonomous agent will execute a 5-phase investigation workflow
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid sm:grid-cols-5 gap-4 text-sm">
            <div>
              <div className="font-medium text-blue-500">1. TRIAGE</div>
              <div className="text-muted-foreground">System overview, timelines</div>
            </div>
            <div>
              <div className="font-medium text-green-500">2. SCOPING</div>
              <div className="text-muted-foreground">Autoruns, persistence</div>
            </div>
            <div>
              <div className="font-medium text-orange-500">3. ANALYSIS</div>
              <div className="text-muted-foreground">Logs, malware triage</div>
            </div>
            <div>
              <div className="font-medium text-purple-500">4. SYNTHESIS</div>
              <div className="text-muted-foreground">Cross-correlation</div>
            </div>
            <div>
              <div className="font-medium text-cyan-500">5. REPORTING</div>
              <div className="text-muted-foreground">Generate report</div>
            </div>
          </div>
        </CardContent>
      </Card>
      
      {/* Form */}
      <Card>
        <CardHeader>
          <CardTitle>Case Configuration</CardTitle>
          <CardDescription>
            Configure the investigation parameters and evidence sources
          </CardDescription>
        </CardHeader>
        <CardContent>
          <NewCaseForm />
        </CardContent>
      </Card>
    </div>
  )
}