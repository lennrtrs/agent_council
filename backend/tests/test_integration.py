"""
Integration tests for the Agent Council backend

These tests verify that the system works correctly with real external services:
- MongoDB database connectivity and operations
- Redis session state management
- OpenRouter LLM API integration
- End-to-end conversation flows
"""
import pytest
from httpx import AsyncClient
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
import asyncio

from app.config import settings
from app.repositories.message_repository import MessageRepository
from app.core.session.state import SessionStateManager
from app.models.domain.session import SessionConfig, SessionStatus


class TestDatabaseConnectivity:
    """Test 1: Database Connectivity and Operations"""

    @pytest.mark.asyncio
    async def test_mongodb_connection(self, test_mongodb_client: AsyncIOMotorClient):
        """Verify MongoDB is accessible and responsive"""
        # Test connection with ping
        result = await test_mongodb_client.admin.command("ping")
        assert result["ok"] == 1.0

        # Test database operations
        db = test_mongodb_client[f"{settings.mongodb_database}_test"]
        test_collection = db["test_collection"]

        # Insert a test document
        insert_result = await test_collection.insert_one({"test": "data"})
        assert insert_result.inserted_id is not None

        # Query the document
        doc = await test_collection.find_one({"test": "data"})
        assert doc is not None
        assert doc["test"] == "data"

        # Cleanup
        await test_collection.delete_many({})

    @pytest.mark.asyncio
    async def test_redis_connection(self, test_redis_client: aioredis.Redis):
        """Verify Redis is accessible and can store/retrieve data"""
        # Test ping
        pong = await test_redis_client.ping()
        assert pong is True

        # Test set/get operations
        await test_redis_client.set("test_key", "test_value", ex=60)
        value = await test_redis_client.get("test_key")
        assert value.decode() == "test_value"

        # Cleanup
        await test_redis_client.delete("test_key")


class TestAPIEndpoints:
    """Test 2 & 3: API Endpoints Functionality"""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, async_client: AsyncClient):
        """Verify health endpoint returns correct status"""
        response = await async_client.get("/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "mongodb" in data
        assert "redis" in data
        assert "timestamp" in data

        # Both services should be healthy in test environment
        assert data["mongodb"] is True
        assert data["redis"] is True

    @pytest.mark.asyncio
    async def test_list_councils(self, async_client: AsyncClient):
        """Verify councils endpoint returns available councils"""
        response = await async_client.get("/api/v1/councils")
        assert response.status_code == 200

        data = response.json()
        assert "councils" in data
        assert len(data["councils"]) > 0

        # Check council structure
        council = data["councils"][0]
        assert "council_id" in council
        assert "name" in council
        assert "description" in council
        assert "members" in council
        assert len(council["members"]) > 0

    @pytest.mark.asyncio
    async def test_list_moderators(self, async_client: AsyncClient):
        """Verify moderators endpoint returns available moderators"""
        response = await async_client.get("/api/v1/moderators")
        assert response.status_code == 200

        data = response.json()
        assert "moderators" in data
        assert len(data["moderators"]) > 0

        # Check moderator structure
        moderator = data["moderators"][0]
        assert "moderator_id" in moderator
        assert "name" in moderator
        assert "description" in moderator


class TestSessionManagement:
    """Test 4 & 5: Session Creation and Management"""

    @pytest.mark.asyncio
    async def test_create_session(
        self, async_client: AsyncClient, sample_session_request, cleanup_redis
    ):
        """Verify session creation with valid request"""
        response = await async_client.post(
            "/api/v1/sessions", json=sample_session_request
        )
        assert response.status_code == 201

        data = response.json()
        assert "session_id" in data
        assert "status" in data
        assert "created_at" in data
        assert "stream_url" in data

        assert data["status"] == "initializing"
        assert data["session_id"] is not None

    @pytest.mark.asyncio
    async def test_create_session_invalid_council(
        self, async_client: AsyncClient, cleanup_redis
    ):
        """Verify session creation fails with invalid council"""
        invalid_request = {
            "council_id": "nonexistent_council",
            "moderator_id": "markus_lanz",
            "user_question": "This is a valid test question with enough words",
        }

        response = await async_client.post("/api/v1/sessions", json=invalid_request)
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_session_state_persistence(
        self, test_redis_client: aioredis.Redis, cleanup_redis
    ):
        """Verify session state is persisted in Redis"""
        state_manager = SessionStateManager(test_redis_client, session_ttl=3600)

        # Create a session
        session_id = "test_session_123"
        config = SessionConfig(max_messages=5)

        state = await state_manager.create_session(
            session_id=session_id,
            council_id="jedi_prompts",
            moderator_id="markus_lanz",
            user_question="Test question?",
            config=config,
        )

        assert state.session_id == session_id
        assert state.status == SessionStatus.INITIALIZING

        # Retrieve the session
        retrieved_state = await state_manager.get_state(session_id)
        assert retrieved_state.session_id == session_id
        assert retrieved_state.council_id == "jedi_prompts"
        assert retrieved_state.user_question == "Test question?"


class TestMessagePersistence:
    """Test 6: Message Storage and Retrieval"""

    @pytest.mark.asyncio
    async def test_message_storage(self, test_db):
        """Verify messages are stored and retrieved correctly"""
        from app.models.domain.message import AgentMessage
        from datetime import datetime
        import uuid

        message_repo = MessageRepository(test_db)
        await message_repo.initialize()

        # Create and save a test message
        message = AgentMessage(
            message_id=str(uuid.uuid4()),
            session_id="test_session_123",
            sequence=1,
            source="TestAgent",
            content="This is a test message",
            timestamp=datetime.utcnow(),
            model="test-model",
        )

        await message_repo.save_message(message)

        # Retrieve messages
        messages = await message_repo.get_messages("test_session_123")
        assert len(messages) == 1
        assert messages[0].content == "This is a test message"
        assert messages[0].source == "TestAgent"


class TestPersonaLoading:
    """Test 7: Persona Service"""

    @pytest.mark.asyncio
    async def test_persona_service_initialization(self):
        """Verify persona service loads councils and moderators"""
        from app.services.persona_service import PersonaService

        persona_service = PersonaService("personas")
        await persona_service.initialize()

        # Check councils loaded
        councils = persona_service.list_councils()
        assert len(councils) > 0

        # Check moderators loaded
        moderators = persona_service.list_moderators()
        assert len(moderators) > 0

        # Verify we can get specific council
        council = persona_service.get_council("jedi_prompts")
        assert council.council_id == "jedi_prompts"
        assert len(council.members) > 0


class TestLLMIntegration:
    """Test 8: OpenRouter LLM API Integration (Real API Call)"""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_llm_client_connection(self):
        """Verify LLM client can connect to OpenRouter API"""
        from app.core.llm.client_pool import llm_client_pool

        # Check if API key is configured
        if not settings.openrouter_api_key or settings.openrouter_api_key in ["your_api_key_here", "test_key_placeholder"]:
            pytest.skip("OpenRouter API key not configured")

        # Get a client
        client = llm_client_pool.get_client(settings.default_model)
        assert client is not None

        # Test a simple API call
        try:
            response = await client.create(
                messages=[
                    {"role": "user", "content": "Say hello in one word."}
                ],
                extra_create_args={"max_tokens": 10}
            )
            assert response is not None
        except Exception as e:
            pytest.fail(f"LLM API call failed: {str(e)}")


class TestEndToEndConversation:
    """Test 9: End-to-End Conversation Flow (Integration Test)"""

    @pytest.mark.asyncio
    @pytest.mark.integration
    @pytest.mark.slow
    async def test_complete_conversation_flow(
        self, async_client: AsyncClient, sample_session_request, cleanup_redis
    ):
        """
        Test complete conversation flow with real LLM
        This is a slow test that makes actual API calls
        """
        # Check if API key is configured
        if not settings.openrouter_api_key or settings.openrouter_api_key in ["your_api_key_here", "test_key_placeholder"]:
            pytest.skip("OpenRouter API key not configured")

        # Limit messages for faster testing
        sample_session_request["config"]["max_messages"] = 3

        # Create session
        response = await async_client.post(
            "/api/v1/sessions", json=sample_session_request
        )
        assert response.status_code == 201
        session_id = response.json()["session_id"]

        # Stream the conversation with timeout
        messages_received = []
        timeout_seconds = 60  # 1 minute timeout

        try:
            async with async_client.stream(
                "GET",
                f"/api/v1/sessions/{session_id}/stream",
                timeout=timeout_seconds,
            ) as stream_response:
                assert stream_response.status_code == 200

                async for line in stream_response.aiter_lines():
                    if line.startswith("data:"):
                        data_str = line[5:].strip()
                        if data_str and not data_str.startswith("{"):
                            continue
                        try:
                            import json

                            data = json.loads(data_str)
                            if "source" in data and "content" in data:
                                messages_received.append(data)
                        except json.JSONDecodeError:
                            continue

                    # Break if we got a completion event
                    if line.startswith("event: complete"):
                        break

        except asyncio.TimeoutError:
            pytest.fail("Conversation stream timed out")

        # Verify we received messages
        assert len(messages_received) > 0, "No messages received from conversation"

        # Verify message history is accessible
        history_response = await async_client.get(
            f"/api/v1/sessions/{session_id}/messages"
        )
        assert history_response.status_code == 200

        history_data = history_response.json()
        assert "messages" in history_data
        assert len(history_data["messages"]) > 0


class TestErrorHandling:
    """Test 10: Error Handling and Edge Cases"""

    @pytest.mark.asyncio
    async def test_invalid_session_id(self, async_client: AsyncClient):
        """Verify proper error handling for invalid session ID"""
        response = await async_client.get(
            "/api/v1/sessions/invalid_session_id/stream"
        )

        # Should return error event
        async for line in response.aiter_lines():
            if line.startswith("event: error"):
                assert True
                break
        else:
            pytest.fail("Expected error event not received")

    @pytest.mark.asyncio
    async def test_malformed_session_request(self, async_client: AsyncClient):
        """Verify validation errors for malformed requests"""
        invalid_request = {
            "council_id": "jedi_prompts",
            "moderator_id": "markus_lanz",
            "user_question": "x",  # Too short
        }

        response = await async_client.post("/api/v1/sessions", json=invalid_request)
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_concurrent_session_access(
        self, test_redis_client: aioredis.Redis, cleanup_redis
    ):
        """Verify session locking prevents concurrent access"""
        state_manager = SessionStateManager(test_redis_client)

        session_id = "concurrent_test_session"
        config = SessionConfig()

        # Create session
        await state_manager.create_session(
            session_id=session_id,
            council_id="jedi_prompts",
            moderator_id="markus_lanz",
            user_question="Test?",
            config=config,
        )

        # Acquire lock
        lock1 = await state_manager.acquire_lock(session_id)
        assert lock1 is not None

        # Try to acquire again - should fail
        lock2 = await state_manager.acquire_lock(session_id)
        assert lock2 is None

        # Release lock
        released = await state_manager.release_lock(session_id, lock1)
        assert released is True

        # Should be able to acquire now
        lock3 = await state_manager.acquire_lock(session_id)
        assert lock3 is not None
        await state_manager.release_lock(session_id, lock3)
