"""WebSocket broadcast service for real-time updates."""
import json
from typing import Dict, Set, List
from fastapi import WebSocket

class WebSocketManager:
    """Manages WebSocket connections and broadcasts."""
    
    def __init__(self):
        # Map case_id -> set of websockets
        self.case_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, case_id: str):
        """Connect a websocket to a case."""
        await websocket.accept()
        
        if case_id not in self.case_connections:
            self.case_connections[case_id] = set()
        
        self.case_connections[case_id].add(websocket)
        
        # Send welcome message
        await self.send_to_case(case_id, {
            "type": "connected",
            "message": "Connected to case updates"
        })
    
    def disconnect(self, websocket: WebSocket, case_id: str):
        """Disconnect a websocket from a case."""
        if case_id in self.case_connections:
            self.case_connections[case_id].discard(websocket)
            
            # Clean up empty sets
            if not self.case_connections[case_id]:
                del self.case_connections[case_id]
    
    async def send_to_case(self, case_id: str, data: dict):
        """Send message to all websockets connected to a case."""
        if case_id not in self.case_connections:
            return
        
        message = json.dumps(data)
        disconnected = []
        
        for websocket in self.case_connections[case_id]:
            try:
                await websocket.send_text(message)
            except:
                # WebSocket is disconnected
                disconnected.append(websocket)
        
        # Clean up disconnected websockets
        for websocket in disconnected:
            self.case_connections[case_id].discard(websocket)
    
    async def broadcast_case_update(self, case_id: str, update_type: str, data: dict = None):
        """Broadcast a case update."""
        message = {
            "type": "case_update",
            "update_type": update_type,
            "case_id": case_id,
            "data": data or {}
        }
        await self.send_to_case(case_id, message)
    
    async def broadcast_finding_added(self, case_id: str, finding_data: dict):
        """Broadcast new finding."""
        message = {
            "type": "finding_added", 
            "case_id": case_id,
            "finding": finding_data
        }
        await self.send_to_case(case_id, message)
    
    async def broadcast_tool_run_completed(self, case_id: str, tool_run_data: dict):
        """Broadcast completed tool run."""
        message = {
            "type": "tool_run_completed",
            "case_id": case_id,
            "tool_run": tool_run_data
        }
        await self.send_to_case(case_id, message)
    
    async def broadcast_phase_change(self, case_id: str, phase_name: str, status: str):
        """Broadcast phase status change."""
        message = {
            "type": "phase_change",
            "case_id": case_id,
            "phase": phase_name,
            "status": status
        }
        await self.send_to_case(case_id, message)

# Global instance
websocket_manager = WebSocketManager()