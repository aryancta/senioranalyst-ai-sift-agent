"""Demo case definition model."""
from sqlmodel import SQLModel, Field

class DemoCaseDefinition(SQLModel, table=True):
    """Demo case definition for mock investigations."""
    id: str = Field(primary_key=True)  # e.g., 'demo-ransomware'
    name: str  # Display name
    description: str  # Short description of scenario
    mock_data_path: str  # Path to directory containing mock MCP outputs
    enabled: bool = Field(default=True)