"""Self-check model for agent consistency validation."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlmodel import SQLModel, Field, Relationship, JSON, Column

class SelfCheck(SQLModel, table=True):
    """Self-check/consistency validation record."""
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True)
    phase_id: Optional[str] = Field(foreign_key="investigationphase.id", index=True, default=None)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    summary: str
    
    # JSON arrays/objects for issues and actions
    issues_found_json: List[Dict[str, Any]] = Field(sa_column=Column(JSON), default_factory=list)
    actions_taken_json: List[Dict[str, Any]] = Field(sa_column=Column(JSON), default_factory=list)

    # Relationships
    case: "Case" = Relationship(back_populates="self_checks")
    phase: Optional["InvestigationPhase"] = Relationship()