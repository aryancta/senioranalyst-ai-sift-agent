"""Report Pydantic schemas."""
from datetime import datetime
from pydantic import BaseModel

class ReportResponse(BaseModel):
    case_id: str
    content_markdown: str
    generated_at: datetime