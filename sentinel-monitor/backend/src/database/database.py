"""
Handles connecting to PostgreSQL and creating database sessions.
"""
import asyncio

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text
import logging
from core.config import settings

# Set up logging
logger = logging.getLogger(__name__)

engine = create_async_engine(

    settings.database_url,
    echo = settings.debug,
    pool_size = 20,
    max_overflow = 30,
    pool_pre_ping=True,
)

AsyncSessionLocal = sessionmaker( #factory that creates database sessions

    engine, #which database to connect to
    class_=AsyncSession, #to enable asynch sessions (the default is synch)
    expire_on_commit = False, #after doing a commit the object keeps its value
    autocommit=False,
    autoflush=False,
)


async def get_db():

    async with AsyncSessionLocal() as session:
        try:
            """
                yield pauses the function, gives a value and resumes later. 
                turns the function into a generator
            """
            yield session
            await session.commit()
        except SQLAlchemyError as e:
            await session.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            await session.close()


async def create_tables():
    """
    Create all database tables based on our models.
    """
    from .models import Base

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to create tables: {e}")
        return False
async def check_database_connection():
    """
    Check if we can connect to the database.
    Returns True if successful, False otherwise.
    """
    max_attempts = 10
    for attempt in range(max_attempts):
        try:
            async with engine.connect() as conn:

                await conn.execute(text("SELECT 1"))
            logger.info("Database connection successful")
            return True
        except Exception as e:
            if attempt < max_attempts - 1:
                logger.warning(f"Database connection attempt {attempt + 1} failed: {e}")
                await asyncio.sleep(2)  # Wait before retry
            else:
                logger.error(f"Database connection failed after {max_attempts} attempts: {e}")
                return False
    return False