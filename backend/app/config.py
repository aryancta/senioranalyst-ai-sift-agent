"""Configuration settings for SeniorAnalyst-AI backend."""
import os
from pathlib import Path

# Database settings
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./senioranalyst.db")
DATABASE_PATH = Path("senioranalyst.db")

# MCP settings
MCP_SERVER_HOST = os.getenv("MCP_SERVER_HOST", "localhost")
MCP_SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "3001"))
USE_MOCK_MCP = os.getenv("USE_MOCK_MCP", "true").lower() == "true"

# Application settings
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# File paths
CASE_DATA_DIR = Path(os.getenv("CASE_DATA_DIR", "./case_data"))
MOCK_DATA_DIR = Path(os.getenv("MOCK_DATA_DIR", "./mock_data"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./outputs"))

# Ensure directories exist
CASE_DATA_DIR.mkdir(exist_ok=True)
MOCK_DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# WebSocket settings
WS_HEARTBEAT_INTERVAL = 30  # seconds

# Agent settings
MAX_TOOL_RUNTIME = 300  # 5 minutes max per tool
MAX_SELF_CHECK_CYCLES = 3
CONFIDENCE_THRESHOLD = 0.7