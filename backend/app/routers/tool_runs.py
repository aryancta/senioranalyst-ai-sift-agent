"""Tool runs router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from app.database import get_session
from app.models import ToolRun
from app.schemas.tool_run import ToolRunResponse, ToolRunListResponse

router = APIRouter(prefix="/api/cases/{case_id}/tool-runs", tags=["tool_runs"])

@router.get("", response_model=ToolRunListResponse)
async def list_tool_runs(
    case_id: str,
    function_name: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    session: Session = Depends(get_session)
):
    """List tool runs for a case."""
    query = select(ToolRun).where(ToolRun.case_id == case_id)
    
    if function_name:
        query = query.where(ToolRun.function_name == function_name)
    if status:
        query = query.where(ToolRun.status == status)
    
    query = query.order_by(ToolRun.started_at.desc())
    tool_runs = session.exec(query).all()
    
    tool_run_responses = [
        ToolRunResponse(
            id=run.id,
            case_id=run.case_id,
            function_name=run.function_name,
            params=run.params_json,
            status=run.status.value,
            started_at=run.started_at,
            completed_at=run.completed_at,
            error_message=run.error_message,
            output_summary=run.output_summary
        )
        for run in tool_runs
    ]
    
    return ToolRunListResponse(tool_runs=tool_run_responses)