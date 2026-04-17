"""API routers for SeniorAnalyst-AI."""
from .health import router as health_router
from .cases import router as cases_router
from .findings import router as findings_router
from .evidence import router as evidence_router
from .tool_runs import router as tool_runs_router
from .report import router as report_router
from .logs import router as logs_router
from .demo_cases import router as demo_cases_router
from .ws import router as ws_router

__all__ = [
    "health_router",
    "cases_router", 
    "findings_router",
    "evidence_router",
    "tool_runs_router",
    "report_router",
    "logs_router",
    "demo_cases_router",
    "ws_router",
]