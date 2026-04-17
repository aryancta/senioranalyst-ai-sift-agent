"""Case and Investigation Phase models."""
from datetime import datetime
from typing import Optional, List
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship

class CaseStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    ERROR = "error"

class CaseMode(str, Enum):
    LIVE = "live"
    DEMO = "demo"

class HostRole(str, Enum):
    WORKSTATION = "workstation"
    SERVER = "server"
    DOMAIN_CONTROLLER = "domain_controller"
    OTHER = "other"

class InvestigationPhaseName(str, Enum):
    TRIAGE = "triage"
    SCOPING = "scoping"
    DEEP_ANALYSIS = "deep_analysis"
    SYNTHESIS = "synthesis"
    REPORTING = "reporting"

class PhaseStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ERROR = "error"

class Case(SQLModel, table=True):
    """Main case model."""
    id: str = Field(primary_key=True)
    name: str = Field(index=True)
    mode: CaseMode
    status: CaseStatus = Field(default=CaseStatus.PENDING)
    case_path: str
    host_role: HostRole = Field(default=HostRole.WORKSTATION)
    time_start: Optional[datetime] = None
    time_end: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    current_phase: InvestigationPhaseName = Field(default=InvestigationPhaseName.TRIAGE)
    error_message: Optional[str] = None

    # Relationships
    phases: List["InvestigationPhase"] = Relationship(back_populates="case")
    findings: List["Finding"] = Relationship(back_populates="case")
    evidence_nodes: List["EvidenceNode"] = Relationship(back_populates="case")
    evidence_edges: List["EvidenceEdge"] = Relationship(back_populates="case")
    tool_runs: List["ToolRun"] = Relationship(back_populates="case")
    self_checks: List["SelfCheck"] = Relationship(back_populates="case")
    log_entries: List["LogEntry"] = Relationship(back_populates="case")
    report: Optional["Report"] = Relationship(back_populates="case")

class InvestigationPhase(SQLModel, table=True):
    """Investigation phase tracking."""
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True)
    name: InvestigationPhaseName
    status: PhaseStatus = Field(default=PhaseStatus.PENDING)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    summary: Optional[str] = None

    # Relationships
    case: Case = Relationship(back_populates="phases")
    tool_runs: List["ToolRun"] = Relationship(back_populates="phase")
    findings: List["Finding"] = Relationship(back_populates="phase")