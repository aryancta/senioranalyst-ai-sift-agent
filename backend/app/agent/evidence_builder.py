"""Evidence builder for converting MCP outputs to graph nodes and edges."""
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlmodel import Session
from app.models import EvidenceNode, EvidenceEdge, ToolRun
from app.models.evidence import EvidenceNodeType, EvidenceRelation
from app.models.tool_run import ToolRunStatus
from app.utils.ids import generate_uuid
from app.utils.time import parse_iso_datetime
from app.services.ws_broadcast import websocket_manager

class EvidenceBuilder:
    """Builds evidence graph from MCP function results."""
    
    def __init__(self, session: Session, case_id: str):
        self.session = session
        self.case_id = case_id
    
    async def build_evidence_from_result(
        self, 
        function_name: str, 
        result: Dict[str, Any],
        phase_id: Optional[str] = None
    ) -> str:
        """Build evidence from MCP function result. Returns tool run ID."""
        
        # Create tool run record
        tool_run_id = generate_uuid()
        tool_run = ToolRun(
            id=tool_run_id,
            case_id=self.case_id,
            phase_id=phase_id,
            function_name=function_name,
            params_json=result.get("_metadata", {}).get("params", {}),
            status=ToolRunStatus.SUCCESS,
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
            output_summary=self._generate_output_summary(function_name, result)
        )
        
        self.session.add(tool_run)
        self.session.commit()
        
        # Build evidence based on function type
        nodes_created = []
        edges_created = []
        
        if function_name == "get_system_overview":
            nodes, edges = await self._build_system_overview_evidence(result, tool_run_id)
            nodes_created.extend(nodes)
            edges_created.extend(edges)
            
        elif function_name == "extract_mft_timeline":
            nodes, edges = await self._build_timeline_evidence(result, tool_run_id)
            nodes_created.extend(nodes)
            edges_created.extend(edges)
            
        elif function_name == "list_autoruns":
            nodes, edges = await self._build_autorun_evidence(result, tool_run_id)
            nodes_created.extend(nodes)
            edges_created.extend(edges)
            
        elif function_name == "parse_windows_event_logs":
            nodes, edges = await self._build_event_log_evidence(result, tool_run_id)
            nodes_created.extend(nodes)
            edges_created.extend(edges)
            
        elif function_name == "triage_suspicious_binaries":
            nodes, edges = await self._build_binary_evidence(result, tool_run_id)
            nodes_created.extend(nodes)
            edges_created.extend(edges)
        
        # Add nodes and edges to database
        for node in nodes_created:
            self.session.add(node)
        for edge in edges_created:
            self.session.add(edge)
        
        self.session.commit()
        
        # Broadcast tool run completion
        await websocket_manager.broadcast_tool_run_completed(self.case_id, {
            "id": tool_run_id,
            "function_name": function_name,
            "nodes_created": len(nodes_created),
            "edges_created": len(edges_created)
        })
        
        return tool_run_id
    
    async def _build_system_overview_evidence(
        self, 
        result: Dict[str, Any], 
        tool_run_id: str
    ) -> tuple[List[EvidenceNode], List[EvidenceEdge]]:
        """Build evidence from system overview result."""
        nodes = []
        edges = []
        
        # Create host node
        host_id = generate_uuid()
        host_node = EvidenceNode(
            id=host_id,
            case_id=self.case_id,
            type=EvidenceNodeType.OTHER,
            label=result.get("hostname", "Unknown Host"),
            properties_json={
                "type": "host",
                "hostname": result.get("hostname"),
                "os_version": result.get("os_version"),
                "domain": result.get("domain"),
                "uptime": result.get("uptime"),
                "last_boot": result.get("last_boot")
            },
            suspicion_score=0.1,  # Default low suspicion for host
            tool_run_id=tool_run_id
        )
        nodes.append(host_node)
        
        # Create process nodes
        for proc in result.get("processes", []):
            proc_id = generate_uuid()
            proc_node = EvidenceNode(
                id=proc_id,
                case_id=self.case_id,
                type=EvidenceNodeType.PROCESS,
                label=f"{proc.get('name', 'Unknown')} ({proc.get('pid')})",
                properties_json={
                    "pid": proc.get("pid"),
                    "name": proc.get("name"),
                    "path": proc.get("path"),
                    "command_line": proc.get("command_line"),
                    "parent_pid": proc.get("parent_pid"),
                    "user": proc.get("user")
                },
                first_seen=parse_iso_datetime(proc.get("start_time")),
                suspicion_score=self._calculate_process_suspicion(proc),
                tool_run_id=tool_run_id
            )
            nodes.append(proc_node)
            
            # Create process-to-host relationship
            edges.append(EvidenceEdge(
                id=generate_uuid(),
                case_id=self.case_id,
                source_id=proc_id,
                target_id=host_id,
                relation=EvidenceRelation.RELATED,
                properties_json={"relationship": "running_on"},
                tool_run_id=tool_run_id
            ))
        
        # Create network connection nodes
        for conn in result.get("network_connections", []):
            conn_id = generate_uuid()
            conn_node = EvidenceNode(
                id=conn_id,
                case_id=self.case_id,
                type=EvidenceNodeType.NETWORK,
                label=f"{conn.get('remote_address')}:{conn.get('remote_port')}",
                properties_json={
                    "protocol": conn.get("protocol"),
                    "local_address": conn.get("local_address"),
                    "local_port": conn.get("local_port"),
                    "remote_address": conn.get("remote_address"),
                    "remote_port": conn.get("remote_port"),
                    "state": conn.get("state"),
                    "pid": conn.get("pid")
                },
                suspicion_score=self._calculate_network_suspicion(conn),
                tool_run_id=tool_run_id
            )
            nodes.append(conn_node)
        
        return nodes, edges
    
    async def _build_timeline_evidence(
        self, 
        result: Dict[str, Any], 
        tool_run_id: str
    ) -> tuple[List[EvidenceNode], List[EvidenceEdge]]:
        """Build evidence from MFT timeline result."""
        nodes = []
        edges = []
        
        # Group timeline entries by file path to avoid duplicates
        file_nodes = {}
        
        for entry in result.get("entries", []):
            file_path = entry.get("file_path", "")
            if not file_path:
                continue
            
            if file_path not in file_nodes:
                file_id = generate_uuid()
                file_node = EvidenceNode(
                    id=file_id,
                    case_id=self.case_id,
                    type=EvidenceNodeType.FILE,
                    label=file_path.split("\\")[-1] if "\\" in file_path else file_path,
                    properties_json={
                        "path": file_path,
                        "size": entry.get("size"),
                        "md5": entry.get("md5"),
                        "sha1": entry.get("sha1"),
                        "actions": []
                    },
                    first_seen=parse_iso_datetime(entry.get("timestamp")),
                    suspicion_score=self._calculate_file_suspicion(file_path),
                    tool_run_id=tool_run_id
                )
                file_nodes[file_path] = file_node
                nodes.append(file_node)
            
            # Add action to file properties
            file_nodes[file_path].properties_json["actions"].append({
                "action": entry.get("action"),
                "timestamp": entry.get("timestamp")
            })
        
        return nodes, edges
    
    async def _build_autorun_evidence(
        self, 
        result: Dict[str, Any], 
        tool_run_id: str
    ) -> tuple[List[EvidenceNode], List[EvidenceEdge]]:
        """Build evidence from autorun result."""
        nodes = []
        edges = []
        
        for entry in result.get("entries", []):
            autorun_id = generate_uuid()
            autorun_node = EvidenceNode(
                id=autorun_id,
                case_id=self.case_id,
                type=EvidenceNodeType.OTHER,
                label=entry.get("name", "Unknown Autorun"),
                properties_json={
                    "type": "autorun",
                    "name": entry.get("name"),
                    "path": entry.get("path"),
                    "location": entry.get("location"),
                    "autorun_type": entry.get("type"),
                    "enabled": entry.get("enabled")
                },
                suspicion_score=self._calculate_autorun_suspicion(entry),
                tool_run_id=tool_run_id
            )
            nodes.append(autorun_node)
        
        return nodes, edges
    
    async def _build_event_log_evidence(
        self, 
        result: Dict[str, Any], 
        tool_run_id: str
    ) -> tuple[List[EvidenceNode], List[EvidenceEdge]]:
        """Build evidence from event log result."""
        nodes = []
        edges = []
        
        for event in result.get("events", []):
            event_id = generate_uuid()
            event_node = EvidenceNode(
                id=event_id,
                case_id=self.case_id,
                type=EvidenceNodeType.LOG_EVENT,
                label=f"Event {event.get('event_id')} - {event.get('source', '').split('-')[-1]}",
                properties_json={
                    "event_id": event.get("event_id"),
                    "level": event.get("level"),
                    "source": event.get("source"),
                    "message": event.get("message"),
                    "user": event.get("user"),
                    "computer": event.get("computer")
                },
                first_seen=parse_iso_datetime(event.get("timestamp")),
                suspicion_score=self._calculate_event_suspicion(event),
                tool_run_id=tool_run_id
            )
            nodes.append(event_node)
        
        return nodes, edges
    
    async def _build_binary_evidence(
        self, 
        result: Dict[str, Any], 
        tool_run_id: str
    ) -> tuple[List[EvidenceNode], List[EvidenceEdge]]:
        """Build evidence from binary analysis result.""" 
        nodes = []
        edges = []
        
        binary_id = generate_uuid()
        binary_node = EvidenceNode(
            id=binary_id,
            case_id=self.case_id,
            type=EvidenceNodeType.FILE,
            label=result.get("path", "").split("\\")[-1],
            properties_json={
                "path": result.get("path"),
                "md5": result.get("md5"),
                "sha1": result.get("sha1"),
                "sha256": result.get("sha256"),
                "size": result.get("size"),
                "file_type": result.get("file_type"),
                "signed": result.get("signed"),
                "signer": result.get("signer"),
                "compile_time": result.get("compile_time"),
                "yara_matches": result.get("yara_matches", []),
                "suspicious_indicators": result.get("suspicious_indicators", [])
            },
            suspicion_score=self._calculate_binary_suspicion(result),
            tool_run_id=tool_run_id
        )
        nodes.append(binary_node)
        
        return nodes, edges
    
    def _calculate_process_suspicion(self, proc: Dict[str, Any]) -> float:
        """Calculate suspicion score for a process."""
        suspicion = 0.0
        
        # Check for suspicious process names
        name = proc.get("name", "").lower()
        if name in ["cmd.exe", "powershell.exe", "wscript.exe", "cscript.exe"]:
            suspicion += 0.3
        
        # Check for suspicious paths
        path = proc.get("path", "").lower()
        if "temp" in path or "appdata" in path:
            suspicion += 0.4
        
        # Check command line for encoded commands
        cmdline = proc.get("command_line", "").lower()
        if "-enc" in cmdline or "invoke-" in cmdline:
            suspicion += 0.5
        
        return min(suspicion, 1.0)
    
    def _calculate_network_suspicion(self, conn: Dict[str, Any]) -> float:
        """Calculate suspicion score for a network connection."""
        suspicion = 0.0
        
        remote_addr = conn.get("remote_address", "")
        
        # Check for external IPs (not private)
        if not (remote_addr.startswith("192.168.") or 
                remote_addr.startswith("10.") or 
                remote_addr.startswith("172.") or
                remote_addr == "127.0.0.1"):
            suspicion += 0.3
        
        # Check for suspicious ports
        remote_port = conn.get("remote_port", 0)
        if remote_port in [4444, 8080, 9999]:  # Common backdoor ports
            suspicion += 0.6
        
        return min(suspicion, 1.0)
    
    def _calculate_file_suspicion(self, file_path: str) -> float:
        """Calculate suspicion score for a file."""
        suspicion = 0.0
        
        path_lower = file_path.lower()
        
        # Check for suspicious locations
        if "temp" in path_lower or "downloads" in path_lower:
            suspicion += 0.3
        
        # Check for double extensions
        if file_path.count(".") > 1:
            suspicion += 0.2
        
        # Check for suspicious names
        filename = file_path.split("\\")[-1].lower()
        if any(word in filename for word in ["invoice", "update", "svchost"]):
            suspicion += 0.4
        
        return min(suspicion, 1.0)
    
    def _calculate_autorun_suspicion(self, entry: Dict[str, Any]) -> float:
        """Calculate suspicion score for an autorun entry."""
        suspicion = 0.0
        
        # Check path location
        path = entry.get("path", "").lower()
        if "temp" in path or "appdata" in path:
            suspicion += 0.5
        
        # Check for unsigned executables in suspicious locations
        if not entry.get("path", "").startswith("C:\\Program Files"):
            suspicion += 0.3
        
        return min(suspicion, 1.0)
    
    def _calculate_event_suspicion(self, event: Dict[str, Any]) -> float:
        """Calculate suspicion score for an event log entry."""
        suspicion = 0.0
        
        event_id = event.get("event_id")
        
        # High-value security events
        if event_id in [4625, 4648, 4672]:  # Failed login, explicit creds, special privileges
            suspicion += 0.4
        
        # Process creation events
        if event_id == 4688:
            message = event.get("message", "").lower()
            if any(word in message for word in ["powershell", "cmd", "encoded"]):
                suspicion += 0.5
        
        # Service installation
        if event_id == 7045:
            suspicion += 0.6
        
        return min(suspicion, 1.0)
    
    def _calculate_binary_suspicion(self, result: Dict[str, Any]) -> float:
        """Calculate suspicion score for a binary."""
        suspicion = 0.0
        
        # Unsigned binaries
        if not result.get("signed", True):
            suspicion += 0.3
        
        # YARA matches
        yara_matches = result.get("yara_matches", [])
        if yara_matches:
            suspicion += 0.5
        
        # Suspicious indicators
        indicators = result.get("suspicious_indicators", [])
        suspicion += min(len(indicators) * 0.1, 0.4)
        
        return min(suspicion, 1.0)
    
    def _generate_output_summary(self, function_name: str, result: Dict[str, Any]) -> str:
        """Generate a summary of the tool output."""
        if function_name == "get_system_overview":
            proc_count = len(result.get("processes", []))
            conn_count = len(result.get("network_connections", []))
            return f"Found {proc_count} processes, {conn_count} network connections"
            
        elif function_name == "extract_mft_timeline":
            entry_count = len(result.get("entries", []))
            return f"Extracted {entry_count} timeline entries"
            
        elif function_name == "list_autoruns":
            entry_count = len(result.get("entries", []))
            return f"Found {entry_count} autorun entries"
            
        elif function_name == "parse_windows_event_logs":
            event_count = len(result.get("events", []))
            return f"Parsed {event_count} event log entries"
            
        elif function_name == "triage_suspicious_binaries":
            yara_count = len(result.get("yara_matches", []))
            return f"Binary analysis complete, {yara_count} YARA matches"
            
        else:
            return f"Completed {function_name}"