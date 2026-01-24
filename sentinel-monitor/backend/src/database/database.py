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

    from .models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database tables created")

async def check_database_connection():

    try:
        async with engine.connect() as conn:
            await conn.execute("SELECT 1")
        logger.info(f"Database connection successful")
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False