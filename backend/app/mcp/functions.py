"""High-level typed forensic functions for MCP integration."""
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from datetime import datetime

# Function parameter schemas
class SystemOverviewParams(BaseModel):
    include_processes: bool = True
    include_network: bool = True

class TimelineParams(BaseModel):
    path: str = "C:/"
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    max_entries: int = 10000

class LogParseParams(BaseModel):
    log_type: str  # "security", "system", "application"
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    event_ids: Optional[List[int]] = None

class BinaryTriageParams(BaseModel):
    path: str
    check_signatures: bool = True
    yara_rules: bool = True

class YaraScanParams(BaseModel):
    path: str
    rules_path: Optional[str] = None
    recursive: bool = True

# Function output schemas
class ProcessInfo(BaseModel):
    pid: int
    name: str
    path: str
    command_line: str
    parent_pid: int
    start_time: str
    user: str

class NetworkConnection(BaseModel):
    protocol: str
    local_address: str
    local_port: int
    remote_address: str
    remote_port: int
    state: str
    pid: int

class SystemOverviewResult(BaseModel):
    hostname: str
    os_version: str
    domain: Optional[str]
    users: List[str]
    processes: List[ProcessInfo]
    network_connections: List[NetworkConnection]
    uptime: str
    last_boot: str

class TimelineEntry(BaseModel):
    timestamp: str
    action: str  # "created", "modified", "accessed", "deleted"
    file_path: str
    size: Optional[int]
    md5: Optional[str]
    sha1: Optional[str]

class TimelineResult(BaseModel):
    entries: List[TimelineEntry]
    total_count: int
    filtered_count: int

class AutorunEntry(BaseModel):
    name: str
    path: str
    location: str  # registry key or file location
    type: str  # "registry", "startup_folder", "service", "task"
    enabled: bool

class AutorunResult(BaseModel):
    entries: List[AutorunEntry]

class EventLogEntry(BaseModel):
    event_id: int
    level: str
    timestamp: str
    source: str
    message: str
    user: Optional[str]
    computer: str

class EventLogResult(BaseModel):
    events: List[EventLogEntry]
    total_count: int

class BinaryAnalysis(BaseModel):
    path: str
    md5: str
    sha1: str
    sha256: str
    size: int
    file_type: str
    signed: bool
    signer: Optional[str]
    compile_time: Optional[str]
    yara_matches: List[str]
    suspicious_indicators: List[str]

class YaraScanResult(BaseModel):
    matches: List[Dict[str, Any]]
    scanned_files: int
    match_count: int

# MCP function definitions with their schemas
MCP_FUNCTIONS = {
    "get_system_overview": {
        "description": "Get basic system information, running processes, and network connections",
        "params_schema": SystemOverviewParams,
        "result_schema": SystemOverviewResult,
        "phase": "triage"
    },
    "extract_mft_timeline": {
        "description": "Extract NTFS MFT timeline for file system activity",
        "params_schema": TimelineParams,
        "result_schema": TimelineResult,
        "phase": "triage"
    },
    "list_users": {
        "description": "List system users and their last login times",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "triage"
    },
    "list_autoruns": {
        "description": "List startup programs and persistence mechanisms",
        "params_schema": BaseModel,
        "result_schema": AutorunResult,
        "phase": "scoping"
    },
    "list_scheduled_tasks": {
        "description": "List Windows scheduled tasks",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "scoping"
    },
    "analyze_prefetch": {
        "description": "Analyze Windows Prefetch files for program execution",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "scoping"
    },
    "parse_amcache": {
        "description": "Parse AmCache registry hive for application execution",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "scoping"
    },
    "list_recent_docs": {
        "description": "List recently accessed documents from various sources",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "scoping"
    },
    "parse_windows_event_logs": {
        "description": "Parse Windows Event Logs for security and system events",
        "params_schema": LogParseParams,
        "result_schema": EventLogResult,
        "phase": "deep_analysis"
    },
    "parse_firewall_logs": {
        "description": "Parse Windows Firewall logs",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "deep_analysis"
    },
    "parse_webserver_logs": {
        "description": "Parse web server access and error logs",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "deep_analysis"
    },
    "triage_suspicious_binaries": {
        "description": "Analyze suspicious binary files for malware indicators",
        "params_schema": BinaryTriageParams,
        "result_schema": BinaryAnalysis,
        "phase": "deep_analysis"
    },
    "check_known_bad_hashes": {
        "description": "Check file hashes against known malware databases",
        "params_schema": BaseModel,
        "result_schema": Dict,
        "phase": "deep_analysis"
    },
    "yara_scan_path": {
        "description": "Scan files with YARA rules for malware detection",
        "params_schema": YaraScanParams,
        "result_schema": YaraScanResult,
        "phase": "deep_analysis"
    }
}