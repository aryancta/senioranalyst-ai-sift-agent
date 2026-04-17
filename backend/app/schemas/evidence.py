"""Evidence graph Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel

class EvidenceNodeResponse(BaseModel):
    id: str
    case_id: str
    type: str
    label: str
    properties: Dict[str, Any]
    first_seen: Optional[datetime]
    last_seen: Optional[datetime]
    suspicion_score: float

class EvidenceEdgeResponse(BaseModel):
    id: str
    case_id: str
    source_id: str
    target_id: str
    relation: str
    properties: Dict[str, Any]
    tool_run_id: Optional[str]

class EvidenceGraphResponse(BaseModel):
    nodes: List[EvidenceNodeResponse]
    edges: List[EvidenceEdgeResponse]