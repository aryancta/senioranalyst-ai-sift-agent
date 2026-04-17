"""Log entry Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel

class LogEntryResponse(BaseModel):
    id: str
    case_id: str
    timestamp: datetime
    level: str
    message: str
    context: Optional[Dict[str, Any]]

class LogListResponse(BaseModel):
    logs: List[LogEntryResponse]