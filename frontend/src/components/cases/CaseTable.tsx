'use client'

import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { CaseListItem } from '@/lib/types'
import { formatDate, getStatusBadgeVariant } from '@/lib/utils'
import { Eye, Download, AlertCircle, Loader2, FolderX } from 'lucide-react'

interface CaseTableProps {
  cases: CaseListItem[]
  isLoading: boolean
  error: any
}

export function CaseTable({ cases, isLoading, error }: CaseTableProps) {
  if (isLoading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-primary" />
            <p className="text-muted-foreground">Loading cases...</p>
          </div>
        </CardContent>
      </Card>
    )
  }
  
  if (error) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center">
            <AlertCircle className="h-8 w-8 mx-auto mb-4 text-destructive" />
            <p className="text-destructive font-medium mb-2">Failed to load cases</p>
            <p className="text-sm text-muted-foreground">{error.message}</p>
          </div>
        </CardContent>
      </Card>
    )
  }
  
  if (!cases || cases.length === 0) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center">
            <FolderX className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-medium mb-2">No cases found</h3>
            <p className="text-muted-foreground mb-4">
              Start your first investigation or try a demo case
            </p>
            <div className="space-x-2">
              <Button asChild>
                <Link href="/cases/new">Create New Case</Link>
              </Button>
              <Button variant="outline" asChild>
                <Link href="/#demo-cases">Try Demo</Link>
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }
  
  return (
    <Card>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Case Name</TableHead>
            <TableHead>Mode</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Findings</TableHead>
            <TableHead>Created</TableHead>
            <TableHead>Updated</TableHead>
            <TableHead>Actions</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {cases.map((caseItem) => (
            <TableRow key={caseItem.id}>
              <TableCell>
                <div>
                  <Link 
                    href={`/cases/${caseItem.id}`}
                    className="font-medium hover:text-primary transition-colors"
                  >
                    {caseItem.name}
                  </Link>
                  <div className="text-xs text-muted-foreground mt-1">
                    ID: {caseItem.id.slice(0, 8)}...
                  </div>
                </div>
              </TableCell>
              
              <TableCell>
                <Badge variant={caseItem.mode === 'demo' ? 'secondary' : 'outline'}>
                  {caseItem.mode.toUpperCase()}
                </Badge>
              </TableCell>
              
              <TableCell>
                <Badge variant={getStatusBadgeVariant(caseItem.status)}>
                  {caseItem.status.toUpperCase()}
                </Badge>
              </TableCell>
              
              <TableCell>
                <div className="flex items-center space-x-1">
                  <span className="font-medium">{caseItem.findings_count}</span>
                  {caseItem.has_report && (
                    <Badge variant="outline" className="text-xs">
                      REPORT
                    </Badge>
                  )}
                </div>
              </TableCell>
              
              <TableCell className="text-sm text-muted-foreground">
                {formatDate(caseItem.created_at)}
              </TableCell>
              
              <TableCell className="text-sm text-muted-foreground">
                {formatDate(caseItem.updated_at)}
              </TableCell>
              
              <TableCell>
                <div className="flex items-center space-x-2">
                  <Button size="sm" variant="ghost" asChild>
                    <Link href={`/cases/${caseItem.id}`}>
                      <Eye className="h-4 w-4" />
                    </Link>
                  </Button>
                  
                  {caseItem.has_report && (
                    <Button 
                      size="sm" 
                      variant="ghost"
                      onClick={() => {
                        // Download report functionality
                        window.open(`/api/cases/${caseItem.id}/report`, '_blank')
                      }}
                    >
                      <Download className="h-4 w-4" />
                    </Button>
                  )}
                </div>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Card>
  )
}