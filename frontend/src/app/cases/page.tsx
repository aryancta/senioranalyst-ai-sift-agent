'use client'

import { useState } from 'react'
import useSWR from 'swr'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { CaseTable } from '@/components/cases/CaseTable'
import { api } from '@/lib/api'
import { Plus, Search } from 'lucide-react'
import Link from 'next/link'

export default function CasesPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  
  // Build query parameters
  const queryParams = new URLSearchParams()
  if (search) queryParams.set('search', search)
  if (statusFilter) queryParams.set('status', statusFilter)
  
  const { data, error, isLoading } = useSWR(
    `/api/cases?${queryParams.toString()}`,
    () => api.getCases(Object.fromEntries(queryParams))
  )
  
  return (
    <div className="container mx-auto py-8 px-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold mb-2">Investigation Cases</h1>
          <p className="text-muted-foreground">
            Manage and monitor autonomous incident response investigations
          </p>
        </div>
        <Button asChild className="mt-4 sm:mt-0">
          <Link href="/cases/new">
            <Plus className="h-4 w-4 mr-2" />
            New Case
          </Link>
        </Button>
      </div>
      
      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search cases by name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-10"
          />
        </div>
        
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 rounded-md border border-input bg-background text-sm"
        >
          <option value="">All Status</option>
          <option value="pending">Pending</option>
          <option value="running">Running</option>
          <option value="completed">Completed</option>
          <option value="error">Error</option>
        </select>
      </div>
      
      {/* Cases table */}
      <CaseTable 
        cases={data?.cases || []}
        isLoading={isLoading}
        error={error}
      />
    </div>
  )
}