"""Main agent runner for autonomous investigation execution."""
import asyncio
from datetime import datetime
from sqlmodel import Session
from app.models import Case
from app.models.case import CaseStatus, InvestigationPhaseName
from app.agent.state_machine import InvestigationStateMachine
from app.mcp.client import MCPClient
from app.utils.logging import DatabaseLogHandler
from app.services.ws_broadcast import websocket_manager

class AgentRunner:
    """Main autonomous agent runner."""
    
    def __init__(self, session: Session):
        self.session = session
        self.state_machine = InvestigationStateMachine()
        self.mcp_client = MCPClient()
    
    async def run_case(self, case_id: str):
        """Run autonomous investigation for a case."""
        case = self.session.get(Case, case_id)
        if not case:
            raise ValueError(f"Case {case_id} not found")
        
        logger = DatabaseLogHandler(self.session)
        
        try:
            logger.info(case_id, "Starting autonomous investigation")
            
            # Update case status
            case.status = CaseStatus.RUNNING
            case.updated_at = datetime.utcnow()
            self.session.commit()
            
            # Broadcast case update
            await websocket_manager.broadcast_case_update(
                case_id, 
                "status_change", 
                {"status": CaseStatus.RUNNING.value}
            )
            
            # Execute investigation phases in order
            current_phase = case.current_phase
            
            while True:
                logger.info(case_id, f"Executing phase: {current_phase.value}")
                
                # Execute current phase
                success = await self.state_machine.execute_phase(
                    case, 
                    current_phase, 
                    self.session, 
                    self.mcp_client, 
                    logger
                )
                
                if not success:
                    logger.error(case_id, f"Phase {current_phase.value} failed")
                    case.status = CaseStatus.ERROR
                    case.error_message = f"Phase {current_phase.value} execution failed"
                    break
                
                # Check if this is the final phase
                if self.state_machine.is_final_phase(current_phase):
                    logger.info(case_id, "Investigation completed successfully")
                    case.status = CaseStatus.COMPLETED
                    case.error_message = None
                    break
                
                # Move to next phase
                next_phase = self.state_machine.get_next_phase(current_phase)
                if not next_phase:
                    logger.info(case_id, "No more phases to execute")
                    case.status = CaseStatus.COMPLETED
                    break
                
                current_phase = next_phase
                case.current_phase = current_phase
                
                # Add small delay between phases
                await asyncio.sleep(1)
            
            # Update final case state
            case.updated_at = datetime.utcnow()
            self.session.commit()
            
            # Broadcast final status
            await websocket_manager.broadcast_case_update(
                case_id,
                "investigation_completed",
                {
                    "status": case.status.value,
                    "final_phase": current_phase.value
                }
            )
            
            logger.info(case_id, f"Investigation finished with status: {case.status.value}")
            
        except Exception as e:
            logger.error(case_id, f"Agent runner failed: {str(e)}")
            
            # Update case to error state
            case.status = CaseStatus.ERROR
            case.error_message = str(e)
            case.updated_at = datetime.utcnow()
            self.session.commit()
            
            # Broadcast error
            await websocket_manager.broadcast_case_update(
                case_id,
                "error",
                {"error": str(e)}
            )
            
            raise e