'use client'

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { OverviewTab } from './OverviewTab'
import { FindingsTab } from './FindingsTab'
import { EvidenceGraphTab } from './EvidenceGraphTab'
import { ToolActivityTab } from './ToolActivityTab'
import { ReportTab } from './ReportTab'
import { LogsTab } from './LogsTab'
import { Case } from '@/lib/types'
import { 
  LayoutDashboard, 
  Search, 
  Network, 
  Wrench, 
  FileText, 
  ScrollText 
} from 'lucide-react'

interface CaseTabsProps {
  caseId: string
  case: Case
}

export function CaseTabs({ caseId, case: caseData }: CaseTabsProps) {
  return (
    <Tabs defaultValue="overview" className="w-full">
      <TabsList className="grid w-full grid-cols-6 lg:w-fit">
        <TabsTrigger value="overview" className="flex items-center space-x-2">
          <LayoutDashboard className="h-4 w-4" />
          <span className="hidden sm:inline">Overview</span>
        </TabsTrigger>
        <TabsTrigger value="findings" className="flex items-center space-x-2">
          <Search className="h-4 w-4" />
          <span className="hidden sm:inline">Findings</span>
        </TabsTrigger>
        <TabsTrigger value="evidence" className="flex items-center space-x-2">
          <Network className="h-4 w-4" />
          <span className="hidden sm:inline">Evidence</span>
        </TabsTrigger>
        <TabsTrigger value="tools" className="flex items-center space-x-2">
          <Wrench className="h-4 w-4" />
          <span className="hidden sm:inline">Tools</span>
        </TabsTrigger>
        <TabsTrigger value="report" className="flex items-center space-x-2">
          <FileText className="h-4 w-4" />
          <span className="hidden sm:inline">Report</span>
        </TabsTrigger>
        <TabsTrigger value="logs" className="flex items-center space-x-2">
          <ScrollText className="h-4 w-4" />
          <span className="hidden sm:inline">Logs</span>
        </TabsTrigger>
      </TabsList>
      
      <TabsContent value="overview" className="mt-6">
        <OverviewTab caseId={caseId} case={caseData} />
      </TabsContent>
      
      <TabsContent value="findings" className="mt-6">
        <FindingsTab caseId={caseId} />
      </TabsContent>
      
      <TabsContent value="evidence" className="mt-6">
        <EvidenceGraphTab caseId={caseId} />
      </TabsContent>
      
      <TabsContent value="tools" className="mt-6">
        <ToolActivityTab caseId={caseId} />
      </TabsContent>
      
      <TabsContent value="report" className="mt-6">
        <ReportTab caseId={caseId} />
      </TabsContent>
      
      <TabsContent value="logs" className="mt-6">
        <LogsTab caseId={caseId} />
      </TabsContent>
    </Tabs>
  )
}