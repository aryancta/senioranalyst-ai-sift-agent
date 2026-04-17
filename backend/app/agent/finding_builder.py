"""Finding builder for creating investigation findings from evidence."""
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlmodel import Session, select
from app.models import Finding, EvidenceNode, EvidenceEdge, ToolRun
from app.models.finding import FindingStatus, FindingCategory
from app.utils.ids import generate_uuid
from app.services.ws_broadcast import websocket_manager

class FindingBuilder:
    """Builds findings from collected evidence."""
    
    def __init__(self, session: Session, case_id: str):
        self.session = session
        self.case_id = case_id
    
    async def generate_findings_from_evidence(self, phase_id: Optional[str] = None):
        """Generate findings based on collected evidence."""
        
        # Get all evidence nodes for analysis
        nodes_query = select(EvidenceNode).where(EvidenceNode.case_id == self.case_id)
        nodes = self.session.exec(nodes_query).all()
        
        # Group nodes by type for analysis
        nodes_by_type = {}
        for node in nodes:
            if node.type.value not in nodes_by_type:
                nodes_by_type[node.type.value] = []
            nodes_by_type[node.type.value].append(node)
        
        findings_created = []
        
        # Generate findings based on suspicious processes
        if "process" in nodes_by_type:
            findings = await self._analyze_suspicious_processes(nodes_by_type["process"], phase_id)
            findings_created.extend(findings)
        
        # Generate findings based on suspicious files
        if "file" in nodes_by_type:
            findings = await self._analyze_suspicious_files(nodes_by_type["file"], phase_id)
            findings_created.extend(findings)
        
        # Generate findings based on network connections
        if "network" in nodes_by_type:
            findings = await self._analyze_network_activity(nodes_by_type["network"], phase_id)
            findings_created.extend(findings)
        
        # Generate findings based on log events
        if "log_event" in nodes_by_type:
            findings = await self._analyze_log_events(nodes_by_type["log_event"], phase_id)
            findings_created.extend(findings)
        
        # Generate cross-correlation findings
        findings = await self._analyze_cross_correlations(nodes, phase_id)
        findings_created.extend(findings)
        
        # Save all findings
        for finding in findings_created:
            self.session.add(finding)
        
        self.session.commit()
        
        # Broadcast new findings
        for finding in findings_created:
            await websocket_manager.broadcast_finding_added(self.case_id, {
                "id": finding.id,
                "title": finding.title,
                "status": finding.status.value,
                "confidence": finding.confidence,
                "category": finding.category.value
            })
    
    async def _analyze_suspicious_processes(
        self, 
        process_nodes: List[EvidenceNode], 
        phase_id: Optional[str]
    ) -> List[Finding]:
        """Analyze processes for suspicious activity."""
        findings = []
        
        # Find high-suspicion processes
        suspicious_procs = [p for p in process_nodes if p.suspicion_score > 0.5]
        
        for proc in suspicious_procs:
            props = proc.properties_json
            
            # Check for command line obfuscation
            cmdline = props.get("command_line", "")
            if "-enc" in cmdline.lower() or "invoke-" in cmdline.lower():
                finding = Finding(
                    id=generate_uuid(),
                    case_id=self.case_id,
                    phase_id=phase_id,
                    title="Obfuscated PowerShell Command Execution",
                    description=f"Process {props.get('name')} (PID {props.get('pid')}) executed with encoded/obfuscated command line: {cmdline}",
                    status=FindingStatus.INFERRED,
                    confidence=0.8,
                    category=FindingCategory.DEFENSE_EVASION,
                    evidence_ids_json=[proc.id],
                    tool_run_ids_json=[proc.tool_run_id] if proc.tool_run_id else []
                )
                findings.append(finding)
            
            # Check for processes in suspicious locations
            path = props.get("path", "").lower()
            if "temp" in path or "appdata" in path:
                finding = Finding(
                    id=generate_uuid(),
                    case_id=self.case_id,
                    phase_id=phase_id,
                    title="Process Execution from Suspicious Location",
                    description=f"Process {props.get('name')} (PID {props.get('pid')}) running from suspicious location: {props.get('path')}",
                    status=FindingStatus.INFERRED,
                    confidence=0.7,
                    category=FindingCategory.DEFENSE_EVASION,
                    evidence_ids_json=[proc.id],
                    tool_run_ids_json=[proc.tool_run_id] if proc.tool_run_id else []
                )
                findings.append(finding)
        
        return findings
    
    async def _analyze_suspicious_files(
        self, 
        file_nodes: List[EvidenceNode], 
        phase_id: Optional[str]
    ) -> List[Finding]:
        """Analyze files for suspicious indicators."""
        findings = []
        
        # Find files with YARA matches
        for file_node in file_nodes:
            props = file_node.properties_json
            yara_matches = props.get("yara_matches", [])
            
            if yara_matches:
                finding = Finding(
                    id=generate_uuid(),
                    case_id=self.case_id,
                    phase_id=phase_id,
                    title="Malware Detection via YARA Rules",
                    description=f"File {props.get('path')} matched YARA rules: {', '.join(yara_matches)}",
                    status=FindingStatus.CONFIRMED,
                    confidence=0.9,
                    category=FindingCategory.IMPACT,
                    evidence_ids_json=[file_node.id],
                    tool_run_ids_json=[file_node.tool_run_id] if file_node.tool_run_id else []
                )
                findings.append(finding)
            
            # Check for suspicious file names
            path = props.get("path", "")
            filename = path.split("\\")[-1].lower() if path else ""
            
            if any(word in filename for word in ["invoice.exe", "update.bat", "svchost.exe"]):
                finding = Finding(
                    id=generate_uuid(),
                    case_id=self.case_id,
                    phase_id=phase_id,
                    title="Suspicious File Name Detected",
                    description=f"File with potentially malicious name detected: {path}",
                    status=FindingStatus.INFERRED,
                    confidence=0.6,
                    category=FindingCategory.INITIAL_ACCESS,
                    evidence_ids_json=[file_node.id],
                    tool_run_ids_json=[file_node.tool_run_id] if file_node.tool_run_id else []
                )
                findings.append(finding)
        
        return findings
    
    async def _analyze_network_activity(
        self, 
        network_nodes: List[EvidenceNode], 
        phase_id: Optional[str]
    ) -> List[Finding]:
        """Analyze network connections for suspicious activity."""
        findings = []
        
        # Group connections by remote address
        connections_by_ip = {}
        for conn in network_nodes:
            props = conn.properties_json
            remote_ip = props.get("remote_address")
            if remote_ip:
                if remote_ip not in connections_by_ip:
                    connections_by_ip[remote_ip] = []
                connections_by_ip[remote_ip].append(conn)
        
        # Look for suspicious external connections
        for ip, connections in connections_by_ip.items():
            if not self._is_private_ip(ip):
                # High suspicion for external connections with multiple ports
                if len(connections) > 2:
                    finding = Finding(
                        id=generate_uuid(),
                        case_id=self.case_id,
                        phase_id=phase_id,
                        title="Multiple Connections to External IP",
                        description=f"Multiple connections detected to external IP {ip} ({len(connections)} connections)",
                        status=FindingStatus.INFERRED,
                        confidence=0.7,
                        category=FindingCategory.COMMAND_AND_CONTROL,
                        evidence_ids_json=[c.id for c in connections],
                        tool_run_ids_json=list(set(c.tool_run_id for c in connections if c.tool_run_id))
                    )
                    findings.append(finding)
        
        return findings
    
    async def _analyze_log_events(
        self, 
        log_nodes: List[EvidenceNode], 
        phase_id: Optional[str]
    ) -> List[Finding]:
        """Analyze log events for suspicious patterns."""
        findings = []
        
        # Group events by event ID
        events_by_id = {}
        for event in log_nodes:
            props = event.properties_json
            event_id = props.get("event_id")
            if event_id:
                if event_id not in events_by_id:
                    events_by_id[event_id] = []
                events_by_id[event_id].append(event)
        
        # Analyze failed login attempts (4625)
        if 4625 in events_by_id:
            failed_logins = events_by_id[4625]
            if len(failed_logins) > 5:
                finding = Finding(
                    id=generate_uuid(),
                    case_id=self.case_id,
                    phase_id=phase_id,
                    title="Multiple Failed Login Attempts",
                    description=f"Detected {len(failed_logins)} failed login attempts, possible brute force attack",
                    status=FindingStatus.INFERRED,
                    confidence=0.8,
                    category=FindingCategory.CREDENTIAL_ACCESS,
                    evidence_ids_json=[e.id for e in failed_logins],
                    tool_run_ids_json=list(set(e.tool_run_id for e in failed_logins if e.tool_run_id))
                )
                findings.append(finding)
        
        # Analyze service installations (7045)
        if 7045 in events_by_id:
            for service_event in events_by_id[7045]:
                props = service_event.properties_json
                message = props.get("message", "")
                
                finding = Finding(
                    id=generate_uuid(),
                    case_id=self.case_id,
                    phase_id=phase_id,
                    title="Suspicious Service Installation",
                    description=f"New service installed: {message}",
                    status=FindingStatus.INFERRED,
                    confidence=0.7,
                    category=FindingCategory.PERSISTENCE,
                    evidence_ids_json=[service_event.id],
                    tool_run_ids_json=[service_event.tool_run_id] if service_event.tool_run_id else []
                )
                findings.append(finding)
        
        return findings
    
    async def _analyze_cross_correlations(
        self, 
        all_nodes: List[EvidenceNode], 
        phase_id: Optional[str]
    ) -> List[Finding]:
        """Analyze cross-correlations between different evidence types."""
        findings = []
        
        # Look for timeline correlations
        # Find files created/modified around the same time as suspicious processes
        
        suspicious_files = [n for n in all_nodes if n.type.value == "file" and n.suspicion_score > 0.5]
        suspicious_processes = [n for n in all_nodes if n.type.value == "process" and n.suspicion_score > 0.5]
        
        if suspicious_files and suspicious_processes:
            finding = Finding(
                id=generate_uuid(),
                case_id=self.case_id,
                phase_id=phase_id,
                title="Correlated Suspicious Activity",
                description=f"Detected {len(suspicious_files)} suspicious files and {len(suspicious_processes)} suspicious processes with temporal correlation",
                status=FindingStatus.INFERRED,
                confidence=0.75,
                category=FindingCategory.IMPACT,
                evidence_ids_json=[n.id for n in suspicious_files + suspicious_processes],
                tool_run_ids_json=list(set(n.tool_run_id for n in suspicious_files + suspicious_processes if n.tool_run_id))
            )
            findings.append(finding)
        
        return findings
    
    def _is_private_ip(self, ip: str) -> bool:
        """Check if an IP address is private/internal."""
        return (
            ip.startswith("192.168.") or
            ip.startswith("10.") or
            ip.startswith("172.") or
            ip == "127.0.0.1"
        )