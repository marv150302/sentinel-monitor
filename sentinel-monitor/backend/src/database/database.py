"""
Handles connecting to PostgreSQL and creating database sessions.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import logging
from core.config import settings

# Set up logging
logger = logging.getLogger(__name__)

engine = create_async_engine(

    settings.database_url.replace("postgres://", "postgresql+asyncpg://"),
    echo = settings.debug,
    pool_size = 20,
    max_overflow = 30,
)

AsyncSessionLocal = sessionmaker( #factory that creates database sessions

    engine, #which database to connect to
    class_=AsyncSession, #to enable asynch sessions (the default is synch)
    expire_on_commit = False, #after doing a commit the object keeps its value
)