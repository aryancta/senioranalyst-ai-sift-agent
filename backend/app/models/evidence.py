"""Evidence graph models - nodes and edges."""
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship, JSON, Column

class EvidenceNodeType(str, Enum):
    PROCESS = "process"
    FILE = "file"
    REGISTRY = "registry"
    LOG_EVENT = "log_event"
    NETWORK = "network"
    USER = "user"
    OTHER = "other"

class EvidenceRelation(str, Enum):
    SPAWNED = "spawned"
    MODIFIED = "modified"
    CONNECTED_TO = "connected_to"
    LOGGED_AS = "logged_as"
    DERIVED_FROM = "derived_from"
    RELATED = "related"

class EvidenceNode(SQLModel, table=True):
    """Node in the evidence graph."""
    id: str = Field(primary_key=True)  # Also used as graph node ID
    case_id: str = Field(foreign_key="case.id", index=True)
    type: EvidenceNodeType = Field(index=True)
    label: str = Field(index=True)  # Short human-readable label
    properties_json: Dict[str, Any] = Field(sa_column=Column(JSON))
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    suspicion_score: float = Field(default=0.0, ge=0.0, le=1.0)
    tool_run_id: Optional[str] = Field(foreign_key="toolrun.id", default=None)

    # Relationships
    case: "Case" = Relationship(back_populates="evidence_nodes")
    tool_run: Optional["ToolRun"] = Relationship(back_populates="evidence_nodes")
    
    # Edges where this is source or target
    outgoing_edges: list["EvidenceEdge"] = Relationship(
        back_populates="source_node", 
        sa_relationship_kwargs={"foreign_keys": "EvidenceEdge.source_id"}
    )
    incoming_edges: list["EvidenceEdge"] = Relationship(
        back_populates="target_node",
        sa_relationship_kwargs={"foreign_keys": "EvidenceEdge.target_id"}
    )

class EvidenceEdge(SQLModel, table=True):
    """Edge in the evidence graph.""" 
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True)
    source_id: str = Field(foreign_key="evidencenode.id", index=True)
    target_id: str = Field(foreign_key="evidencenode.id", index=True)
    relation: EvidenceRelation = Field(index=True)
    properties_json: Dict[str, Any] = Field(sa_column=Column(JSON), default_factory=dict)
    tool_run_id: Optional[str] = Field(foreign_key="toolrun.id", default=None)

    # Relationships
    case: "Case" = Relationship(back_populates="evidence_edges")
    tool_run: Optional["ToolRun"] = Relationship(back_populates="evidence_edges")
    source_node: EvidenceNode = Relationship(
        back_populates="outgoing_edges",
        sa_relationship_kwargs={"foreign_keys": "EvidenceEdge.source_id"}
    )
    target_node: EvidenceNode = Relationship(
        back_populates="incoming_edges", 
        sa_relationship_kwargs={"foreign_keys": "EvidenceEdge.target_id"}
    )