'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Network, Construction } from 'lucide-react'

interface EvidenceGraphTabProps {
  caseId: string
}

export function EvidenceGraphTab({ caseId }: EvidenceGraphTabProps) {
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Network className="h-5 w-5" />
            <span>Evidence Graph Visualization</span>
          </CardTitle>
          <CardDescription>
            Interactive D3.js graph showing relationships between evidence artifacts
          </CardDescription>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="text-center">
            <Construction className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-medium mb-2">Graph Visualization</h3>
            <p className="text-muted-foreground">
              Interactive evidence graph will be displayed here showing processes, files, 
              network connections, and their relationships.
            </p>
          </div>
        </CardContent>
      </Card>
      
      {/* Graph controls would go here */}
      <Card>
        <CardHeader>
          <CardTitle>Graph Controls</CardTitle>
          <CardDescription>
            Filter and navigate the evidence graph
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
              <label className="flex items-center space-x-2">
                <input type="checkbox" defaultChecked />
                <span className="text-sm">Processes</span>
              </label>
              <label className="flex items-center space-x-2">
                <input type="checkbox" defaultChecked />
                <span className="text-sm">Files</span>
              </label>
              <label className="flex items-center space-x-2">
                <input type="checkbox" defaultChecked />
                <span className="text-sm">Network</span>
              </label>
              <label className="flex items-center space-x-2">
                <input type="checkbox" defaultChecked />
                <span className="text-sm">Log Events</span>
              </label>
            </div>
            
            <div className="text-sm text-muted-foreground">
              Use filters above to show/hide different types of evidence artifacts in the graph.
              Click nodes to see details and trace relationships.
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}