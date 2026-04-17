"""Report model for generated investigation reports."""
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

class Report(SQLModel, table=True):
    """Generated investigation report."""
    id: str = Field(primary_key=True)
    case_id: str = Field(foreign_key="case.id", index=True, unique=True)
    content_markdown: str  # Full report content in Markdown
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    case: "Case" = Relationship(back_populates="report")