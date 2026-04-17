#!/usr/bin/env python3
"""
SeniorAnalyst-AI CLI Tool

Command-line interface for managing autonomous incident response investigations.
"""
import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Optional

import httpx


class SeniorAnalystCLI:
    """CLI client for SeniorAnalyst-AI."""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url.rstrip('/')
        self.client = httpx.AsyncClient()
    
    async def health_check(self) -> bool:
        """Check if the backend API is available."""
        try:
            response = await self.client.get(f"{self.api_base_url}/api/health")
            return response.status_code == 200
        except Exception:
            return False
    
    async def list_cases(self, status: Optional[str] = None) -> dict:
        """List all cases."""
        params = {}
        if status:
            params['status'] = status
        
        response = await self.client.get(f"{self.api_base_url}/api/cases", params=params)
        response.raise_for_status()
        return response.json()
    
    async def get_case(self, case_id: str) -> dict:
        """Get detailed case information."""
        response = await self.client.get(f"{self.api_base_url}/api/cases/{case_id}")
        response.raise_for_status()
        return response.json()
    
    async def create_case(
        self, 
        name: str, 
        case_path: str, 
        mode: str = "demo",
        host_role: str = "workstation",
        auto_start: bool = False
    ) -> dict:
        """Create a new case."""
        data = {
            "name": name,
            "case_path": case_path,
            "mode": mode,
            "host_role": host_role,
            "auto_start": auto_start
        }
        
        response = await self.client.post(f"{self.api_base_url}/api/cases", json=data)
        response.raise_for_status()
        return response.json()
    
    async def start_case(self, case_id: str) -> dict:
        """Start investigation for a case."""
        response = await self.client.post(f"{self.api_base_url}/api/cases/{case_id}/start")
        response.raise_for_status()
        return response.json()
    
    async def get_demo_cases(self) -> dict:
        """List available demo cases."""
        response = await self.client.get(f"{self.api_base_url}/api/demo-cases")
        response.raise_for_status()
        return response.json()
    
    async def run_demo_case(self, demo_id: str, name_override: Optional[str] = None) -> dict:
        """Run a demo case."""
        data = {}
        if name_override:
            data['name_override'] = name_override
        
        response = await self.client.post(
            f"{self.api_base_url}/api/demo-cases/{demo_id}/run", 
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    async def monitor_case(self, case_id: str, show_logs: bool = False):
        """Monitor a running case (polling-based)."""
        print(f"Monitoring case {case_id}...")
        print("Press Ctrl+C to stop monitoring\n")
        
        last_status = None
        last_phase = None
        
        try:
            while True:
                case_data = await self.get_case(case_id)
                
                status = case_data['status']
                current_phase = case_data['current_phase']
                
                # Show status changes
                if status != last_status:
                    print(f"[{time.strftime('%H:%M:%S')}] Status: {status.upper()}")
                    last_status = status
                
                # Show phase changes
                if current_phase != last_phase:
                    print(f"[{time.strftime('%H:%M:%S')}] Phase: {current_phase.upper()}")
                    last_phase = current_phase
                
                # Show progress
                completed_phases = sum(1 for p in case_data['phases'] if p['status'] == 'completed')
                total_phases = len(case_data['phases'])
                progress = (completed_phases / total_phases) * 100
                
                print(f"\rProgress: {progress:.0f}% ({completed_phases}/{total_phases} phases) | "
                      f"Findings: {case_data['stats']['findings_total']} | "
                      f"Self-checks: {case_data['stats']['self_checks']}", end="")
                
                # Exit if completed or failed
                if status in ['completed', 'error']:
                    print(f"\n\nInvestigation {status}!")
                    if status == 'error' and 'error_message' in case_data:
                        print(f"Error: {case_data['error_message']}")
                    break
                
                await asyncio.sleep(2)  # Poll every 2 seconds
                
        except KeyboardInterrupt:
            print("\n\nMonitoring stopped.")
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


async def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="SeniorAnalyst-AI CLI - Autonomous incident response investigations"
    )
    parser.add_argument(
        "--api-url", 
        default="http://localhost:8000",
        help="Backend API URL (default: http://localhost:8000)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # List cases
    list_parser = subparsers.add_parser("list", help="List cases")
    list_parser.add_argument("--status", help="Filter by status")
    
    # Create case
    create_parser = subparsers.add_parser("create", help="Create new case")
    create_parser.add_argument("--name", required=True, help="Case name")
    create_parser.add_argument("--case-path", required=True, help="Case path")
    create_parser.add_argument("--mode", choices=["live", "demo"], default="demo", help="Investigation mode")
    create_parser.add_argument("--host-role", choices=["workstation", "server", "domain_controller", "other"], 
                              default="workstation", help="Host role")
    create_parser.add_argument("--start", action="store_true", help="Start investigation immediately")
    
    # Get case details
    get_parser = subparsers.add_parser("get", help="Get case details")
    get_parser.add_argument("case_id", help="Case ID")
    
    # Start case
    start_parser = subparsers.add_parser("start", help="Start case investigation") 
    start_parser.add_argument("case_id", help="Case ID")
    
    # Monitor case
    monitor_parser = subparsers.add_parser("monitor", help="Monitor running case")
    monitor_parser.add_argument("case_id", help="Case ID")
    monitor_parser.add_argument("--logs", action="store_true", help="Show detailed logs")
    
    # Demo cases
    demo_parser = subparsers.add_parser("demo", help="Demo case operations")
    demo_subparsers = demo_parser.add_subparsers(dest="demo_command")
    
    demo_list = demo_subparsers.add_parser("list", help="List demo cases")
    
    demo_run = demo_subparsers.add_parser("run", help="Run demo case")
    demo_run.add_argument("demo_id", help="Demo case ID")
    demo_run.add_argument("--name", help="Override case name")
    demo_run.add_argument("--monitor", action="store_true", help="Monitor after starting")
    
    # Health check
    subparsers.add_parser("health", help="Check API health")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = SeniorAnalystCLI(args.api_url)
    
    try:
        # Health check first
        if not await cli.health_check():
            print(f"ERROR: Cannot connect to API at {args.api_url}", file=sys.stderr)
            print("Make sure the backend server is running.", file=sys.stderr)
            sys.exit(1)
        
        if args.command == "health":
            print("✓ API is healthy")
        
        elif args.command == "list":
            data = await cli.list_cases(args.status)
            cases = data['cases']
            
            if not cases:
                print("No cases found.")
                return
            
            print(f"{'ID':<12} {'Name':<30} {'Mode':<6} {'Status':<12} {'Findings':<10} {'Created'}")
            print("-" * 90)
            
            for case in cases:
                case_id_short = case['id'][:8] + "..."
                created = case['created_at'][:16].replace('T', ' ')
                print(f"{case_id_short:<12} {case['name'][:30]:<30} {case['mode']:<6} "
                      f"{case['status']:<12} {case['findings_count']:<10} {created}")
        
        elif args.command == "create":
            print(f"Creating case '{args.name}'...")
            
            case_data = await cli.create_case(
                name=args.name,
                case_path=args.case_path,
                mode=args.mode,
                host_role=args.host_role,
                auto_start=args.start
            )
            
            print(f"✓ Case created: {case_data['id']}")
            
            if args.start:
                print("Investigation started automatically.")
                await cli.monitor_case(case_data['id'])
        
        elif args.command == "get":
            case_data = await cli.get_case(args.case_id)
            
            print(f"Case: {case_data['name']}")
            print(f"ID: {case_data['id']}")
            print(f"Status: {case_data['status'].upper()}")
            print(f"Mode: {case_data['mode'].upper()}")
            print(f"Current Phase: {case_data['current_phase'].upper()}")
            print(f"Findings: {case_data['stats']['findings_total']} "
                  f"({case_data['stats']['findings_confirmed']} confirmed)")
            print(f"Self-checks: {case_data['stats']['self_checks']}")
            print(f"Created: {case_data['created_at']}")
            print(f"Updated: {case_data['updated_at']}")
            
            print("\nPhases:")
            for phase in case_data['phases']:
                status_icon = "✓" if phase['status'] == 'completed' else "○"
                print(f"  {status_icon} {phase['name'].upper()} - {phase['status']}")
        
        elif args.command == "start":
            print(f"Starting investigation for case {args.case_id}...")
            await cli.start_case(args.case_id)
            print("✓ Investigation started")
            await cli.monitor_case(args.case_id)
        
        elif args.command == "monitor":
            await cli.monitor_case(args.case_id, args.logs)
        
        elif args.command == "demo":
            if args.demo_command == "list":
                data = await cli.get_demo_cases()
                demo_cases = data['demo_cases']
                
                print(f"{'ID':<25} {'Name':<30} {'Description'}")
                print("-" * 80)
                
                for demo in demo_cases:
                    print(f"{demo['id']:<25} {demo['name'][:30]:<30} {demo['description'][:50]}...")
            
            elif args.demo_command == "run":
                print(f"Running demo case '{args.demo_id}'...")
                
                result = await cli.run_demo_case(args.demo_id, args.name)
                case_id = result['case_id']
                
                print(f"✓ Demo case started: {case_id}")
                
                if args.monitor:
                    await cli.monitor_case(case_id)
            else:
                demo_parser.print_help()
        
    except httpx.HTTPStatusError as e:
        print(f"API Error: {e.response.status_code} - {e.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        await cli.close()


if __name__ == "__main__":
    asyncio.run(main())