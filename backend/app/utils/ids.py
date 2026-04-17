"""ID generation utilities."""
import uuid

def generate_uuid() -> str:
    """Generate a UUID string."""
    return str(uuid.uuid4())

def generate_short_id() -> str:
    """Generate a shorter ID for display."""
    return str(uuid.uuid4())[:8]