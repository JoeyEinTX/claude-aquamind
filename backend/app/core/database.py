"""Database connection and initialization"""
import aiosqlite
import os
from pathlib import Path
from typing import AsyncGenerator
from .config import settings


class Database:
    """Database manager for AquaMindAI"""
    
    def __init__(self):
        self.db_path = settings.DATABASE_URL
        self._connection = None
    
    async def initialize(self):
        """Initialize database with schema"""
        # Create database file if it doesn't exist
        db_exists = os.path.exists(self.db_path)
        
        if not db_exists:
            print(f"Creating new database at {self.db_path}")
            
            # Read schema file
            schema_path = Path(__file__).parent.parent / "db" / "schema.sql"
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
            
            # Create and initialize database
            async with aiosqlite.connect(self.db_path) as db:
                await db.executescript(schema_sql)
                await db.commit()
            
            print("Database initialized successfully")
        else:
            print(f"Using existing database at {self.db_path}")
    
    async def get_connection(self) -> aiosqlite.Connection:
        """Get database connection"""
        conn = await aiosqlite.connect(self.db_path)
        conn.row_factory = aiosqlite.Row  # Return rows as dict-like objects
        return conn
    
    async def close(self):
        """Close database connection"""
        if self._connection:
            await self._connection.close()
            self._connection = None


# Global database instance
db = Database()


async def get_db() -> AsyncGenerator[aiosqlite.Connection, None]:
    """Dependency for getting database connection in FastAPI routes"""
    conn = await db.get_connection()
    try:
        yield conn
    finally:
        await conn.close()
