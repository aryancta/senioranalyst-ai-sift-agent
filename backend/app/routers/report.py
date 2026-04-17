"""Report router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models import Report
from app.schemas.report import ReportResponse

router = APIRouter(prefix="/api/cases/{case_id}/report", tags=["report"])

@router.get("", response_model=ReportResponse)
async def get_report(
    case_id: str,
    session: Session = Depends(get_session)
):
    """Get generated report for a case."""
    query = select(Report).where(Report.case_id == case_id)
    report = session.exec(query).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return ReportResponse(
        case_id=report.case_id,
        content_markdown=report.content_markdown,
        generated_at=report.generated_at
    )