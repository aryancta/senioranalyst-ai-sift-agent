"""Demo cases router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models import DemoCaseDefinition
from app.schemas.demo_case import DemoCaseResponse, DemoCaseListResponse, DemoCaseRunRequest, DemoCaseRunResponse
from app.services.demo_service import DemoService

router = APIRouter(prefix="/api/demo-cases", tags=["demo_cases"])

@router.get("", response_model=DemoCaseListResponse)
async def list_demo_cases(
    session: Session = Depends(get_session)
):
    """List available demo cases."""
    query = select(DemoCaseDefinition).where(DemoCaseDefinition.enabled == True)
    demo_cases = session.exec(query).all()
    
    demo_responses = [
        DemoCaseResponse(
            id=demo.id,
            name=demo.name,
            description=demo.description
        )
        for demo in demo_cases
    ]
    
    return DemoCaseListResponse(demo_cases=demo_responses)

@router.post("/{demo_id}/run", response_model=DemoCaseRunResponse)
async def run_demo_case(
    demo_id: str,
    request: DemoCaseRunRequest,
    session: Session = Depends(get_session)
):
    """Start a demo case run using mock data."""
    demo_service = DemoService(session)
    case_id = await demo_service.run_demo_case(demo_id, request.name_override)
    
    return DemoCaseRunResponse(
        case_id=case_id,
        status="running"
    )