'use client'

import { use } from 'react'
import useSWR from 'swr'
import { CaseHeader } from '@/components/cases/CaseHeader'
import { PhaseStepper } from '@/components/cases/PhaseStepper'
import { StatusBanner } from '@/components/cases/StatusBanner'
import { CaseTabs } from '@/components/cases/CaseTabs'
import { api } from '@/lib/api'
import { Card, CardContent } from '@/components/ui/card'
import { AlertCircle, Loader2 } from 'lucide-react'

interface CaseDetailPageProps {
  params: Promise<{ id: string }>
}

export default function CaseDetailPage({ params }: CaseDetailPageProps) {
  const { id } = use(params)
  
  const { data: caseData, error, isLoading } = useSWR(
    `/api/cases/${id}`,
    () => api.getCase(id),
    { refreshInterval: 2000 } // Refresh every 2 seconds for live updates
  )
  
  if (isLoading) {
    return (
      <div className="container mx-auto py-8 px-4">
        <Card>
          <CardContent className="flex items-center justify-center py-12">
            <div className="text-center">
              <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-primary" />
              <p className="text-muted-foreground">Loading case details...</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }
  
  if (error) {
    return (
      <div className="container mx-auto py-8 px-4">
        <Card>
          <CardContent className="flex items-center justify-center py-12">
            <div className="text-center">
              <AlertCircle className="h-8 w-8 mx-auto mb-4 text-destructive" />
              <p className="text-destructive font-medium mb-2">Failed to load case</p>
              <p className="text-sm text-muted-foreground">{error.message}</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }
  
  if (!caseData) {
    return (
      <div className="container mx-auto py-8 px-4">
        <Card>
          <CardContent className="flex items-center justify-center py-12">
            <div className="text-center">
              <AlertCircle className="h-8 w-8 mx-auto mb-4 text-muted-foreground" />
              <p className="text-muted-foreground">Case not found</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }
  
  return (
    <div className="min-h-screen">
      {/* Header */}
      <CaseHeader case={caseData} />
      
      {/* Phase stepper */}
      <div className="border-b bg-muted/30">
        <div className="container mx-auto px-4 py-6">
          <PhaseStepper phases={caseData.phases} currentPhase={caseData.current_phase} />
        </div>
      </div>
      
      {/* Status banner */}
      <StatusBanner case={caseData} />
      
      {/* Main content */}
      <div className="container mx-auto px-4 py-6">
        <CaseTabs caseId={id} case={caseData} />
      </div>
    </div>
  )
}