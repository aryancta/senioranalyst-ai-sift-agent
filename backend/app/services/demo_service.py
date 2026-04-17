"""Demo service for running mock investigations."""
from typing import Optional
from sqlmodel import Session, select
from app.models import DemoCaseDefinition, Case
from app.models.case import CaseMode
from app.schemas.case import CaseCreateRequest
from app.services.case_service import CaseService
from app.utils.logging import DatabaseLogHandler

class DemoService:
    """Service for demo case operations."""
    
    def __init__(self, session: Session):
        self.session = session
        self.logger = DatabaseLogHandler(session)
    
    async def run_demo_case(self, demo_id: str, name_override: Optional[str] = None) -> str:
        """Run a demo case using mock data."""
        # Get demo case definition
        demo_case = self.session.get(DemoCaseDefinition, demo_id)
        if not demo_case:
            raise ValueError(f"Demo case '{demo_id}' not found")
        
        if not demo_case.enabled:
            raise ValueError(f"Demo case '{demo_id}' is disabled")
        
        # Create case request
        case_name = name_override or f"Demo: {demo_case.name}"
        
        request = CaseCreateRequest(
            name=case_name,
            case_path=demo_case.mock_data_path,
            mode=CaseMode.DEMO,
            auto_start=True
        )
        
        # Create and start case
        case_service = CaseService(self.session)
        case = await case_service.create_case(request)
        await case_service.start_investigation(case.id)
        
        self.logger.info(case.id, f"Started demo case '{demo_id}': {demo_case.name}")
        
        return case.id