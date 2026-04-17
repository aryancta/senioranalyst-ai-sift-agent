"""Self-check routines for agent consistency validation."""
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlmodel import Session, select
from app.models import SelfCheck, Finding, EvidenceNode, ToolRun
from app.models.finding import FindingStatus
from app.utils.ids import generate_uuid
from app.utils.logging import DatabaseLogHandler

class SelfCheckRoutines:
    """Implements self-correction and consistency checking."""
    
    def __init__(self, session: Session, case_id: str):
        self.session = session
        self.case_id = case_id
        self.logger = DatabaseLogHandler(session)
    
    async def run_consistency_checks(self, phase_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Run comprehensive consistency checks."""
        self.logger.info(self.case_id, "Starting self-check consistency validation")
        
        issues_found = []
        actions_taken = []
        
        # Check 1: Validate finding confidence against evidence
        finding_issues, finding_actions = await self._check_finding_confidence()
        issues_found.extend(finding_issues)
        actions_taken.extend(finding_actions)
        
        # Check 2: Cross-validate timeline consistency
        timeline_issues, timeline_actions = await self._check_timeline_consistency()
        issues_found.extend(timeline_issues)
        actions_taken.extend(timeline_actions)
        
        # Check 3: Validate process-file relationships
        relationship_issues, relationship_actions = await self._check_evidence_relationships()
        issues_found.extend(relationship_issues)
        actions_taken.extend(relationship_actions)
        
        # Check 4: Detect contradictory evidence
        contradiction_issues, contradiction_actions = await self._check_contradictions()
        issues_found.extend(contradiction_issues)
        actions_taken.extend(contradiction_actions)
        
        # Record self-check results
        self_check = SelfCheck(
            id=generate_uuid(),
            case_id=self.case_id,
            phase_id=phase_id,
            summary=f"Found {len(issues_found)} issues, took {len(actions_taken)} corrective actions",
            issues_found_json=issues_found,
            actions_taken_json=actions_taken
        )
        
        self.session.add(self_check)
        self.session.commit()
        
        if issues_found:
            self.logger.warning(
                self.case_id, 
                f"Self-check found {len(issues_found)} consistency issues",
                {"issues": len(issues_found), "actions": len(actions_taken)}
            )
        else:
            self.logger.info(self.case_id, "Self-check completed with no issues found")
        
        return issues_found
    
    async def _check_finding_confidence(self) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Check if finding confidence scores match supporting evidence."""
        issues = []
        actions = []
        
        # Get all findings for this case
        findings_query = select(Finding).where(Finding.case_id == self.case_id)
        findings = self.session.exec(findings_query).all()
        
        for finding in findings:
            evidence_ids = finding.evidence_ids_json
            
            if not evidence_ids:
                # Finding has no supporting evidence
                issues.append({
                    "type": "missing_evidence",
                    "finding_id": finding.id,
                    "description": f"Finding '{finding.title}' has no supporting evidence",
                    "confidence_before": finding.confidence
                })
                
                # Lower confidence for unsupported findings
                finding.confidence = max(finding.confidence * 0.5, 0.1)
                actions.append({
                    "type": "confidence_downgrade",
                    "finding_id": finding.id,
                    "confidence_after": finding.confidence,
                    "reason": "No supporting evidence"
                })
                continue
            
            # Get evidence nodes
            evidence_nodes = []
            for eid in evidence_ids:
                node = self.session.get(EvidenceNode, eid)
                if node:
                    evidence_nodes.append(node)
            
            if evidence_nodes:
                # Calculate average suspicion score of supporting evidence
                avg_suspicion = sum(node.suspicion_score for node in evidence_nodes) / len(evidence_nodes)
                
                # Check if finding confidence is much higher than evidence suggests
                if finding.confidence > avg_suspicion + 0.3:
                    issues.append({
                        "type": "overconfident_finding",
                        "finding_id": finding.id,
                        "description": f"Finding confidence ({finding.confidence:.2f}) exceeds evidence suspicion ({avg_suspicion:.2f})",
                        "confidence_before": finding.confidence,
                        "evidence_suspicion": avg_suspicion
                    })
                    
                    # Adjust confidence to be more aligned with evidence
                    new_confidence = min(finding.confidence, avg_suspicion + 0.2)
                    finding.confidence = new_confidence
                    
                    actions.append({
                        "type": "confidence_adjustment",
                        "finding_id": finding.id,
                        "confidence_after": new_confidence,
                        "reason": "Aligned with evidence suspicion scores"
                    })
        
        self.session.commit()
        return issues, actions
    
    async def _check_timeline_consistency(self) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Check for timeline inconsistencies."""
        issues = []
        actions = []
        
        # Get all evidence nodes with timestamps
        nodes_query = select(EvidenceNode).where(
            EvidenceNode.case_id == self.case_id,
            EvidenceNode.first_seen.isnot(None)
        )
        nodes = self.session.exec(nodes_query).all()
        
        # Group by approximate time windows (1 hour)
        time_groups = {}
        for node in nodes:
            if node.first_seen:
                # Round to nearest hour for grouping
                hour_key = node.first_seen.replace(minute=0, second=0, microsecond=0)
                if hour_key not in time_groups:
                    time_groups[hour_key] = []
                time_groups[hour_key].append(node)
        
        # Look for groups with many high-suspicion items (possible coordinated activity)
        for timestamp, group_nodes in time_groups.items():
            high_suspicion_nodes = [n for n in group_nodes if n.suspicion_score > 0.6]
            
            if len(high_suspicion_nodes) >= 3:
                issues.append({
                    "type": "coordinated_activity",
                    "timestamp": timestamp.isoformat(),
                    "description": f"Multiple high-suspicion activities at {timestamp}: {len(high_suspicion_nodes)} items",
                    "node_count": len(high_suspicion_nodes),
                    "evidence_ids": [n.id for n in high_suspicion_nodes]
                })
                
                # This is actually valuable information, not something to "fix"
                actions.append({
                    "type": "highlight_pattern",
                    "description": f"Flagged coordinated activity pattern at {timestamp}",
                    "evidence_count": len(high_suspicion_nodes)
                })
        
        return issues, actions
    
    async def _check_evidence_relationships(self) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Check for missing or incorrect evidence relationships."""
        issues = []
        actions = []
        
        # Get process and file nodes to check for expected relationships
        process_nodes = self.session.exec(
            select(EvidenceNode).where(
                EvidenceNode.case_id == self.case_id,
                EvidenceNode.type == "process"
            )
        ).all()
        
        file_nodes = self.session.exec(
            select(EvidenceNode).where(
                EvidenceNode.case_id == self.case_id,
                EvidenceNode.type == "file"
            )
        ).all()
        
        # Check for processes that should have corresponding executable files
        for proc in process_nodes:
            proc_path = proc.properties_json.get("path", "")
            if proc_path:
                # Look for corresponding file node
                corresponding_file = None
                for file_node in file_nodes:
                    if file_node.properties_json.get("path") == proc_path:
                        corresponding_file = file_node
                        break
                
                if not corresponding_file and proc.suspicion_score > 0.5:
                    issues.append({
                        "type": "missing_file_evidence",
                        "process_id": proc.id,
                        "description": f"Suspicious process {proc.label} has no corresponding file evidence",
                        "process_path": proc_path
                    })
                    
                    # This suggests we might need to re-run file analysis
                    actions.append({
                        "type": "suggest_reanalysis",
                        "target": "file_timeline",
                        "reason": f"Missing file evidence for process {proc.label}"
                    })
        
        return issues, actions
    
    async def _check_contradictions(self) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Check for contradictory evidence or findings."""
        issues = []
        actions = []
        
        # Get all findings
        findings_query = select(Finding).where(Finding.case_id == self.case_id)
        findings = self.session.exec(findings_query).all()
        
        # Group findings by category to check for contradictions
        findings_by_category = {}
        for finding in findings:
            category = finding.category.value
            if category not in findings_by_category:
                findings_by_category[category] = []
            findings_by_category[category].append(finding)
        
        # Check for findings with very different confidence levels in same category
        for category, category_findings in findings_by_category.items():
            if len(category_findings) > 1:
                confidences = [f.confidence for f in category_findings]
                min_conf = min(confidences)
                max_conf = max(confidences)
                
                # If there's a large confidence gap, investigate
                if max_conf - min_conf > 0.5:
                    issues.append({
                        "type": "confidence_disparity",
                        "category": category,
                        "description": f"Large confidence disparity in {category} findings: {min_conf:.2f} to {max_conf:.2f}",
                        "min_confidence": min_conf,
                        "max_confidence": max_conf,
                        "finding_count": len(category_findings)
                    })
                    
                    # Lower confidence of the highest-confidence finding slightly
                    highest_conf_finding = max(category_findings, key=lambda f: f.confidence)
                    if highest_conf_finding.confidence > 0.8:
                        highest_conf_finding.confidence *= 0.9
                        
                        actions.append({
                            "type": "conservative_adjustment",
                            "finding_id": highest_conf_finding.id,
                            "confidence_after": highest_conf_finding.confidence,
                            "reason": "Conservative adjustment due to category confidence disparity"
                        })
        
        self.session.commit()
        return issues, actions
    
    async def retract_finding(self, finding_id: str, reason: str):
        """Retract a finding due to contradictory evidence."""
        finding = self.session.get(Finding, finding_id)
        if finding and finding.case_id == self.case_id:
            finding.status = FindingStatus.RETRACTED
            finding.description += f"\n\n[RETRACTED: {reason}]"
            finding.updated_at = datetime.utcnow()
            
            self.session.commit()
            
            self.logger.warning(
                self.case_id,
                f"Retracted finding: {finding.title}",
                {"finding_id": finding_id, "reason": reason}
            )