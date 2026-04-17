"""Mock data loader for demo investigations."""
import json
import random
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timedelta
from app.config import MOCK_DATA_DIR

class MockDataLoader:
    """Loads mock MCP responses from JSON files for demo cases."""
    
    def __init__(self):
        self.mock_data_dir = MOCK_DATA_DIR
        self._ensure_mock_data()
    
    def _ensure_mock_data(self):
        """Ensure mock data directory exists and has sample data."""
        self.mock_data_dir.mkdir(exist_ok=True)
        
        # Create sample mock data if it doesn't exist
        sample_data = {
            "get_system_overview": self._generate_system_overview(),
            "extract_mft_timeline": self._generate_mft_timeline(),
            "list_autoruns": self._generate_autoruns(),
            "parse_windows_event_logs": self._generate_event_logs(),
            "triage_suspicious_binaries": self._generate_binary_analysis(),
            "yara_scan_path": self._generate_yara_results()
        }
        
        for function_name, data in sample_data.items():
            mock_file = self.mock_data_dir / f"{function_name}.json"
            if not mock_file.exists():
                mock_file.write_text(json.dumps(data, indent=2))
    
    def get_mock_result(
        self, 
        function_name: str, 
        params: Dict[str, Any],
        case_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get mock result for a function call."""
        mock_file = self.mock_data_dir / f"{function_name}.json"
        
        if mock_file.exists():
            with open(mock_file) as f:
                base_data = json.load(f)
        else:
            # Generate on-the-fly for unknown functions
            base_data = self._generate_generic_result(function_name, params)
        
        # Add some randomization and parameter-specific modifications
        result = self._customize_result(base_data, function_name, params)
        
        return result
    
    def _customize_result(
        self, 
        base_data: Dict[str, Any], 
        function_name: str, 
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Customize result based on parameters."""
        result = base_data.copy()
        
        # Add parameter-specific customizations
        if function_name == "parse_windows_event_logs":
            if "event_ids" in params:
                # Filter events by requested IDs
                requested_ids = params["event_ids"]
                if "events" in result:
                    result["events"] = [
                        event for event in result["events"]
                        if event["event_id"] in requested_ids
                    ]
        
        # Add some randomness to make each call unique
        if "total_count" in result:
            result["total_count"] += random.randint(-10, 10)
        
        return result
    
    def _generate_system_overview(self) -> Dict[str, Any]:
        """Generate mock system overview data."""
        return {
            "hostname": "DESKTOP-ABC123",
            "os_version": "Windows 10 Pro 21H2",
            "domain": "CORP.LOCAL",
            "users": ["Administrator", "user1", "service_account"],
            "processes": [
                {
                    "pid": 4,
                    "name": "System",
                    "path": "",
                    "command_line": "",
                    "parent_pid": 0,
                    "start_time": "2024-01-15T08:30:00Z",
                    "user": "NT AUTHORITY\\SYSTEM"
                },
                {
                    "pid": 1234,
                    "name": "cmd.exe",
                    "path": "C:\\Windows\\System32\\cmd.exe",
                    "command_line": "cmd.exe /c whoami",
                    "parent_pid": 2456,
                    "start_time": "2024-01-15T14:25:33Z",
                    "user": "CORP\\user1"
                },
                {
                    "pid": 5678,
                    "name": "powershell.exe",
                    "path": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
                    "command_line": "powershell.exe -enc UwB0AGEAcgB0AC0AUwBsAGUAZQBwACAALQBzACAAMQAwAA==",
                    "parent_pid": 1234,
                    "start_time": "2024-01-15T14:26:15Z",
                    "user": "CORP\\user1"
                }
            ],
            "network_connections": [
                {
                    "protocol": "TCP",
                    "local_address": "192.168.1.100",
                    "local_port": 49152,
                    "remote_address": "192.168.1.1",
                    "remote_port": 80,
                    "state": "ESTABLISHED",
                    "pid": 1234
                },
                {
                    "protocol": "TCP", 
                    "local_address": "192.168.1.100",
                    "local_port": 49153,
                    "remote_address": "185.199.108.153",
                    "remote_port": 443,
                    "state": "ESTABLISHED",
                    "pid": 5678
                }
            ],
            "uptime": "7 days, 3:45:22",
            "last_boot": "2024-01-08T09:15:00Z"
        }
    
    def _generate_mft_timeline(self) -> Dict[str, Any]:
        """Generate mock MFT timeline data.""" 
        entries = []
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        
        suspicious_files = [
            "C:\\Users\\user1\\Downloads\\invoice.exe",
            "C:\\Windows\\Temp\\update.bat",
            "C:\\Users\\user1\\AppData\\Roaming\\svchost.exe"
        ]
        
        for i in range(50):
            timestamp = base_time + timedelta(minutes=i)
            if i < len(suspicious_files):
                file_path = suspicious_files[i]
            else:
                file_path = f"C:\\Users\\user1\\Documents\\file{i}.txt"
            
            entries.append({
                "timestamp": timestamp.isoformat() + "Z",
                "action": random.choice(["created", "modified", "accessed"]),
                "file_path": file_path,
                "size": random.randint(1024, 1024*1024),
                "md5": f"{'a' * 32}",
                "sha1": f"{'b' * 40}"
            })
        
        return {
            "entries": entries,
            "total_count": len(entries),
            "filtered_count": len(entries)
        }
    
    def _generate_autoruns(self) -> Dict[str, Any]:
        """Generate mock autorun data."""
        return {
            "entries": [
                {
                    "name": "Windows Security Health Service",
                    "path": "C:\\Windows\\System32\\SecurityHealthService.exe",
                    "location": "HKLM\\System\\CurrentControlSet\\Services\\SecurityHealthService",
                    "type": "service",
                    "enabled": True
                },
                {
                    "name": "Suspicious Updater",
                    "path": "C:\\Users\\user1\\AppData\\Roaming\\updater.exe",
                    "location": "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run",
                    "type": "registry",
                    "enabled": True
                },
                {
                    "name": "Microsoft Office",
                    "path": "C:\\Program Files\\Microsoft Office\\Office16\\WINWORD.EXE",
                    "location": "C:\\Users\\user1\\AppData\\Roaming\\Microsoft\\Windows\\Start Menu\\Programs\\Startup",
                    "type": "startup_folder", 
                    "enabled": True
                }
            ]
        }
    
    def _generate_event_logs(self) -> Dict[str, Any]:
        """Generate mock Windows event log data."""
        events = []
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        
        # Generate suspicious login events
        suspicious_events = [
            {
                "event_id": 4624,
                "level": "Information",
                "timestamp": (base_time + timedelta(minutes=1)).isoformat() + "Z",
                "source": "Microsoft-Windows-Security-Auditing",
                "message": "An account was successfully logged on. Subject: Security ID: S-1-5-21-123456789-123456789-123456789-1001 Account Name: user1 Account Domain: CORP Logon ID: 0x12345",
                "user": "user1",
                "computer": "DESKTOP-ABC123"
            },
            {
                "event_id": 4688,
                "level": "Information", 
                "timestamp": (base_time + timedelta(minutes=5)).isoformat() + "Z",
                "source": "Microsoft-Windows-Security-Auditing",
                "message": "A new process has been created. Subject: Security ID: S-1-5-21-123456789-123456789-123456789-1001 Process Information: New Process ID: 0x1234 New Process Name: C:\\Users\\user1\\Downloads\\invoice.exe",
                "user": "user1",
                "computer": "DESKTOP-ABC123"
            },
            {
                "event_id": 7045,
                "level": "Information",
                "timestamp": (base_time + timedelta(minutes=10)).isoformat() + "Z", 
                "source": "Service Control Manager",
                "message": "A service was installed in the system. Service Name: FakeService Service File Name: C:\\Windows\\Temp\\service.exe",
                "user": "SYSTEM",
                "computer": "DESKTOP-ABC123"
            }
        ]
        
        return {
            "events": suspicious_events,
            "total_count": len(suspicious_events)
        }
    
    def _generate_binary_analysis(self) -> Dict[str, Any]:
        """Generate mock binary analysis data."""
        return {
            "path": "C:\\Users\\user1\\Downloads\\invoice.exe",
            "md5": "a1b2c3d4e5f6789012345678901234567",
            "sha1": "b2c3d4e5f67890123456789012345678901234567890",
            "sha256": "c3d4e5f678901234567890123456789012345678901234567890123456789012",
            "size": 245760,
            "file_type": "PE32 executable",
            "signed": False,
            "signer": None,
            "compile_time": "2024-01-10T03:22:15Z",
            "yara_matches": ["generic_malware", "suspicious_behavior"],
            "suspicious_indicators": [
                "No digital signature",
                "High entropy (packed/encrypted)",
                "Connects to suspicious IP addresses",
                "Creates persistence mechanisms",
                "Modifies system files"
            ]
        }
    
    def _generate_yara_results(self) -> Dict[str, Any]:
        """Generate mock YARA scan results."""
        return {
            "matches": [
                {
                    "rule": "generic_malware",
                    "file": "C:\\Users\\user1\\Downloads\\invoice.exe",
                    "strings": ["$mz", "$suspicious_api"],
                    "metadata": {"description": "Generic malware indicators"}
                },
                {
                    "rule": "powershell_empire",
                    "file": "C:\\Windows\\Temp\\update.bat", 
                    "strings": ["$empire_pattern"],
                    "metadata": {"description": "PowerShell Empire indicators"}
                }
            ],
            "scanned_files": 1523,
            "match_count": 2
        }
    
    def _generate_generic_result(self, function_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a generic result for unknown functions."""
        return {
            "status": "success",
            "message": f"Mock result for {function_name}",
            "data": params,
            "timestamp": datetime.utcnow().isoformat()
        }