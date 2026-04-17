"""Case service for business logic."""
import asyncio
from datetime import datetime
from sqlmodel import Session
from app.models import Case, InvestigationPhase
from app.models.case import CaseStatus, InvestigationPhaseName, PhaseStatus
from app.schemas.case import CaseCreateRequest
from app.utils.ids import generate_uuid
from app.utils.time import parse_iso_datetime
from app.utils.logging import DatabaseLogHandler

class CaseService:
    """Service for case management operations."""
    
    def __init__(self, session: Session):
        self.session = session
        self.logger = DatabaseLogHandler(session)
    
    async def create_case(self, request: CaseCreateRequest) -> Case:
        """Create a new case."""
        case_id = generate_uuid()
        
        # Parse time range if provided
        time_start = None
        time_end = None
        if request.time_range:
            time_start = parse_iso_datetime(request.time_range.get("start"))
            time_end = parse_iso_datetime(request.time_range.get("end"))
        
        # Create case
        case = Case(
            id=case_id,
            name=request.name,
            mode=request.mode,
            case_path=request.case_path,
            host_role=request.host_role,
            time_start=time_start,
            time_end=time_end,
            status=CaseStatus.PENDING
        )
        
        self.session.add(case)
        
        # Create investigation phases
        phase_names = [
            InvestigationPhaseName.TRIAGE,
            InvestigationPhaseName.SCOPING,
            InvestigationPhaseName.DEEP_ANALYSIS,
            InvestigationPhaseName.SYNTHESIS,
            InvestigationPhaseName.REPORTING
        ]
        
        for phase_name in phase_names:
            phase = InvestigationPhase(
                id=generate_uuid(),
                case_id=case_id,
                name=phase_name,
                status=PhaseStatus.PENDING
            )
            self.session.add(phase)
        
        self.session.commit()
        self.session.refresh(case)
        
        self.logger.info(case_id, f"Created case '{request.name}' in {request.mode.value} mode")
        
        return case
    
    async def start_investigation(self, case_id: str):
        """Start the autonomous investigation for a case."""
        case = self.session.get(Case, case_id)
        if not case:
            raise ValueError(f"Case {case_id} not found")
        
        if case.status == CaseStatus.RUNNING:
            self.logger.warning(case_id, "Investigation already running")
            return
        
        # Update case status
        case.status = CaseStatus.RUNNING
        case.updated_at = datetime.utcnow()
        self.session.commit()
        
        self.logger.info(case_id, "Starting autonomous investigation")
        
        # Start background task for agent runner
        asyncio.create_task(self._run_agent_background(case_id))
    
    async def _run_agent_background(self, case_id: str):
        """Run the agent in background (placeholder for now)."""
        try:
            # Import here to avoid circular dependency
            from app.agent.agent_runner import AgentRunner
            
            runner = AgentRunner(self.session)
            await runner.run_case(case_id)
            
        except Exception as e:
            self.logger.error(case_id, f"Agent runner failed: {str(e)}")
            
            # Update case status to error
            case = self.session.get(Case, case_id)
            if case:
                case.status = CaseStatus.ERROR
                case.error_message = str(e)
                case.updated_at = datetime.utcnow()
                self.session.commit()