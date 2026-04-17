"""Report generator for investigation reports."""
from datetime import datetime
from typing import List, Dict, Any
from sqlmodel import Session, select
from app.models import Report, Case, Finding, EvidenceNode, ToolRun, SelfCheck
from app.models.finding import FindingStatus
from app.utils.ids import generate_uuid
from app.config import OUTPUT_DIR

class ReportGenerator:
    """Generates structured Markdown reports from investigation data."""
    
    def __init__(self, session: Session, case_id: str):
        self.session = session
        self.case_id = case_id
    
    async def generate_report(self) -> str:
        """Generate a complete investigation report."""
        # Get case information
        case = self.session.get(Case, self.case_id)
        if not case:
            raise ValueError(f"Case {self.case_id} not found")
        
        # Collect data for report
        findings = self._get_findings()
        evidence_nodes = self._get_evidence_nodes()
        tool_runs = self._get_tool_runs()
        self_checks = self._get_self_checks()
        
        # Generate report sections
        report_content = self._build_report_markdown(
            case, findings, evidence_nodes, tool_runs, self_checks
        )
        
        # Save report to database
        existing_report = self.session.exec(
            select(Report).where(Report.case_id == self.case_id)
        ).first()
        
        if existing_report:
            existing_report.content_markdown = report_content
            existing_report.generated_at = datetime.utcnow()
        else:
            report = Report(
                id=generate_uuid(),
                case_id=self.case_id,
                content_markdown=report_content,
                generated_at=datetime.utcnow()
            )
            self.session.add(report)
        
        self.session.commit()
        
        # Write to file system
        await self._write_report_to_file(case, report_content)
        
        return report_content
    
    def _get_findings(self) -> List[Finding]:
        """Get all findings for the case."""
        query = select(Finding).where(Finding.case_id == self.case_id)
        return list(self.session.exec(query).all())
    
    def _get_evidence_nodes(self) -> List[EvidenceNode]:
        """Get all evidence nodes for the case."""
        query = select(EvidenceNode).where(EvidenceNode.case_id == self.case_id)
        return list(self.session.exec(query).all())
    
    def _get_tool_runs(self) -> List[ToolRun]:
        """Get all tool runs for the case."""
        query = select(ToolRun).where(ToolRun.case_id == self.case_id)
        return list(self.session.exec(query).all())
    
    def _get_self_checks(self) -> List[SelfCheck]:
        """Get all self-checks for the case."""
        query = select(SelfCheck).where(SelfCheck.case_id == self.case_id)
        return list(self.session.exec(query).all())
    
    def _build_report_markdown(
        self,
        case: Case,
        findings: List[Finding],
        evidence_nodes: List[EvidenceNode],
        tool_runs: List[ToolRun],
        self_checks: List[SelfCheck]
    ) -> str:
        """Build the complete Markdown report."""
        
        # Calculate statistics
        confirmed_findings = [f for f in findings if f.status == FindingStatus.CONFIRMED]
        inferred_findings = [f for f in findings if f.status == FindingStatus.INFERRED]
        retracted_findings = [f for f in findings if f.status == FindingStatus.RETRACTED]
        
        high_suspicion_evidence = [e for e in evidence_nodes if e.suspicion_score > 0.7]
        successful_tools = [t for t in tool_runs if t.status.value == "success"]
        
        # Build report
        report = f"""# Investigation Report: {case.name}

**Case ID:** {case.id}  
**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}  
**Mode:** {case.mode.value.title()}  
**Host Role:** {case.host_role.value.title()}  
**Status:** {case.status.value.title()}  

---

## Executive Summary

Investigation completed for case **{case.name}** using autonomous analysis capabilities. The investigation identified **{len(confirmed_findings)} confirmed** and **{len(inferred_findings)} inferred** security findings through analysis of system artifacts, logs, and behavioral indicators.

### Key Statistics
- **Total Findings:** {len(findings)} ({len(confirmed_findings)} confirmed, {len(inferred_findings)} inferred, {len(retracted_findings)} retracted)
- **Evidence Artifacts:** {len(evidence_nodes)} nodes analyzed
- **High-Suspicion Items:** {len(high_suspicion_evidence)} artifacts
- **Tool Executions:** {len(successful_tools)} successful forensic function calls
- **Self-Check Cycles:** {len(self_checks)} consistency validation cycles

---

## Scope and Environment

**Investigation Period:** {case.time_start.strftime('%Y-%m-%d %H:%M:%S') if case.time_start else 'Not specified'} to {case.time_end.strftime('%Y-%m-%d %H:%M:%S') if case.time_end else 'Not specified'}

**Case Path:** `{case.case_path}`

**Analysis Focus:** Comprehensive system triage, persistence mechanisms, log analysis, and malware detection.

---

## Investigation Methodology

The investigation followed a structured 5-phase approach:

1. **TRIAGE** - System overview, user enumeration, basic timeline
2. **SCOPING** - Autorun analysis, scheduled tasks, program execution artifacts  
3. **DEEP ANALYSIS** - Event log analysis, malware triage, YARA scanning
4. **SYNTHESIS** - Cross-correlation, consistency validation, finding generation
5. **REPORTING** - Report generation and evidence packaging

### Tools Executed
{self._format_tool_summary(successful_tools)}

---

## Detailed Findings

{self._format_findings_section(confirmed_findings, inferred_findings, retracted_findings)}

---

## Timeline of Key Events

{self._format_timeline_section(evidence_nodes)}

---

## Impacted Assets and Users

{self._format_assets_section(evidence_nodes)}

---

## Evidence Summary

**Total Evidence Artifacts:** {len(evidence_nodes)}

{self._format_evidence_summary(evidence_nodes)}

---

## Quality Assurance

**Self-Check Cycles:** {len(self_checks)}

{self._format_self_check_summary(self_checks)}

---

## Recommended Next Steps

{self._format_recommendations(findings, evidence_nodes)}

---

## Technical Notes

- **Evidence Graph:** {len(evidence_nodes)} nodes with full provenance tracking
- **Audit Trail:** All findings traceable to specific tool outputs and evidence
- **Confidence Scoring:** Findings rated 0.0-1.0 based on supporting evidence
- **Self-Validation:** {len(self_checks)} consistency check cycles performed

---

*Report generated by SeniorAnalyst-AI autonomous investigation system*
"""
        
        return report
    
    def _format_tool_summary(self, tool_runs: List[ToolRun]) -> str:
        """Format summary of executed tools."""
        if not tool_runs:
            return "No successful tool executions recorded."
        
        # Group by function name
        tool_counts = {}
        for run in tool_runs:
            if run.function_name not in tool_counts:
                tool_counts[run.function_name] = 0
            tool_counts[run.function_name] += 1
        
        lines = []
        for func_name, count in sorted(tool_counts.items()):
            lines.append(f"- **{func_name}**: {count} execution{'s' if count > 1 else ''}")
        
        return "\n".join(lines)
    
    def _format_findings_section(
        self, 
        confirmed: List[Finding], 
        inferred: List[Finding], 
        retracted: List[Finding]
    ) -> str:
        """Format the detailed findings section."""
        sections = []
        
        if confirmed:
            sections.append("### 🔴 CONFIRMED Findings\n")
            for i, finding in enumerate(confirmed, 1):
                sections.append(f"#### {i}. {finding.title}")
                sections.append(f"**Confidence:** {finding.confidence:.1%}")
                sections.append(f"**Category:** {finding.category.value.title()}")
                sections.append(f"**Evidence References:** {', '.join([f'EVID-{eid[:8]}' for eid in finding.evidence_ids_json])}")
                sections.append(f"\n{finding.description}\n")
        
        if inferred:
            sections.append("### 🟡 INFERRED Findings\n")
            for i, finding in enumerate(inferred, 1):
                sections.append(f"#### {i}. {finding.title}")
                sections.append(f"**Confidence:** {finding.confidence:.1%}")
                sections.append(f"**Category:** {finding.category.value.title()}")
                sections.append(f"**Evidence References:** {', '.join([f'EVID-{eid[:8]}' for eid in finding.evidence_ids_json])}")
                sections.append(f"\n{finding.description}\n")
        
        if retracted:
            sections.append("### ⚫ RETRACTED Findings\n")
            for i, finding in enumerate(retracted, 1):
                sections.append(f"#### {i}. ~~{finding.title}~~")
                sections.append(f"**Status:** Retracted during validation")
                sections.append(f"\n{finding.description}\n")
        
        return "\n".join(sections) if sections else "No findings generated during investigation."
    
    def _format_timeline_section(self, evidence_nodes: List[EvidenceNode]) -> str:
        """Format timeline of key events."""
        # Get nodes with timestamps, sorted by time
        timestamped_nodes = [
            node for node in evidence_nodes 
            if node.first_seen and node.suspicion_score > 0.4
        ]
        timestamped_nodes.sort(key=lambda x: x.first_seen)
        
        if not timestamped_nodes:
            return "No significant timestamped events identified."
        
        lines = []
        for node in timestamped_nodes[:10]:  # Top 10 events
            timestamp = node.first_seen.strftime('%Y-%m-%d %H:%M:%S')
            lines.append(f"- **{timestamp}** - {node.label} ({node.type.value}) - Suspicion: {node.suspicion_score:.1%}")
        
        if len(timestamped_nodes) > 10:
            lines.append(f"\n*... and {len(timestamped_nodes) - 10} additional events*")
        
        return "\n".join(lines)
    
    def _format_assets_section(self, evidence_nodes: List[EvidenceNode]) -> str:
        """Format impacted assets section."""
        # Group evidence by type
        by_type = {}
        for node in evidence_nodes:
            node_type = node.type.value
            if node_type not in by_type:
                by_type[node_type] = []
            by_type[node_type].append(node)
        
        lines = []
        
        # Processes
        if "process" in by_type:
            suspicious_procs = [p for p in by_type["process"] if p.suspicion_score > 0.5]
            lines.append(f"**Processes:** {len(by_type['process'])} total, {len(suspicious_procs)} suspicious")
        
        # Files
        if "file" in by_type:
            suspicious_files = [f for f in by_type["file"] if f.suspicion_score > 0.5]
            lines.append(f"**Files:** {len(by_type['file'])} analyzed, {len(suspicious_files)} suspicious")
        
        # Network connections
        if "network" in by_type:
            external_conns = [n for n in by_type["network"] if not self._is_private_ip(n.properties_json.get("remote_address", ""))]
            lines.append(f"**Network:** {len(by_type['network'])} connections, {len(external_conns)} external")
        
        # Users (extracted from process and log events)
        users = set()
        for node in evidence_nodes:
            props = node.properties_json
            if "user" in props and props["user"]:
                users.add(props["user"])
        
        if users:
            lines.append(f"**Users:** {len(users)} identified ({', '.join(list(users)[:5])}{'...' if len(users) > 5 else ''})")
        
        return "\n".join(lines) if lines else "Asset analysis in progress."
    
    def _format_evidence_summary(self, evidence_nodes: List[EvidenceNode]) -> str:
        """Format evidence summary by type."""
        by_type = {}
        for node in evidence_nodes:
            node_type = node.type.value
            if node_type not in by_type:
                by_type[node_type] = 0
            by_type[node_type] += 1
        
        lines = []
        for node_type, count in sorted(by_type.items()):
            lines.append(f"- **{node_type.title()}:** {count} items")
        
        return "\n".join(lines)
    
    def _format_self_check_summary(self, self_checks: List[SelfCheck]) -> str:
        """Format self-check summary."""
        if not self_checks:
            return "No self-check cycles recorded."
        
        total_issues = sum(len(sc.issues_found_json) for sc in self_checks)
        total_actions = sum(len(sc.actions_taken_json) for sc in self_checks)
        
        lines = [
            f"- **Total Issues Identified:** {total_issues}",
            f"- **Corrective Actions Taken:** {total_actions}",
            f"- **Validation Cycles:** {len(self_checks)}"
        ]
        
        return "\n".join(lines)
    
    def _format_recommendations(self, findings: List[Finding], evidence_nodes: List[EvidenceNode]) -> str:
        """Format recommended next steps."""
        recommendations = []
        
        confirmed_count = len([f for f in findings if f.status == FindingStatus.CONFIRMED])
        high_suspicion_count = len([e for e in evidence_nodes if e.suspicion_score > 0.7])
        
        if confirmed_count > 0:
            recommendations.append("1. **Immediate Response**: Investigate confirmed findings and isolate affected systems")
        
        if high_suspicion_count > 5:
            recommendations.append("2. **Extended Analysis**: High number of suspicious artifacts warrants deeper investigation")
        
        # Category-specific recommendations
        malware_findings = [f for f in findings if "malware" in f.title.lower() or "yara" in f.title.lower()]
        if malware_findings:
            recommendations.append("3. **Malware Analysis**: Submit suspicious binaries for advanced analysis")
        
        network_findings = [f for f in findings if f.category.value == "command_and_control"]
        if network_findings:
            recommendations.append("4. **Network Investigation**: Analyze network traffic and external communications")
        
        persistence_findings = [f for f in findings if f.category.value == "persistence"]
        if persistence_findings:
            recommendations.append("5. **Persistence Removal**: Remove identified persistence mechanisms")
        
        if not recommendations:
            recommendations.append("1. **Monitoring**: Continue monitoring for additional suspicious activity")
            recommendations.append("2. **Baseline**: Establish security baseline based on investigation results")
        
        recommendations.append("6. **Documentation**: Preserve evidence and maintain chain of custody")
        
        return "\n".join(recommendations)
    
    def _is_private_ip(self, ip: str) -> bool:
        """Check if IP is private/internal."""
        if not ip:
            return True
        return (
            ip.startswith("192.168.") or
            ip.startswith("10.") or
            ip.startswith("172.") or
            ip == "127.0.0.1"
        )
    
    async def _write_report_to_file(self, case: Case, content: str):
        """Write report to file system."""
        try:
            # Create output directory if it doesn't exist
            case_output_dir = OUTPUT_DIR / case.id
            case_output_dir.mkdir(exist_ok=True)
            
            # Write report.md
            report_file = case_output_dir / "report.md"
            report_file.write_text(content, encoding='utf-8')
            
            # Also write to case path if it's a directory
            if case.case_path and case.mode.value == "live":
                import os
                if os.path.isdir(case.case_path):
                    case_report_file = os.path.join(case.case_path, "report.md")
                    with open(case_report_file, 'w', encoding='utf-8') as f:
                        f.write(content)
            
        except Exception as e:
            # Don't fail report generation if file write fails
            print(f"Warning: Could not write report to file: {e}")