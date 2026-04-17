"""Initialize demo case definitions."""
from sqlmodel import Session
from app.database import engine
from app.models import DemoCaseDefinition

async def init_demo_cases():
    """Initialize demo case definitions."""
    with Session(engine) as session:
        # Check if demo cases already exist
        existing = session.get(DemoCaseDefinition, "demo-ransomware")
        if existing:
            return  # Already initialized
        
        # Create demo cases
        demo_cases = [
            DemoCaseDefinition(
                id="demo-ransomware",
                name="Ransomware on Workstation",
                description="Simulated ransomware attack on a Windows workstation with file encryption, persistence mechanisms, and network communication to C2 servers.",
                mock_data_path="demo-ransomware",
                enabled=True
            ),
            DemoCaseDefinition(
                id="demo-lateral-movement",
                name="Lateral Movement Investigation", 
                description="Multi-host compromise scenario showing attacker movement from initial access through domain escalation with credential theft and remote execution.",
                mock_data_path="demo-lateral-movement",
                enabled=True
            ),
            DemoCaseDefinition(
                id="demo-insider-threat",
                name="Insider Threat Data Exfiltration",
                description="Malicious insider scenario with unusual file access patterns, data staging, and suspicious network transfers during off-hours.",
                mock_data_path="demo-insider-threat",
                enabled=True
            )
        ]
        
        for demo_case in demo_cases:
            session.add(demo_case)
        
        session.commit()
        print(f"Initialized {len(demo_cases)} demo cases")