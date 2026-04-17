"""Initialize database and create tables."""
import asyncio
from app.database import create_db_and_tables
from app.scripts.init_demo_data import init_demo_cases

async def main():
    """Initialize database."""
    print("Creating database tables...")
    create_db_and_tables()
    print("Database tables created.")
    
    print("Initializing demo cases...")
    await init_demo_cases()
    print("Demo cases initialized.")
    
    print("Database initialization complete!")

if __name__ == "__main__":
    asyncio.run(main())