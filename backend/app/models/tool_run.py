"""Tool run model for MCP function calls."""
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship, JSON, Column

class ToolRunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    ERROR = "error"

class ToolRun(SQLModel, table=True):
    """MCP tool/function execution record."""
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True)
    phase_id: Optional[str] = Field(foreign_key="investigationphase.id", index=True, default=None)
    function_name: str = Field(index=True)
    params_json: Dict[str, Any] = Field(sa_column=Column(JSON))
    status: ToolRunStatus = Field(default=ToolRunStatus.PENDING)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    output_summary: Optional[str] = None
    output_path: Optional[str] = None  # Path to stored JSON output file

    # Relationships
    case: "Case" = Relationship(back_populates="tool_runs")
    phase: Optional["InvestigationPhase"] = Relationship(back_populates="tool_runs")
    evidence_nodes: list["EvidenceNode"] = Relationship(back_populates="tool_run")
    evidence_edges: list["EvidenceEdge"] = Relationship(back_populates="tool_run")