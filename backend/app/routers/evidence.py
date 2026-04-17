"""Evidence graph router."""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from app.database import get_session
from app.models import EvidenceNode, EvidenceEdge
from app.schemas.evidence import EvidenceGraphResponse, EvidenceNodeResponse, EvidenceEdgeResponse
from app.utils.time import parse_iso_datetime

router = APIRouter(prefix="/api/cases/{case_id}/evidence-graph", tags=["evidence"])

@router.get("", response_model=EvidenceGraphResponse)
async def get_evidence_graph(
    case_id: str,
    type: Optional[List[str]] = Query(None),
    time_start: Optional[str] = Query(None),
    time_end: Optional[str] = Query(None),
    session: Session = Depends(get_session)
):
    """Get evidence graph for a case."""
    # Query nodes
    nodes_query = select(EvidenceNode).where(EvidenceNode.case_id == case_id)
    
    if type:
        nodes_query = nodes_query.where(EvidenceNode.type.in_(type))
    
    if time_start:
        start_dt = parse_iso_datetime(time_start)
        if start_dt:
            nodes_query = nodes_query.where(EvidenceNode.first_seen >= start_dt)
    
    if time_end:
        end_dt = parse_iso_datetime(time_end)
        if end_dt:
            nodes_query = nodes_query.where(EvidenceNode.last_seen <= end_dt)
    
    nodes = session.exec(nodes_query).all()
    
    # Query edges
    edges_query = select(EvidenceEdge).where(EvidenceEdge.case_id == case_id)
    edges = session.exec(edges_query).all()
    
    # Build responses
    node_responses = [
        EvidenceNodeResponse(
            id=node.id,
            case_id=node.case_id,
            type=node.type.value,
            label=node.label,
            properties=node.properties_json,
            first_seen=node.first_seen,
            last_seen=node.last_seen,
            suspicion_score=node.suspicion_score
        )
        for node in nodes
    ]
    
    edge_responses = [
        EvidenceEdgeResponse(
            id=edge.id,
            case_id=edge.case_id,
            source_id=edge.source_id,
            target_id=edge.target_id,
            relation=edge.relation.value,
            properties=edge.properties_json,
            tool_run_id=edge.tool_run_id
        )
        for edge in edges
    ]
    
    return EvidenceGraphResponse(
        nodes=node_responses,
        edges=edge_responses
    )