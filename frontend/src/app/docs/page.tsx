'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { 
  Book, 
  Zap, 
  Shield, 
  Terminal, 
  Download, 
  ExternalLink,
  GitBranch,
  Network
} from 'lucide-react'

export default function DocsPage() {
  return (
    <div className="container mx-auto py-8 px-4 max-w-4xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Documentation</h1>
        <p className="text-muted-foreground">
          Learn how to deploy, configure, and extend SeniorAnalyst-AI for your DFIR operations
        </p>
      </div>
      
      {/* Quick start */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Zap className="h-5 w-5 text-primary" />
            <span>Quick Start</span>
          </CardTitle>
          <CardDescription>
            Get SeniorAnalyst-AI running in minutes
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="bg-muted p-4 rounded-lg">
            <h4 className="font-semibold mb-2">Docker Deployment (Recommended)</h4>
            <pre className="text-sm bg-background p-3 rounded border">
{`# Clone repository
git clone https://github.com/aryanchoudhary/senioranalyst-ai
cd senioranalyst-ai-sift-agent

# Build and run
docker build -t senioranalyst-ai .
docker run -p 3000:3000 senioranalyst-ai

# Access at http://localhost:3000`}
            </pre>
          </div>
          
          <div className="bg-muted p-4 rounded-lg">
            <h4 className="font-semibold mb-2">CLI Usage</h4>
            <pre className="text-sm bg-background p-3 rounded border">
{`# List demo cases
python cli/senioranalyst_ai_cli.py demo list

# Run demo investigation
python cli/senioranalyst_ai_cli.py demo run demo-ransomware --monitor

# Create live case
python cli/senioranalyst_ai_cli.py create --name "Incident-001" --case-path "/cases/evidence" --mode live --start`}
            </pre>
          </div>
        </CardContent>
      </Card>
      
      {/* Architecture */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <GitBranch className="h-5 w-5 text-accent" />
            <span>Architecture Overview</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-3">Key Components</h4>
              <ul className="space-y-2 text-sm">
                <li className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-primary rounded-full" />
                  <span><strong>FastAPI Backend:</strong> RESTful API + WebSockets</span>
                </li>
                <li className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-500 rounded-full" />
                  <span><strong>Next.js Frontend:</strong> React 18 + TypeScript</span>
                </li>
                <li className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-blue-500 rounded-full" />
                  <span><strong>MCP Client:</strong> Protocol SIFT integration</span>
                </li>
                <li className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-purple-500 rounded-full" />
                  <span><strong>SQLite Database:</strong> Evidence + audit trail</span>
                </li>
                <li className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-orange-500 rounded-full" />
                  <span><strong>Agent Engine:</strong> Autonomous investigation</span>
                </li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold mb-3">Investigation Phases</h4>
              <div className="space-y-2">
                <Badge variant="outline" className="mr-2">1. TRIAGE</Badge>
                <span className="text-sm">System overview, basic timelines</span>
                
                <br />
                <Badge variant="outline" className="mr-2">2. SCOPING</Badge>
                <span className="text-sm">Autoruns, persistence mechanisms</span>
                
                <br />
                <Badge variant="outline" className="mr-2">3. DEEP_ANALYSIS</Badge>
                <span className="text-sm">Event logs, malware analysis</span>
                
                <br />
                <Badge variant="outline" className="mr-2">4. SYNTHESIS</Badge>
                <span className="text-sm">Cross-correlation, validation</span>
                
                <br />
                <Badge variant="outline" className="mr-2">5. REPORTING</Badge>
                <span className="text-sm">Generate reports + audit trail</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
      
      {/* MCP Functions */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Shield className="h-5 w-5 text-green-500" />
            <span>MCP Forensic Functions</span>
          </CardTitle>
          <CardDescription>
            Safe, typed forensic operations exposed to the autonomous agent
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-3">System Analysis</h4>
              <ul className="space-y-1 text-sm font-mono">
                <li>get_system_overview</li>
                <li>extract_mft_timeline</li>
                <li>list_users</li>
                <li>list_autoruns</li>
                <li>analyze_prefetch</li>
                <li>parse_amcache</li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold mb-3">Security Analysis</h4>
              <ul className="space-y-1 text-sm font-mono">
                <li>parse_windows_event_logs</li>
                <li>triage_suspicious_binaries</li>
                <li>yara_scan_path</li>
                <li>check_known_bad_hashes</li>
                <li>parse_firewall_logs</li>
                <li>list_recent_docs</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
      
      {/* Configuration */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Terminal className="h-5 w-5 text-yellow-500" />
            <span>Configuration</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div>
              <h4 className="font-semibold mb-2">Environment Variables</h4>
              <div className="bg-muted p-3 rounded text-sm font-mono">
                <div>USE_MOCK_MCP=true          # Use demo data (false for live SIFT)</div>
                <div>MCP_SERVER_HOST=localhost  # SIFT MCP server address</div>
                <div>MCP_SERVER_PORT=3001       # SIFT MCP server port</div>
                <div>DATABASE_URL=sqlite:///... # Database connection</div>
                <div>DEBUG=false               # Enable debug logging</div>
              </div>
            </div>
            
            <div>
              <h4 className="font-semibold mb-2">Case Directory Structure</h4>
              <div className="bg-muted p-3 rounded text-sm font-mono">
                <div>/cases/sample-case/</div>
                <div>├── evidence/           # Raw forensic artifacts</div>
                <div>├── logs/              # System and application logs</div>
                <div>├── memory/            # Memory dumps (optional)</div>
                <div>├── network/           # Network captures (optional)</div>
                <div>└── timeline/          # Timeline files (optional)</div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
      
      {/* Limitations */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Network className="h-5 w-5 text-red-500" />
            <span>Limitations & Considerations</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 p-4 rounded">
            <h4 className="font-semibold text-yellow-800 dark:text-yellow-200 mb-2">
              Production Deployment
            </h4>
            <ul className="text-sm text-yellow-700 dark:text-yellow-300 space-y-1">
              <li>• Requires SANS SIFT workstation with MCP server</li>
              <li>• Network connectivity between agent and SIFT</li>
              <li>• Sufficient compute resources for analysis</li>
              <li>• Regular backups of investigation database</li>
            </ul>
          </div>
          
          <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 p-4 rounded">
            <h4 className="font-semibold text-blue-800 dark:text-blue-200 mb-2">
              Demo Mode
            </h4>
            <ul className="text-sm text-blue-700 dark:text-blue-300 space-y-1">
              <li>• Uses pre-recorded MCP responses for testing</li>
              <li>• No actual forensic analysis performed</li>
              <li>• Suitable for training and evaluation</li>
              <li>• Results are simulated but realistic</li>
            </ul>
          </div>
        </CardContent>
      </Card>
      
      {/* Links */}
      <Card>
        <CardHeader>
          <CardTitle>Additional Resources</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-4">
            <a 
              href="https://github.com/aryanchoudhary/senioranalyst-ai" 
              target="_blank"
              className="flex items-center space-x-2 p-3 border rounded hover:bg-muted transition-colors"
            >
              <ExternalLink className="h-4 w-4" />
              <span>GitHub Repository</span>
            </a>
            
            <a 
              href="https://www.sans.org/tools/sift-workstation/" 
              target="_blank"
              className="flex items-center space-x-2 p-3 border rounded hover:bg-muted transition-colors"
            >
              <ExternalLink className="h-4 w-4" />
              <span>SANS SIFT Workstation</span>
            </a>
            
            <a 
              href="https://modelcontextprotocol.io/" 
              target="_blank"
              className="flex items-center space-x-2 p-3 border rounded hover:bg-muted transition-colors"
            >
              <ExternalLink className="h-4 w-4" />
              <span>MCP Protocol Docs</span>
            </a>
            
            <div className="flex items-center space-x-2 p-3 border rounded bg-muted/50">
              <Book className="h-4 w-4" />
              <span>Contact: aryancta@gmail.com</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}