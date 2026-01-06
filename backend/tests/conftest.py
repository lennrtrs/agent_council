"""Pytest configuration and fixtures"""
import pytest
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis

from app.main import app
from app.config import settings


@pytest.fixture(scope="function")
async def test_mongodb_client():
    """MongoDB client for integration tests"""
    client = AsyncIOMotorClient(settings.mongodb_url)
    yield client
    client.close()


@pytest.fixture(scope="function")
async def test_redis_client():
    """Redis client for integration tests"""
    client = await aioredis.from_url(
        settings.redis_url,
        decode_responses=False,
    )
    yield client
    await client.close()


@pytest.fixture(scope="function")
async def test_db(test_mongodb_client):
    """Test database with cleanup"""
    db = test_mongodb_client[f"{settings.mongodb_database}_test"]
    yield db
    # Cleanup after each test
    await test_mongodb_client.drop_database(f"{settings.mongodb_database}_test")


@pytest.fixture(scope="function")
async def async_client(test_mongodb_client, test_redis_client) -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client for API testing with initialized app state"""
    from app.repositories.message_repository import MessageRepository
    from app.services.persona_service import PersonaService
    from app.core.session.state import SessionStateManager
    from app.core.session.lifecycle import SessionLifecycleManager

    # Manually initialize app.state for testing (lifespan not triggered in tests)
    db = test_mongodb_client[f"{settings.mongodb_database}_test"]

    app.state.mongo_client = test_mongodb_client
    app.state.db = db
    app.state.redis_client = test_redis_client

    # Initialize repositories
    message_repo = MessageRepository(db)
    await message_repo.initialize()
    app.state.message_repository = message_repo

    # Initialize services
    persona_service = PersonaService(settings.personas_directory)
    await persona_service.initialize()
    app.state.persona_service = persona_service

    # Initialize managers
    session_state_manager = SessionStateManager(test_redis_client, session_ttl=3600)
    app.state.session_state_manager = session_state_manager

    session_lifecycle_manager = SessionLifecycleManager(
        session_state_manager, message_repo, persona_service
    )
    app.state.session_lifecycle_manager = session_lifecycle_manager

    # Create client
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture(scope="function")
async def cleanup_redis(test_redis_client):
    """Cleanup Redis after each test"""
    yield
    # Delete all test session keys
    keys = await test_redis_client.keys("session:*")
    if keys:
        await test_redis_client.delete(*keys)


@pytest.fixture
def sample_session_request():
    """Sample session creation request"""
    return {
        "council_id": "jedi_prompts",
        "moderator_id": "markus_lanz",
        "user_question": "Should I learn Python or JavaScript?",
        "config": {
            "max_messages": 5,
            "max_tokens": 2000,
            "temperature": 0.7,
        },
    }
