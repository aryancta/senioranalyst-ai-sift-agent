"""Investigation state machine implementation."""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlmodel import Session
from app.models import Case, InvestigationPhase, ToolRun
from app.models.case import InvestigationPhaseName, PhaseStatus
from app.mcp.client import MCPClient
from app.utils.logging import DatabaseLogHandler
from app.services.ws_broadcast import websocket_manager

class InvestigationState(ABC):
    """Abstract base class for investigation states."""
    
    def __init__(self, name: InvestigationPhaseName, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    async def execute(
        self, 
        case: Case, 
        phase: InvestigationPhase,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute this investigation phase. Returns True if should continue to next phase."""
        pass
    
    @abstractmethod
    def get_required_functions(self) -> List[str]:
        """Get list of MCP functions required for this phase."""
        pass
    
    @abstractmethod
    def should_transition(self, case: Case, session: Session) -> bool:
        """Check if this phase is complete and should transition."""
        pass

class TriageState(InvestigationState):
    """TRIAGE phase - Basic system overview and timeline collection."""
    
    def __init__(self):
        super().__init__(
            InvestigationPhaseName.TRIAGE,
            "Basic system triage and timeline collection"
        )
    
    async def execute(
        self, 
        case: Case, 
        phase: InvestigationPhase,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute triage phase."""
        logger.info(case.id, f"Starting {self.name.value} phase")
        
        # Import here to avoid circular dependency
        from app.agent.evidence_builder import EvidenceBuilder
        evidence_builder = EvidenceBuilder(session, case.id)
        
        # Run core triage functions
        functions_to_run = [
            ("get_system_overview", {}),
            ("extract_mft_timeline", {"max_entries": 1000}),
            ("list_users", {})
        ]
        
        for func_name, params in functions_to_run:
            try:
                logger.info(case.id, f"Running {func_name}")
                
                # Execute MCP function
                result = await mcp_client.call_function(
                    func_name, 
                    params, 
                    case.case_path
                )
                
                # Build evidence from result
                await evidence_builder.build_evidence_from_result(
                    func_name, 
                    result,
                    phase.id
                )
                
                logger.info(case.id, f"Completed {func_name}")
                
            except Exception as e:
                logger.error(case.id, f"Failed to run {func_name}: {str(e)}")
                return False
        
        logger.info(case.id, f"Completed {self.name.value} phase")
        return True
    
    def get_required_functions(self) -> List[str]:
        return ["get_system_overview", "extract_mft_timeline", "list_users"]
    
    def should_transition(self, case: Case, session: Session) -> bool:
        """Check if triage is complete."""
        # Check if we have at least some tool runs for this phase
        from sqlmodel import select
        query = select(ToolRun).where(
            ToolRun.case_id == case.id,
            ToolRun.function_name.in_(self.get_required_functions()),
            ToolRun.status == "success"
        )
        completed_runs = session.exec(query).all()
        return len(completed_runs) >= 2  # At least 2 core functions completed

class ScopingState(InvestigationState):
    """SCOPING phase - User activity, autoruns, and persistence mechanisms."""
    
    def __init__(self):
        super().__init__(
            InvestigationPhaseName.SCOPING,
            "Scope user activity and persistence mechanisms"
        )
    
    async def execute(
        self, 
        case: Case, 
        phase: InvestigationPhase,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute scoping phase."""
        logger.info(case.id, f"Starting {self.name.value} phase")
        
        from app.agent.evidence_builder import EvidenceBuilder
        evidence_builder = EvidenceBuilder(session, case.id)
        
        # Run scoping functions
        functions_to_run = [
            ("list_autoruns", {}),
            ("list_scheduled_tasks", {}),
            ("analyze_prefetch", {}),
            ("parse_amcache", {}),
            ("list_recent_docs", {})
        ]
        
        for func_name, params in functions_to_run:
            try:
                logger.info(case.id, f"Running {func_name}")
                
                result = await mcp_client.call_function(
                    func_name, 
                    params, 
                    case.case_path
                )
                
                await evidence_builder.build_evidence_from_result(
                    func_name, 
                    result,
                    phase.id
                )
                
                logger.info(case.id, f"Completed {func_name}")
                
            except Exception as e:
                logger.error(case.id, f"Failed to run {func_name}: {str(e)}")
        
        logger.info(case.id, f"Completed {self.name.value} phase")
        return True
    
    def get_required_functions(self) -> List[str]:
        return ["list_autoruns", "list_scheduled_tasks", "analyze_prefetch"]
    
    def should_transition(self, case: Case, session: Session) -> bool:
        from sqlmodel import select
        query = select(ToolRun).where(
            ToolRun.case_id == case.id,
            ToolRun.function_name.in_(self.get_required_functions()),
            ToolRun.status == "success"
        )
        completed_runs = session.exec(query).all()
        return len(completed_runs) >= 2

class DeepAnalysisState(InvestigationState):
    """DEEP_ANALYSIS phase - Log analysis and malware triage."""
    
    def __init__(self):
        super().__init__(
            InvestigationPhaseName.DEEP_ANALYSIS,
            "Deep log analysis and malware triage"
        )
    
    async def execute(
        self, 
        case: Case, 
        phase: InvestigationPhase,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute deep analysis phase.""" 
        logger.info(case.id, f"Starting {self.name.value} phase")
        
        from app.agent.evidence_builder import EvidenceBuilder
        evidence_builder = EvidenceBuilder(session, case.id)
        
        # Run deep analysis functions
        functions_to_run = [
            ("parse_windows_event_logs", {
                "log_type": "security",
                "event_ids": [4624, 4625, 4688, 4648, 4672]
            }),
            ("parse_windows_event_logs", {
                "log_type": "system", 
                "event_ids": [7045, 7034, 7040]
            }),
            ("triage_suspicious_binaries", {
                "path": "C:\\Users\\",
                "check_signatures": True,
                "yara_rules": True
            }),
            ("yara_scan_path", {
                "path": "C:\\",
                "recursive": True
            }),
            ("check_known_bad_hashes", {})
        ]
        
        for func_name, params in functions_to_run:
            try:
                logger.info(case.id, f"Running {func_name}")
                
                result = await mcp_client.call_function(
                    func_name, 
                    params, 
                    case.case_path
                )
                
                await evidence_builder.build_evidence_from_result(
                    func_name, 
                    result,
                    phase.id
                )
                
                logger.info(case.id, f"Completed {func_name}")
                
            except Exception as e:
                logger.error(case.id, f"Failed to run {func_name}: {str(e)}")
        
        logger.info(case.id, f"Completed {self.name.value} phase")
        return True
    
    def get_required_functions(self) -> List[str]:
        return ["parse_windows_event_logs", "triage_suspicious_binaries", "yara_scan_path"]
    
    def should_transition(self, case: Case, session: Session) -> bool:
        from sqlmodel import select
        query = select(ToolRun).where(
            ToolRun.case_id == case.id,
            ToolRun.function_name.in_(self.get_required_functions()),
            ToolRun.status == "success"
        )
        completed_runs = session.exec(query).all()
        return len(completed_runs) >= 2

class SynthesisState(InvestigationState):
    """SYNTHESIS phase - Cross-correlation and hypothesis validation."""
    
    def __init__(self):
        super().__init__(
            InvestigationPhaseName.SYNTHESIS,
            "Cross-correlate evidence and validate hypotheses"
        )
    
    async def execute(
        self, 
        case: Case, 
        phase: InvestigationPhase,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute synthesis phase."""
        logger.info(case.id, f"Starting {self.name.value} phase")
        
        # Import here to avoid circular dependency
        from app.agent.finding_builder import FindingBuilder
        from app.agent.self_check import SelfCheckRoutines
        
        finding_builder = FindingBuilder(session, case.id)
        self_check = SelfCheckRoutines(session, case.id)
        
        # Generate findings from collected evidence
        await finding_builder.generate_findings_from_evidence(phase.id)
        
        # Run self-check routines
        await self_check.run_consistency_checks(phase.id)
        
        logger.info(case.id, f"Completed {self.name.value} phase")
        return True
    
    def get_required_functions(self) -> List[str]:
        return []  # Synthesis doesn't require new MCP functions
    
    def should_transition(self, case: Case, session: Session) -> bool:
        # Always transition after synthesis
        return True

class ReportingState(InvestigationState):
    """REPORTING phase - Generate final report."""
    
    def __init__(self):
        super().__init__(
            InvestigationPhaseName.REPORTING,
            "Generate investigation report"
        )
    
    async def execute(
        self, 
        case: Case, 
        phase: InvestigationPhase,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute reporting phase."""
        logger.info(case.id, f"Starting {self.name.value} phase")
        
        from app.agent.report_generator import ReportGenerator
        
        report_generator = ReportGenerator(session, case.id)
        await report_generator.generate_report()
        
        logger.info(case.id, f"Generated final report")
        return True
    
    def get_required_functions(self) -> List[str]:
        return []  # Reporting doesn't require MCP functions
    
    def should_transition(self, case: Case, session: Session) -> bool:
        # Reporting is the final phase
        return False

class InvestigationStateMachine:
    """State machine that orchestrates investigation phases."""
    
    def __init__(self):
        self.states = {
            InvestigationPhaseName.TRIAGE: TriageState(),
            InvestigationPhaseName.SCOPING: ScopingState(), 
            InvestigationPhaseName.DEEP_ANALYSIS: DeepAnalysisState(),
            InvestigationPhaseName.SYNTHESIS: SynthesisState(),
            InvestigationPhaseName.REPORTING: ReportingState()
        }
        
        self.state_order = [
            InvestigationPhaseName.TRIAGE,
            InvestigationPhaseName.SCOPING,
            InvestigationPhaseName.DEEP_ANALYSIS,
            InvestigationPhaseName.SYNTHESIS,
            InvestigationPhaseName.REPORTING
        ]
    
    async def execute_phase(
        self, 
        case: Case, 
        phase_name: InvestigationPhaseName,
        session: Session, 
        mcp_client: MCPClient,
        logger: DatabaseLogHandler
    ) -> bool:
        """Execute a specific investigation phase."""
        if phase_name not in self.states:
            raise ValueError(f"Unknown phase: {phase_name}")
        
        # Get phase record
        from sqlmodel import select
        phase_query = select(InvestigationPhase).where(
            InvestigationPhase.case_id == case.id,
            InvestigationPhase.name == phase_name
        )
        phase = session.exec(phase_query).first()
        
        if not phase:
            raise ValueError(f"Phase {phase_name} not found for case {case.id}")
        
        # Update phase status
        phase.status = PhaseStatus.IN_PROGRESS
        phase.started_at = datetime.utcnow()
        session.commit()
        
        # Broadcast phase change
        await websocket_manager.broadcast_phase_change(
            case.id, 
            phase_name.value, 
            PhaseStatus.IN_PROGRESS.value
        )
        
        try:
            # Execute the state
            state = self.states[phase_name]
            success = await state.execute(case, phase, session, mcp_client, logger)
            
            if success:
                phase.status = PhaseStatus.COMPLETED
                phase.completed_at = datetime.utcnow()
                
                await websocket_manager.broadcast_phase_change(
                    case.id, 
                    phase_name.value, 
                    PhaseStatus.COMPLETED.value
                )
            else:
                phase.status = PhaseStatus.ERROR
                
                await websocket_manager.broadcast_phase_change(
                    case.id, 
                    phase_name.value, 
                    PhaseStatus.ERROR.value
                )
            
            session.commit()
            return success
            
        except Exception as e:
            phase.status = PhaseStatus.ERROR
            session.commit()
            
            await websocket_manager.broadcast_phase_change(
                case.id, 
                phase_name.value, 
                PhaseStatus.ERROR.value
            )
            
            raise e
    
    def get_next_phase(self, current_phase: InvestigationPhaseName) -> Optional[InvestigationPhaseName]:
        """Get the next phase in the investigation."""
        try:
            current_index = self.state_order.index(current_phase)
            if current_index < len(self.state_order) - 1:
                return self.state_order[current_index + 1]
        except ValueError:
            pass
        return None
    
    def is_final_phase(self, phase_name: InvestigationPhaseName) -> bool:
        """Check if this is the final phase."""
        return phase_name == InvestigationPhaseName.REPORTING