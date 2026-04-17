"""Time parsing and formatting utilities."""
from datetime import datetime
from typing import Optional

def parse_iso_datetime(iso_string: Optional[str]) -> Optional[datetime]:
    """Parse ISO datetime string."""
    if not iso_string:
        return None
    try:
        return datetime.fromisoformat(iso_string.replace('Z', '+00:00'))
    except ValueError:
        return None

def format_datetime(dt: Optional[datetime]) -> Optional[str]:
    """Format datetime as ISO string."""
    if not dt:
        return None
    return dt.isoformat()