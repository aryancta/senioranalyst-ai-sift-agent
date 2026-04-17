"""FastAPI main application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import FRONTEND_URL, DEBUG
from app.database import create_db_and_tables
from app.routers import (
    health_router,
    cases_router,
    findings_router,
    evidence_router,
    tool_runs_router,
    report_router,
    logs_router,
    demo_cases_router,
    ws_router
)

# Create FastAPI app
app = FastAPI(
    title="SeniorAnalyst-AI Backend",
    description="Guardrailed autonomous IR agent API",
    version="1.0.0",
    debug=DEBUG
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(cases_router)
app.include_router(findings_router)
app.include_router(evidence_router)
app.include_router(tool_runs_router)
app.include_router(report_router)
app.include_router(logs_router)
app.include_router(demo_cases_router)
app.include_router(ws_router)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    create_db_and_tables()
    
    # Initialize demo cases
    from app.scripts.init_demo_data import init_demo_cases
    await init_demo_cases()

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "SeniorAnalyst-AI Backend API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)