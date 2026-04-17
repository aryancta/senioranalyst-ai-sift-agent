'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { api } from '@/lib/api'
import { CreateCaseRequest } from '@/lib/types'
import { Loader2, Play, TestTube, AlertTriangle } from 'lucide-react'

export function NewCaseForm() {
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState<CreateCaseRequest>({
    name: '',
    case_path: '/cases/sample-case',
    mode: 'demo',
    host_role: 'workstation',
    auto_start: true,
  })
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    
    try {
      const response = await api.createCase(formData)
      // Redirect to case detail page
      router.push(`/cases/${response.id}`)
    } catch (error) {
      console.error('Failed to create case:', error)
      alert('Failed to create case. Please try again.')
    } finally {
      setLoading(false)
    }
  }
  
  const updateFormData = (field: keyof CreateCaseRequest, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }
  
  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Basic information */}
      <div className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="name">Case Name *</Label>
          <Input
            id="name"
            placeholder="e.g., Incident-2024-001, Workstation-Compromise"
            value={formData.name}
            onChange={(e) => updateFormData('name', e.target.value)}
            required
          />
          <p className="text-xs text-muted-foreground">
            Descriptive name for this investigation case
          </p>
        </div>
        
        <div className="space-y-2">
          <Label htmlFor="mode">Investigation Mode *</Label>
          <Select 
            value={formData.mode} 
            onValueChange={(value: 'live' | 'demo') => updateFormData('mode', value)}
          >
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="demo">
                <div className="flex items-center">
                  <TestTube className="h-4 w-4 mr-2" />
                  Demo Mode - Use mock data for testing
                </div>
              </SelectItem>
              <SelectItem value="live">
                <div className="flex items-center">
                  <Play className="h-4 w-4 mr-2" />
                  Live Mode - Connect to real SIFT environment
                </div>
              </SelectItem>
            </SelectContent>
          </Select>
          <p className="text-xs text-muted-foreground">
            Demo mode uses pre-recorded data for hackathon demonstration
          </p>
        </div>
        
        <div className="space-y-2">
          <Label htmlFor="case_path">Case Path *</Label>
          <Input
            id="case_path"
            placeholder="/cases/evidence-directory or /mnt/forensic-image"
            value={formData.case_path}
            onChange={(e) => updateFormData('case_path', e.target.value)}
            required
          />
          <p className="text-xs text-muted-foreground">
            {formData.mode === 'demo' 
              ? 'Path identifier for demo scenario (can be any string)'
              : 'Path to evidence directory or mounted forensic image on SIFT'
            }
          </p>
        </div>
        
        <div className="space-y-2">
          <Label htmlFor="host_role">Host Role</Label>
          <Select 
            value={formData.host_role} 
            onValueChange={(value) => updateFormData('host_role', value)}
          >
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="workstation">Workstation</SelectItem>
              <SelectItem value="server">Server</SelectItem>
              <SelectItem value="domain_controller">Domain Controller</SelectItem>
              <SelectItem value="other">Other</SelectItem>
            </SelectContent>
          </Select>
          <p className="text-xs text-muted-foreground">
            Type of system being investigated
          </p>
        </div>
      </div>
      
      {/* Time range (optional) */}
      <Card className="border-dashed">
        <CardHeader className="pb-4">
          <CardTitle className="text-base">Time Range (Optional)</CardTitle>
          <CardDescription>
            Limit analysis to specific time window
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="start_time">Start Time</Label>
              <Input
                id="start_time"
                type="datetime-local"
                onChange={(e) => {
                  const timeRange = formData.time_range || {}
                  updateFormData('time_range', { 
                    ...timeRange, 
                    start: e.target.value ? new Date(e.target.value).toISOString() : undefined 
                  })
                }}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="end_time">End Time</Label>
              <Input
                id="end_time"
                type="datetime-local"
                onChange={(e) => {
                  const timeRange = formData.time_range || {}
                  updateFormData('time_range', { 
                    ...timeRange, 
                    end: e.target.value ? new Date(e.target.value).toISOString() : undefined 
                  })
                }}
              />
            </div>
          </div>
        </CardContent>
      </Card>
      
      {/* Live mode warning */}
      {formData.mode === 'live' && (
        <Card className="border-yellow-200 bg-yellow-50/10">
          <CardContent className="pt-6">
            <div className="flex items-start space-x-3">
              <AlertTriangle className="h-5 w-5 text-yellow-500 mt-0.5" />
              <div className="text-sm">
                <p className="font-medium text-yellow-700 dark:text-yellow-400 mb-2">
                  Live Mode Requirements
                </p>
                <ul className="space-y-1 text-yellow-600 dark:text-yellow-300">
                  <li>• SANS SIFT workstation with MCP server running</li>
                  <li>• Network connectivity to MCP server endpoint</li>
                  <li>• Valid case directory with forensic evidence</li>
                  <li>• Sufficient disk space for analysis outputs</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
      
      {/* Submit button */}
      <div className="flex items-center justify-between pt-6 border-t">
        <div className="flex items-center space-x-2 text-sm text-muted-foreground">
          <input
            type="checkbox"
            id="auto_start"
            checked={formData.auto_start}
            onChange={(e) => updateFormData('auto_start', e.target.checked)}
            className="rounded"
          />
          <Label htmlFor="auto_start" className="text-sm cursor-pointer">
            Start investigation automatically after creation
          </Label>
        </div>
        
        <Button 
          type="submit" 
          disabled={loading || !formData.name}
          className="min-w-[160px]"
        >
          {loading ? (
            <>
              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              Creating Case...
            </>
          ) : (
            <>
              <Play className="h-4 w-4 mr-2" />
              {formData.auto_start ? 'Create & Start' : 'Create Case'}
            </>
          )}
        </Button>
      </div>
    </form>
  )
}