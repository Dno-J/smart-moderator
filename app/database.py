# Location: app/database.py

import os
from dotenv import load_dotenv
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy.orm import sessionmaker

load_dotenv()

# Async SQLite URL (default if DATABASE_URL not set in .env)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./test.db")

# Create a global async engine
engine: AsyncEngine = create_async_engine(DATABASE_URL, echo=True, future=True)

# Create an async session factory
async_session_factory = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def init_db():
    """
    Initialize database tables asynchronously.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncSession:
    """
    Dependency for FastAPI routes: provides an async session.
    """
    async with async_session_factory() as session:
        yield session


def get_engine() -> AsyncEngine:
    """
    Return the async database engine instance.
    """
    return engine
