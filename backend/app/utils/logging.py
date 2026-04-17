"""Logging utilities that integrate with database."""
import logging
from typing import Optional, Dict, Any
from sqlmodel import Session
from app.models.log_entry import LogEntry, LogLevel
from app.utils.ids import generate_uuid

logger = logging.getLogger(__name__)

class DatabaseLogHandler:
    """Handles logging to both standard logger and database."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def log(
        self,
        case_id: str,
        message: str,
        level: LogLevel = LogLevel.INFO,
        context: Optional[Dict[str, Any]] = None
    ):
        """Log message to both logger and database."""
        # Log to standard logger
        if level == LogLevel.ERROR:
            logger.error(f"Case {case_id}: {message}")
        elif level == LogLevel.WARNING:
            logger.warning(f"Case {case_id}: {message}")
        else:
            logger.info(f"Case {case_id}: {message}")
        
        # Log to database
        log_entry = LogEntry(
            id=generate_uuid(),
            case_id=case_id,
            level=level,
            message=message,
            context_json=context or {}
        )
        
        self.session.add(log_entry)
        self.session.commit()
    
    def info(self, case_id: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log info message."""
        self.log(case_id, message, LogLevel.INFO, context)
    
    def warning(self, case_id: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log warning message."""
        self.log(case_id, message, LogLevel.WARNING, context)
    
    def error(self, case_id: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log error message."""
        self.log(case_id, message, LogLevel.ERROR, context)