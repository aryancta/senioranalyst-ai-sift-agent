"""Tool run Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel

class ToolRunResponse(BaseModel):
    id: str
    case_id: str
    function_name: str
    params: Dict[str, Any]
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    output_summary: Optional[str]

class ToolRunListResponse(BaseModel):
    tool_runs: List[ToolRunResponse]