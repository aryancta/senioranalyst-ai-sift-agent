"""Finding model for investigation results."""
from datetime import datetime
from typing import Optional, List
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship, JSON, Column

class FindingStatus(str, Enum):
    CONFIRMED = "confirmed"
    INFERRED = "inferred"
    RETRACTED = "retracted"

class FindingCategory(str, Enum):
    INITIAL_ACCESS = "initial_access"
    PERSISTENCE = "persistence"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    DEFENSE_EVASION = "defense_evasion"
    CREDENTIAL_ACCESS = "credential_access"
    DISCOVERY = "discovery"
    LATERAL_MOVEMENT = "lateral_movement"
    COLLECTION = "collection"
    COMMAND_AND_CONTROL = "command_and_control"
    EXFILTRATION = "exfiltration"
    IMPACT = "impact"
    OTHER = "other"

class Finding(SQLModel, table=True):
    """Investigation finding/result."""
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True)
    phase_id: Optional[str] = Field(foreign_key="investigationphase.id", index=True, default=None)
    title: str = Field(index=True)
    description: str
    status: FindingStatus = Field(default=FindingStatus.INFERRED, index=True)
    confidence: float = Field(ge=0.0, le=1.0)  # 0-1 confidence score
    category: FindingCategory = Field(default=FindingCategory.OTHER, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # JSON arrays of IDs for supporting evidence and tool runs
    evidence_ids_json: List[str] = Field(sa_column=Column(JSON), default_factory=list)
    tool_run_ids_json: List[str] = Field(sa_column=Column(JSON), default_factory=list)

    # Relationships
    case: "Case" = Relationship(back_populates="findings")
    phase: Optional["InvestigationPhase"] = Relationship(back_populates="findings")