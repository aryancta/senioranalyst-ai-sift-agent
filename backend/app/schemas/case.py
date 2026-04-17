"""Case-related Pydantic schemas."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from app.models.case import CaseStatus, CaseMode, HostRole, InvestigationPhaseName, PhaseStatus

# Request schemas
class CaseCreateRequest(BaseModel):
    name: str
    case_path: str
    mode: CaseMode = CaseMode.LIVE
    time_range: Optional[dict] = None  # {"start": ISO datetime, "end": ISO datetime}
    host_role: HostRole = HostRole.WORKSTATION
    auto_start: bool = False

class CaseUpdateRequest(BaseModel):
    name: Optional[str] = None
    status: Optional[CaseStatus] = None
    error_message: Optional[str] = None

# Response schemas
class PhaseResponse(BaseModel):
    name: str
    status: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class CaseStatsResponse(BaseModel):
    findings_total: int
    findings_confirmed: int
    findings_inferred: int
    self_checks: int

class CaseResponse(BaseModel):
    id: str
    name: str
    mode: str
    status: str
    created_at: datetime
    updated_at: datetime
    host_role: str
    time_range: Optional[dict] = None
    current_phase: str
    phases: List[PhaseResponse]
    stats: CaseStatsResponse

class CaseListItemResponse(BaseModel):
    id: str
    name: str
    mode: str
    status: str
    created_at: datetime
    updated_at: datetime
    findings_count: int
    has_report: bool

class CaseListResponse(BaseModel):
    cases: List[CaseListItemResponse]