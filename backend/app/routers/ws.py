"""WebSocket router for real-time updates."""
import json
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.ws_broadcast import WebSocketManager

router = APIRouter(tags=["websocket"])

# Global WebSocket manager
ws_manager = WebSocketManager()

@router.websocket("/ws/cases/{case_id}")
async def websocket_case_endpoint(websocket: WebSocket, case_id: str):
    """WebSocket endpoint for case updates."""
    await ws_manager.connect(websocket, case_id)
    try:
        while True:
            # Keep connection alive and listen for client messages
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, case_id)

@router.get("/api/ws-token")
async def get_ws_token():
    """Get WebSocket token (simplified for hackathon)."""
    return {"token": "hackathon-token"}