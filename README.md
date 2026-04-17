# SeniorAnalyst-AI SIFT Agent

> Guardrailed autonomous IR agent that thinks like a senior analyst on SANS SIFT

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)

## 🎯 Problem Statement

Incident responders and DFIR teams cannot keep up with AI-accelerated attackers: adversaries can escalate from initial access to domain dominance in minutes, while humans are still loading tools and manually pivoting through evidence. Existing AI integrations with SANS SIFT tend to hallucinate, lack guardrails, and provide poor auditability, making them unsafe for high-stakes incident response.

## 🚀 Solution

SeniorAnalyst-AI is a guardrailed autonomous IR agent that sits on top of SANS SIFT via a custom MCP client/server architecture. Instead of giving an LLM raw shell access, it exposes a curated set of typed forensic functions with strict schemas and non-destructive behavior.

### Key Innovation

The combination of:
- **Typed MCP forensic function layer** - Safe, high-level forensic operations
- **Explicit investigation state machine** - Mirrors senior analyst workflow 
- **Persistent evidence graph** - Full auditability and traceability
- **Self-correction loops** - Architectural guardrails, not prompt magic

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Next.js UI   │ ── │   FastAPI API    │ ── │  SIFT MCP       │
│   (Frontend)    │    │   (Backend)      │    │  Server         │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                        ┌─────────────┐
                        │   SQLite    │
                        │  Database   │
                        └─────────────┘
```

### Investigation State Machine

1. **TRIAGE** - System overview, basic timelines
2. **SCOPING** - User activity, autoruns, network connections  
3. **DEEP_ANALYSIS** - Log analysis, malware triage, lateral movement
4. **SYNTHESIS** - Cross-correlation, self-checks, hypothesis validation
5. **REPORTING** - Generate human + machine readable reports

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.11, SQLite, Pydantic, WebSockets
- **Frontend**: Next.js 14, React 18, TypeScript, Tailwind CSS, shadcn/ui
- **Visualization**: D3.js for evidence graph
- **Forensics**: MCP client for SANS SIFT integration
- **Deployment**: Single Docker container

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Run with Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd senioranalyst-ai-sift-agent

# Build and run
docker build -t senioranalyst-ai .
docker run -p 3000:3000 senioranalyst-ai

# Open browser to http://localhost:3000
```

### Development Setup

```bash
# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py

# Frontend setup  
cd ../frontend
npm install
npm run dev

# Start backend
cd ../backend
uvicorn app.main:app --reload --port 8000

# Access at http://localhost:3000
```

## 🎮 Demo Cases

The system includes pre-built demo cases that showcase autonomous investigation capabilities:

- **Ransomware Workstation** - Complete ransomware attack simulation
- **Lateral Movement** - Multi-host compromise investigation
- **Insider Threat** - Data exfiltration scenario

Click "Run Demo Case" on the landing page to see the agent in action.

## 📊 Features

### ✅ MVP Features (Implemented)

- [x] **Guardrailed MCP Functions** - 12+ typed forensic functions
- [x] **Investigation State Machine** - 5-phase senior analyst workflow
- [x] **Evidence Graph & Audit Trail** - Full traceability 
- [x] **Findings Classification** - CONFIRMED/INFERRED with confidence
- [x] **Self-Correction Loops** - Consistency checks and re-validation
- [x] **Autonomous Case Runner** - CLI + Web UI
- [x] **Human-Readable Reports** - Structured Markdown output
- [x] **Evidence Graph Visualization** - Interactive D3.js graph
- [x] **Sample Case Library** - Built-in demo scenarios

### 🔄 Real-time Features

- WebSocket updates for live investigation progress
- Interactive evidence graph exploration
- Streaming agent logs and tool activity
- Phase-by-phase progress tracking

## 🎯 Usage

### Web Interface

1. **Start Investigation**: Create new case or run demo
2. **Monitor Progress**: Watch real-time phase progression  
3. **Explore Evidence**: Interactive graph visualization
4. **Review Findings**: Classified with confidence levels
5. **Export Report**: Markdown + JSON audit trail

### Command Line

```bash
# Start new investigation
senioranalyst-ai --case-path /path/to/case --name "Incident-2024-001"

# Run demo case
senioranalyst-ai demo --id ransomware-workstation

# List cases
senioranalyst-ai list
```

## 📋 MCP Functions

The system exposes 12+ high-level forensic functions:

| Function | Description | Phase |
|----------|-------------|-------|
| `get_system_overview` | Basic system info, users, processes | TRIAGE |
| `extract_mft_timeline` | NTFS MFT timeline extraction | TRIAGE |
| `list_autoruns` | Startup/persistence mechanisms | SCOPING |  
| `parse_windows_event_logs` | Security/system event analysis | DEEP_ANALYSIS |
| `triage_suspicious_binaries` | Malware detection and analysis | DEEP_ANALYSIS |
| `yara_scan_path` | YARA rule scanning | DEEP_ANALYSIS |

See [docs/mcp-functions.md](docs/mcp-functions.md) for complete reference.

## 🔍 Evidence Graph

Every conclusion traces back to specific evidence:

- **Nodes**: Processes, files, registry keys, log events, users, network connections
- **Edges**: Relationships (spawned, modified, connected_to, logged_as)
- **Provenance**: Each node/edge links to the tool run that produced it
- **Interactive**: Click to explore, filter by type/time

## 📝 Self-Correction

The agent continuously validates its own work:

- Cross-checks findings against new evidence
- Identifies contradictions and missing corroboration
- Downgrades confidence or retracts findings when needed
- Re-runs targeted tool checks
- Logs all self-correction actions

## 🎪 Hackathon Demo Script

**2-minute demo flow:**

1. **Landing Page** (15s) - Show value prop and click "Run Demo Case"
2. **Investigation Launch** (20s) - Select ransomware demo, watch phase progression
3. **Real-time Progress** (30s) - Show tool activity, findings appearing live
4. **Evidence Graph** (30s) - Interactive exploration, click nodes, trace relationships
5. **Final Report** (25s) - Generated Markdown with CONFIRMED/INFERRED findings

## 🏆 Hackathon Highlights

- **Complete Working System** - Not a prototype, fully deployable
- **Novel Architecture** - MCP + State Machine + Evidence Graph
- **Professional UI** - Dark theme, real-time updates, polished UX
- **Full Auditability** - Every conclusion traceable to evidence
- **Demo Ready** - Pre-built cases, one-click deployment

## 📚 Documentation

- [Architecture Overview](docs/architecture.md)
- [MCP Functions Reference](docs/mcp-functions.md) 
- [Investigation Workflow](docs/investigation-workflow.md)
- [Demo Script](docs/demo-script.md)

## 🤝 Contributing

Built for the hackathon by:
- **Aryan Choudhary** (aryancta@gmail.com)

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🔗 Links

- [GitHub Repository](https://github.com/aryanchoudhary/senioranalyst-ai)
- [SANS SIFT](https://www.sans.org/tools/sift-workstation/)
- [MCP Protocol](https://modelcontextprotocol.io/)

---

*"Autonomous incident response at the speed of AI-accelerated attacks"*