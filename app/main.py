# Location: app/main.py
"""
Main entrypoint for Smart Moderator API
- Initializes FastAPI app
- Includes routers for moderation and analytics
- Runs async DB initialization on startup
"""

import logging
from fastapi import FastAPI
from app.database import init_db
from app.routers import moderate, analytics

# Configure basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI instance with descriptive title and version
app = FastAPI(title="Smart Moderator API", version="1.0.0")

# Include moderation routes under /api/v1
app.include_router(moderate.router, prefix="/api/v1", tags=["Moderation"])

# Include analytics routes under /api/v1
app.include_router(analytics.router, prefix="/api/v1", tags=["Analytics"])

# Startup event: initialize database tables
@app.on_event("startup")
async def on_startup():
    """
    Async startup event: create all database tables if not exist.
    """
    logger.info("Starting Smart Moderator API...")
    await init_db()
    logger.info("Database initialized successfully.")
