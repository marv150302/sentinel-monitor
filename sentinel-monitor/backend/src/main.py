from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import logging

from core.config import settings
from database.database import create_tables, check_database_connection
from database.models import Service, Metric, Alert

logging.basicConfig(

    level=getattr(logging, settings.log_level.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info('Starting application')

    #create database tables
    try:
        await create_tables()
        logger.info('Tables created')
    except Exception as e:
        logger.exception(f'Exception while creating tables: {e}')

    #check database connection
    db_ok = await check_database_connection()
    if not db_ok:
        logger.warning('Database connection check failed')

    logger.info(f"Server starting on http://{settings.host}:{settings.port}")

    yield

    logger.info('Stopping application')

#fastAPI instance
app = FastAPI(

    title=settings.app_name,
    description="Real-time infrastructure monitor system",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    debug=settings.debug,
    lifespan=lifespan,
)

#cors
app.add_middleware(

    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#routes
@app.get("/")
async def root():
    return{

        "message": f"Welcome to {settings.app_name} API",
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/api/docs",
            "health": "/api/health",
            "services": "/api/services"
        }
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    db_ok = await check_database_connection()

    return {
        "status": "healthy" if db_ok else "degraded",
        "service": settings.app_name,
        "database": db_ok,
        "debug_mode": settings.debug,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


from datetime import datetime
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )