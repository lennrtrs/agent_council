"""FastAPI application entry point"""
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
import structlog
from datetime import datetime

from app.config import settings
from app.core.session.state import SessionStateManager
from app.core.session.lifecycle import SessionLifecycleManager
from app.repositories.message_repository import MessageRepository
from app.services.persona_service import PersonaService
from app.api.v1.routes import councils, moderators, sessions
from app.schemas.responses import HealthResponse

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ],
    logger_factory=structlog.PrintLoggerFactory(),
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan events"""
    # Startup
    logger.info("application_starting", environment=settings.environment)

    # Initialize MongoDB
    mongo_client: Any = AsyncIOMotorClient(
        settings.mongodb_url,
        maxPoolSize=settings.mongodb_max_pool_size,
        minPoolSize=settings.mongodb_min_pool_size,
    )
    db = mongo_client[settings.mongodb_database]
    app.state.mongo_client = mongo_client
    app.state.db = db

    # Initialize Redis
    redis_client = await aioredis.from_url(  # type: ignore[no-untyped-call]
        settings.redis_url,
        max_connections=settings.redis_max_connections,
        decode_responses=False,
    )
    app.state.redis_client = redis_client

    # Initialize repositories
    message_repo = MessageRepository(db)
    await message_repo.initialize()
    app.state.message_repository = message_repo

    # Initialize services
    try:
        persona_service = PersonaService(settings.personas_directory)
        await persona_service.initialize()
        app.state.persona_service = persona_service
    except Exception as e:
        logger.error(
            "persona_service_initialization_failed",
            directory=settings.personas_directory,
            error=str(e),
            exc_info=True
        )
        raise

    # Initialize managers
    session_state_manager = SessionStateManager(
        redis_client, session_ttl=settings.redis_session_ttl
    )
    app.state.session_state_manager = session_state_manager

    session_lifecycle_manager = SessionLifecycleManager(
        session_state_manager, message_repo, persona_service
    )
    app.state.session_lifecycle_manager = session_lifecycle_manager

    logger.info("application_started")

    yield

    # Shutdown
    logger.info("application_shutting_down")

    # Close connections
    await redis_client.close()
    mongo_client.close()

    logger.info("application_stopped")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.debug,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(councils.router, prefix=settings.api_v1_prefix)
app.include_router(moderators.router, prefix=settings.api_v1_prefix)
app.include_router(sessions.router, prefix=settings.api_v1_prefix)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint"""
    # Check MongoDB
    mongodb_ok = False
    try:
        await app.state.mongo_client.admin.command("ping")
        mongodb_ok = True
    except Exception as e:
        logger.error("mongodb_health_check_failed", error=str(e))

    # Check Redis
    redis_ok = False
    try:
        await app.state.redis_client.ping()
        redis_ok = True
    except Exception as e:
        logger.error("redis_health_check_failed", error=str(e))

    status = "healthy" if (mongodb_ok and redis_ok) else "degraded"

    return HealthResponse(
        status=status,
        mongodb=mongodb_ok,
        redis=redis_ok,
        timestamp=datetime.utcnow(),
    )


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "environment": settings.environment,
    }
