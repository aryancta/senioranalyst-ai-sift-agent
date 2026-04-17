"""Demo case Pydantic schemas."""
from typing import List, Optional
from pydantic import BaseModel

class DemoCaseResponse(BaseModel):
    id: str
    name: str
    description: str

class DemoCaseListResponse(BaseModel):
    demo_cases: List[DemoCaseResponse]

class DemoCaseRunRequest(BaseModel):
    name_override: Optional[str] = None

class DemoCaseRunResponse(BaseModel):
    case_id: str
    status: str