"""Finding-related Pydantic schemas."""
from datetime import datetime
from typing import List
from pydantic import BaseModel

class FindingResponse(BaseModel):
    id: str
    case_id: str
    title: str
    description: str
    status: str
    confidence: float
    category: str
    created_at: datetime
    updated_at: datetime
    evidence_ids: List[str]
    tool_run_ids: List[str]

class FindingListResponse(BaseModel):
    findings: List[FindingResponse]