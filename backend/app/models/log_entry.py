"""Log entry model for agent activity logging."""
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship, JSON, Column

class LogLevel(str, Enum):
    INFO = "info"
    WARNING = "warning" 
    ERROR = "error"

class LogEntry(SQLModel, table=True):
    """Agent activity log entry."""
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)
    level: LogLevel = Field(default=LogLevel.INFO, index=True)
    message: str
    context_json: Optional[Dict[str, Any]] = Field(sa_column=Column(JSON), default=None)

    # Relationships
    case: "Case" = Relationship(back_populates="log_entries")