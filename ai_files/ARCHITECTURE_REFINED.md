# Agent Council - Refined Architecture Design Documentation

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Critical Issues in Original Architecture](#critical-issues-in-original-architecture)
3. [Refined System Architecture](#refined-system-architecture)
4. [Component Architecture](#component-architecture)
5. [Session & State Management](#session--state-management)
6. [Data Models & Persistence](#data-models--persistence)
7. [API Design](#api-design)
8. [Technology Stack](#technology-stack)
9. [Deployment Architecture](#deployment-architecture)
10. [Security & Reliability](#security--reliability)
11. [Performance & Scalability](#performance--scalability)
12. [Implementation Roadmap](#implementation-roadmap)

---

## Executive Summary

This refined architecture addresses critical production-readiness issues identified in the original design. The key improvements focus on **session state management**, **AutoGen lifecycle handling**, **streaming architecture**, **error recovery**, and **resource management**.

**Core Architecture Principles:**
- **Stateful Session Management**: Redis-based session state for multi-instance deployment
- **Async-First Design**: Proper async/await patterns throughout
- **Graceful Degradation**: Robust error handling and fallback mechanisms
- **Resource Isolation**: Per-session resource limits and cleanup
- **Production-Ready Monitoring**: Comprehensive observability from day one

---

## Critical Issues in Original Architecture

### 1. Session State Management Problem

**Original Issue:**
```python
# Problematic: Session state stored only in memory
class SessionManager:
    def create_session(...) -> Session:
        # Agent instances created and stored in memory
        # Lost on container restart or load balancing
```

**Problem:**
- Agent instances stored in backend memory
- Multi-instance deployment impossible (sessions locked to specific container)
- Container restart loses all active sessions
- No session recovery mechanism

**Impact:**
- Cannot horizontally scale backend
- Poor user experience on deployment
- Production deployment severely limited

---

### 2. AutoGen Lifecycle Management

**Original Issue:**
- AutoGen `SelectorGroupChat` instances created per session but no cleanup
- No timeout handling for LLM calls
- No handling of selector agent failures
- Missing conversation state persistence during execution

**Problem:**
```python
# Original: No cleanup, no timeout
async def stream_conversation(self, task: str):
    async for message in self.council.run_stream(task=task):
        yield message
    # What if this hangs? What if selector fails to select?
    # What if OpenRouter times out?
```

**Impact:**
- Memory leaks from abandoned agent instances
- Hanging requests consuming resources
- No error recovery when LLM calls fail
- Zombie sessions accumulating

---

### 3. Streaming Architecture Gap

**Original Issue:**
- SSE endpoint defined but no implementation details for backpressure
- No handling of client disconnection during streaming
- Message buffering not addressed
- No resume capability if stream breaks

**Problem:**
```python
# How to handle this?
@app.get("/sessions/{session_id}/stream")
async def stream_session(session_id: str):
    # Client disconnects after 5 messages out of 10?
    # How to resume? How to know what was delivered?
    async for message in orchestrator.stream_conversation():
        yield message  # What if yield blocks?
```

**Impact:**
- Client disconnection causes data loss
- No way to resume interrupted conversations
- Backend resources locked on disconnected clients
- Poor mobile experience (network instability)

---

### 4. Persona Configuration Loading

**Original Issue:**
```python
@lru_cache(maxsize=100)
def load_persona_config(persona_file: str, persona_key: str):
    with open(persona_file, 'r') as f:  # File I/O in cached function
        data = yaml.safe_load(f)
    return PersonaConfig(**data[persona_key])
```

**Problems:**
- File I/O happens on every cache miss
- No validation of YAML structure
- No hot-reload capability for persona updates
- YAML loading is synchronous blocking I/O
- Cache invalidation strategy undefined

**Impact:**
- Blocking I/O in async application
- Cannot update personas without restart
- No validation until runtime
- Performance degradation

---

### 5. MongoDB Schema Design Issues

**Original Issue:**
- Storing all messages in single document's array field
```json
{
  "session_id": "uuid",
  "messages": [/* potentially 50+ messages */],
  "total_tokens": 1500
}
```

**Problems:**
- MongoDB document size limit (16MB)
- Array grows unbounded during session
- Inefficient partial updates (must rewrite entire array)
- Concurrent updates problematic (race conditions)
- Cannot efficiently query individual messages

**Impact:**
- Will fail for long conversations
- Race conditions in message storage
- Poor query performance
- Database lock contention

---

### 6. Resource Management & Cleanup

**Original Issue:**
- No maximum session duration
- No cleanup of completed sessions
- No resource limits per session
- Model client instances not properly pooled

**Problems:**
```python
# No limits defined
class SessionConfig:
    max_messages: int = Field(default=10, ge=1, le=50)
    # Missing: max_tokens, max_duration, cost_limit
```

**Impact:**
- Runaway token costs
- Sessions running indefinitely
- Resource exhaustion
- Unpredictable costs

---

### 7. Error Handling Gaps

**Original Issue:**
- No retry logic for LLM API calls
- No fallback when OpenRouter fails
- No handling of partial failures in multi-agent conversation
- Global exception handler too broad

**Problems:**
- Single LLM failure kills entire session
- No retry on transient network errors
- Poor error messages to users
- No differentiation between recoverable and fatal errors

**Impact:**
- Poor reliability
- Bad user experience
- Difficult debugging
- Cannot meet production SLAs

---

### 8. Concurrency & Race Conditions

**Original Issue:**
- No locking mechanism for session updates
- Multiple clients could potentially stream same session
- No handling of concurrent message writes
- Session status updates not atomic

**Problems:**
```python
# Race condition
session = await get_session(session_id)
if session.status == "active":  # Another request might change this
    await start_streaming(session_id)  # Collision!
```

**Impact:**
- Duplicate conversation streams
- Inconsistent session state
- Data corruption
- Billing issues (duplicate charges)

---

## Refined System Architecture

### High-Level Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    Client Layer (React SPA)                    │
└───────────────────────────┬────────────────────────────────────┘
                            │ HTTPS/REST + SSE
┌───────────────────────────┴────────────────────────────────────┐
│                      API Gateway (Nginx)                       │
│              Rate Limiting, Load Balancing, SSL                │
└───────────────────────────┬────────────────────────────────────┘
                            │
        ┌───────────────────┴──────────────────┐
        │                                      │
┌───────▼────────┐                    ┌────────▼───────┐
│   FastAPI      │                    │   FastAPI      │
│   Instance 1   │◄──────────────────►│   Instance N   │
└───────┬────────┘    Shared State    └────────┬───────┘
        │                                      │
        └──────────────────┬───────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼────────┐ ┌───────▼───────┐ ┌───────▼────────┐
│ MongoDB        │ │ Redis         │ │ Object Storage │
│ (Persistence)  │ │ (Sessions)    │ │ (Exports)      │
└────────────────┘ └───────────────┘ └────────────────┘
                           │
                  ┌────────▼────────┐
                  │   OpenRouter    │
                  │   LLM API       │
                  └─────────────────┘
```

### Key Architectural Changes

1. **Redis for Session State**: Distributed session management
2. **Message Queue Pattern**: Async conversation processing
3. **Object Storage**: MinIO/S3 for exports and large artifacts
4. **Worker Pool**: Dedicated workers for LLM interactions
5. **Circuit Breaker**: Resilient external API calls

---

## Component Architecture

### 1. Backend Service Architecture

```
backend/
├── app/
│   ├── main.py                          # Application entry
│   ├── config.py                        # Settings management
│   ├── dependencies.py                  # DI container
│   │
│   ├── api/
│   │   ├── v1/
│   │   │   ├── routes/
│   │   │   │   ├── councils.py
│   │   │   │   ├── moderators.py
│   │   │   │   ├── sessions.py
│   │   │   │   └── streams.py          # Separate streaming endpoints
│   │   │   └── middleware/
│   │   │       ├── rate_limiter.py
│   │   │       ├── error_handler.py
│   │   │       └── request_id.py       # Request tracing
│   │   └── dependencies.py
│   │
│   ├── core/
│   │   ├── session/
│   │   │   ├── manager.py              # Redis-backed session manager
│   │   │   ├── state.py                # Session state models
│   │   │   └── lifecycle.py            # Session lifecycle hooks
│   │   │
│   │   ├── agents/
│   │   │   ├── factory.py              # Agent creation
│   │   │   ├── orchestrator.py         # AutoGen wrapper with error handling
│   │   │   ├── selector_strategy.py    # Custom selector logic
│   │   │   └── message_handler.py      # Message processing
│   │   │
│   │   ├── streaming/
│   │   │   ├── sse_manager.py          # SSE connection management
│   │   │   ├── message_queue.py        # Message buffering
│   │   │   └── resume_handler.py       # Stream resumption
│   │   │
│   │   └── llm/
│   │       ├── client_pool.py          # Connection pooling
│   │       ├── retry_handler.py        # Retry logic with backoff
│   │       ├── circuit_breaker.py      # Circuit breaker pattern
│   │       └── token_counter.py        # Token usage tracking
│   │
│   ├── services/
│   │   ├── council_service.py
│   │   ├── session_service.py
│   │   ├── conversation_service.py
│   │   └── persona_service.py          # NEW: Persona management
│   │
│   ├── models/
│   │   ├── domain/
│   │   │   ├── council.py
│   │   │   ├── moderator.py
│   │   │   ├── session.py
│   │   │   ├── message.py
│   │   │   └── conversation.py
│   │   └── database/
│   │       ├── mongodb/
│   │       │   ├── base.py
│   │       │   ├── council.py
│   │       │   ├── message.py          # Individual message documents
│   │       │   └── session_summary.py
│   │       └── redis/
│   │           └── session_state.py
│   │
│   ├── repositories/
│   │   ├── council_repository.py
│   │   ├── message_repository.py
│   │   ├── session_repository.py
│   │   └── cache_repository.py         # Redis operations
│   │
│   └── utils/
│       ├── persona_loader.py           # Async YAML loading
│       ├── validators.py               # Custom validators
│       ├── errors.py                   # Custom exceptions
│       └── monitoring.py
│
├── personas/
│   ├── councils/
│   │   ├── _schema.json                # JSON Schema for validation
│   │   └── *.yaml
│   └── moderators/
│       ├── _schema.json
│       └── *.yaml
│
├── migrations/                          # Database migrations
│   └── mongodb/
│       └── 001_initial_schema.py
│
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/
```

---

## Session & State Management

### Session State Architecture

**Redis-Based Session State:**

```python
from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime
from enum import Enum

class SessionStatus(str, Enum):
    INITIALIZING = "initializing"
    ACTIVE = "active"
    STREAMING = "streaming"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TERMINATED = "terminated"

@dataclass
class SessionState:
    """Session state stored in Redis"""
    session_id: str
    status: SessionStatus
    council_id: str
    moderator_id: str

    # Configuration
    config: dict

    # Runtime state
    message_count: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0

    # Streaming state
    last_message_id: Optional[str] = None
    current_speaker: Optional[str] = None

    # Lifecycle
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    expires_at: datetime

    # Error handling
    error_count: int = 0
    last_error: Optional[str] = None

    # Concurrency control
    lock_token: Optional[str] = None
    locked_until: Optional[datetime] = None

class SessionStateManager:
    """Redis-backed session state management with atomic operations"""

    def __init__(self, redis_client: aioredis.Redis):
        self.redis = redis_client
        self.session_ttl = 3600  # 1 hour

    async def create_session(
        self,
        session_id: str,
        council_id: str,
        moderator_id: str,
        config: dict
    ) -> SessionState:
        """Create new session with atomic operation"""
        state = SessionState(
            session_id=session_id,
            status=SessionStatus.INITIALIZING,
            council_id=council_id,
            moderator_id=moderator_id,
            config=config,
            created_at=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )

        key = f"session:{session_id}"

        # Atomic set if not exists
        success = await self.redis.set(
            key,
            self._serialize(state),
            ex=self.session_ttl,
            nx=True  # Only set if doesn't exist
        )

        if not success:
            raise SessionAlreadyExistsError(session_id)

        return state

    async def acquire_lock(
        self,
        session_id: str,
        timeout: int = 30
    ) -> Optional[str]:
        """Acquire distributed lock on session"""
        lock_token = str(uuid.uuid4())
        lock_key = f"session:{session_id}:lock"

        success = await self.redis.set(
            lock_key,
            lock_token,
            ex=timeout,
            nx=True
        )

        return lock_token if success else None

    async def release_lock(
        self,
        session_id: str,
        lock_token: str
    ) -> bool:
        """Release lock with token verification"""
        lock_key = f"session:{session_id}:lock"

        # Lua script for atomic check-and-delete
        lua_script = """
        if redis.call("get", KEYS[1]) == ARGV[1] then
            return redis.call("del", KEYS[1])
        else
            return 0
        end
        """

        result = await self.redis.eval(lua_script, 1, lock_key, lock_token)
        return result == 1

    async def update_state(
        self,
        session_id: str,
        **updates
    ) -> SessionState:
        """Atomic state update"""
        key = f"session:{session_id}"

        async with self.redis.pipeline(transaction=True) as pipe:
            while True:
                try:
                    # Watch key for changes
                    await pipe.watch(key)

                    # Get current state
                    current_data = await pipe.get(key)
                    if not current_data:
                        raise SessionNotFoundError(session_id)

                    state = self._deserialize(current_data)

                    # Apply updates
                    for field, value in updates.items():
                        setattr(state, field, value)

                    # Update with transaction
                    pipe.multi()
                    pipe.set(key, self._serialize(state), ex=self.session_ttl)
                    await pipe.execute()

                    return state

                except aioredis.WatchError:
                    # Retry if concurrent modification detected
                    continue
                finally:
                    await pipe.unwatch()

    async def increment_counters(
        self,
        session_id: str,
        messages: int = 0,
        tokens: int = 0,
        cost: float = 0.0
    ):
        """Atomic counter increments"""
        key = f"session:{session_id}:counters"

        async with self.redis.pipeline() as pipe:
            if messages > 0:
                pipe.hincrby(key, "message_count", messages)
            if tokens > 0:
                pipe.hincrby(key, "total_tokens", tokens)
            if cost > 0.0:
                pipe.hincrbyfloat(key, "total_cost", cost)

            pipe.expire(key, self.session_ttl)
            await pipe.execute()

    def _serialize(self, state: SessionState) -> str:
        """Serialize state to JSON"""
        return json.dumps(asdict(state), default=str)

    def _deserialize(self, data: str) -> SessionState:
        """Deserialize JSON to state"""
        return SessionState(**json.loads(data))
```

### Session Lifecycle Management

```python
class SessionLifecycleManager:
    """Manages complete session lifecycle with proper cleanup"""

    def __init__(
        self,
        state_manager: SessionStateManager,
        orchestrator_factory: OrchestratorFactory,
        message_repo: MessageRepository
    ):
        self.state_manager = state_manager
        self.orchestrator_factory = orchestrator_factory
        self.message_repo = message_repo
        self._active_orchestrators: dict[str, AgentOrchestrator] = {}

    async def start_session(
        self,
        session_id: str,
        user_question: str
    ) -> AsyncIterator[AgentMessage]:
        """
        Start session with proper resource management

        Handles:
        - Lock acquisition
        - Orchestrator initialization
        - Streaming with checkpoints
        - Error recovery
        - Resource cleanup
        """
        lock_token = None

        try:
            # 1. Acquire session lock
            lock_token = await self.state_manager.acquire_lock(session_id)
            if not lock_token:
                raise SessionLockedError(session_id)

            # 2. Update state to STREAMING
            state = await self.state_manager.update_state(
                session_id,
                status=SessionStatus.STREAMING,
                started_at=datetime.utcnow()
            )

            # 3. Create orchestrator
            orchestrator = await self.orchestrator_factory.create(
                council_id=state.council_id,
                moderator_id=state.moderator_id,
                config=state.config
            )

            self._active_orchestrators[session_id] = orchestrator

            # 4. Stream conversation with checkpointing
            async for message in orchestrator.run_with_checkpoints(
                session_id=session_id,
                task=user_question
            ):
                # Persist message immediately
                await self.message_repo.save_message(session_id, message)

                # Update state
                await self.state_manager.increment_counters(
                    session_id,
                    messages=1,
                    tokens=message.tokens_used or 0,
                    cost=message.cost or 0.0
                )

                await self.state_manager.update_state(
                    session_id,
                    last_message_id=message.message_id,
                    current_speaker=message.source
                )

                yield message

            # 5. Mark as completed
            await self.state_manager.update_state(
                session_id,
                status=SessionStatus.COMPLETED,
                completed_at=datetime.utcnow()
            )

        except Exception as e:
            # Error handling
            logger.error(
                "session_failed",
                session_id=session_id,
                error=str(e),
                exc_info=True
            )

            await self.state_manager.update_state(
                session_id,
                status=SessionStatus.FAILED,
                error_count=state.error_count + 1,
                last_error=str(e)
            )

            raise

        finally:
            # 6. Cleanup
            if session_id in self._active_orchestrators:
                await self._active_orchestrators[session_id].cleanup()
                del self._active_orchestrators[session_id]

            if lock_token:
                await self.state_manager.release_lock(session_id, lock_token)

    async def cleanup_expired_sessions(self):
        """Background task to clean up expired sessions"""
        # Scan Redis for expired sessions
        # Terminate AutoGen instances
        # Archive to MongoDB
        pass
```

---

## Data Models & Persistence

### Refined MongoDB Schema

**Individual Message Documents (NOT array):**

```python
# messages collection
{
    "_id": ObjectId,
    "message_id": "uuid",
    "session_id": "uuid",  # Indexed
    "sequence": 1,         # Message order

    "source": "MaceWindu",
    "content": "...",
    "role": "assistant",

    "timestamp": ISODate,
    "tokens_used": 150,
    "cost": 0.00015,
    "model": "x-ai/grok-4-fast:free",

    # Metadata
    "latency_ms": 1234,
    "retry_count": 0,
    "error": null
}

# Index strategy
db.messages.createIndex({"session_id": 1, "sequence": 1})
db.messages.createIndex({"timestamp": -1})
db.messages.createIndex({"session_id": 1}, {"expireAfterSeconds": 2592000})  # 30 days TTL
```

**Session Summary Documents:**

```python
# session_summaries collection
{
    "_id": ObjectId,
    "session_id": "uuid",
    "council_id": "jedi_council",
    "moderator_id": "markus_lanz",

    "user_question": "Should I change my career?",
    "final_decision": "...",  # Extracted from moderator's final message

    "config": {...},

    # Statistics
    "stats": {
        "message_count": 8,
        "total_tokens": 1500,
        "total_cost": 0.0015,
        "duration_seconds": 45,
        "agent_participation": {
            "MaceWindu": 2,
            "Yoda": 3,
            "ObiWanKenobi": 2,
            "Moderator_MarkusLanz": 1
        }
    },

    # Lifecycle
    "status": "completed",
    "created_at": ISODate,
    "started_at": ISODate,
    "completed_at": ISODate,

    # Export tracking
    "exports": [
        {
            "format": "pdf",
            "url": "s3://bucket/exports/session_uuid.pdf",
            "created_at": ISODate
        }
    ]
}
```

**Persona Cache Collection:**

```python
# persona_cache collection
{
    "_id": ObjectId,
    "type": "council|moderator",
    "persona_id": "jedi_council",
    "name": "Council of Jedi",

    "members": [...],  # Denormalized for quick access

    "source_file": "councils/jedi_prompts.yaml",
    "file_hash": "sha256:...",

    "created_at": ISODate,
    "updated_at": ISODate,
    "version": 1
}

# On startup, load all personas into MongoDB and Redis
# Watch file system for changes, invalidate cache
```

### Async Persona Loading

```python
class PersonaService:
    """Async persona management with hot-reload"""

    def __init__(
        self,
        redis_client: aioredis.Redis,
        mongo_repo: PersonaRepository
    ):
        self.redis = redis_client
        self.mongo = mongo_repo
        self._watchers = []

    async def initialize(self):
        """Load all personas on startup"""
        councils = await self._load_personas_from_disk("councils")
        moderators = await self._load_personas_from_disk("moderators")

        # Store in MongoDB
        await self.mongo.bulk_upsert_councils(councils)
        await self.mongo.bulk_upsert_moderators(moderators)

        # Cache in Redis
        await self._cache_personas(councils, "council")
        await self._cache_personas(moderators, "moderator")

        # Start file watchers
        await self._start_file_watchers()

    async def _load_personas_from_disk(
        self,
        persona_type: str
    ) -> List[dict]:
        """Async YAML loading with validation"""
        persona_dir = Path(f"personas/{persona_type}")
        personas = []

        # Get schema for validation
        schema = await self._load_schema(persona_type)

        # Load all YAML files concurrently
        yaml_files = list(persona_dir.glob("*.yaml"))

        tasks = [
            self._load_and_validate_yaml(file, schema)
            for file in yaml_files
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for file, result in zip(yaml_files, results):
            if isinstance(result, Exception):
                logger.error(
                    "persona_load_failed",
                    file=str(file),
                    error=str(result)
                )
            else:
                personas.extend(result)

        return personas

    async def _load_and_validate_yaml(
        self,
        file_path: Path,
        schema: dict
    ) -> List[dict]:
        """Load YAML file asynchronously with validation"""
        # Use thread pool for file I/O
        loop = asyncio.get_event_loop()

        def _load():
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            # Validate against JSON schema
            jsonschema.validate(data, schema)

            # Calculate file hash
            file_hash = hashlib.sha256(
                file_path.read_bytes()
            ).hexdigest()

            # Transform to domain models
            personas = []
            for key, value in data.items():
                personas.append({
                    "persona_id": key,
                    "source_file": str(file_path),
                    "file_hash": file_hash,
                    **value
                })

            return personas

        return await loop.run_in_executor(None, _load)

    async def _start_file_watchers(self):
        """Watch persona files for changes"""
        from watchfiles import awatch

        async def watch_directory(path: str, persona_type: str):
            async for changes in awatch(path):
                logger.info("persona_files_changed", changes=changes)
                await self._reload_personas(persona_type)

        # Start watchers in background
        asyncio.create_task(
            watch_directory("personas/councils", "council")
        )
        asyncio.create_task(
            watch_directory("personas/moderators", "moderator")
        )

    async def get_council(self, council_id: str) -> Council:
        """Get council with multi-level caching"""
        # 1. Try Redis
        cached = await self.redis.get(f"council:{council_id}")
        if cached:
            return Council.parse_raw(cached)

        # 2. Try MongoDB
        council = await self.mongo.get_council(council_id)
        if council:
            # Cache in Redis
            await self.redis.setex(
                f"council:{council_id}",
                3600,
                council.json()
            )
            return council

        raise CouncilNotFoundError(council_id)
```

---

## API Design

### Refined API Endpoints

**Session Creation with Validation:**

```python
from pydantic import BaseModel, Field, validator

class CreateSessionRequest(BaseModel):
    council_id: str = Field(..., min_length=1, max_length=100)
    moderator_id: str = Field(..., min_length=1, max_length=100)
    user_question: str = Field(..., min_length=10, max_length=2000)

    config: Optional[SessionConfig] = None

    @validator('user_question')
    def validate_question(cls, v):
        # Remove excessive whitespace
        v = ' '.join(v.split())

        # Basic content validation
        if len(v.split()) < 3:
            raise ValueError("Question too short, needs at least 3 words")

        return v

class SessionConfig(BaseModel):
    model: str = "x-ai/grok-4-fast:free"
    max_messages: int = Field(default=10, ge=1, le=50)
    max_tokens: int = Field(default=4000, ge=100, le=10000)
    max_cost: float = Field(default=0.10, ge=0.01, le=1.0)
    max_duration_seconds: int = Field(default=300, ge=30, le=600)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

@router.post("/sessions", response_model=SessionResponse)
async def create_session(
    request: CreateSessionRequest,
    session_service: SessionService = Depends(get_session_service),
    request_id: str = Depends(get_request_id)
) -> SessionResponse:
    """Create a new conversation session"""

    logger.info(
        "create_session_request",
        request_id=request_id,
        council_id=request.council_id,
        moderator_id=request.moderator_id
    )

    try:
        session = await session_service.create_session(
            council_id=request.council_id,
            moderator_id=request.moderator_id,
            user_question=request.user_question,
            config=request.config or SessionConfig()
        )

        return SessionResponse(
            session_id=session.session_id,
            status=session.status,
            created_at=session.created_at,
            stream_url=f"/api/v1/sessions/{session.session_id}/stream"
        )

    except CouncilNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ModeratorNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(
            "create_session_failed",
            request_id=request_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(status_code=500, detail="Failed to create session")
```

**Streaming with Resume Capability:**

```python
@router.get("/sessions/{session_id}/stream")
async def stream_session(
    session_id: str,
    last_message_id: Optional[str] = None,  # For resume
    session_lifecycle: SessionLifecycleManager = Depends(get_lifecycle_manager)
):
    """
    Stream conversation with Server-Sent Events

    Supports resumption via last_message_id parameter
    """

    async def event_generator():
        try:
            # Check if resuming
            if last_message_id:
                # Send missed messages first
                missed = await session_lifecycle.get_messages_after(
                    session_id, last_message_id
                )

                for msg in missed:
                    yield {
                        "event": "message",
                        "data": msg.json(),
                        "id": msg.message_id,
                        "retry": 10000
                    }

            # Stream new messages
            async for message in session_lifecycle.start_session(
                session_id,
                user_question  # Retrieved from session state
            ):
                yield {
                    "event": "message",
                    "data": message.json(),
                    "id": message.message_id,
                    "retry": 10000
                }

            # Completion event
            stats = await session_lifecycle.get_session_stats(session_id)
            yield {
                "event": "complete",
                "data": json.dumps({
                    "status": "completed",
                    "stats": stats.dict()
                })
            }

        except SessionNotFoundError:
            yield {
                "event": "error",
                "data": json.dumps({
                    "error": "session_not_found",
                    "message": f"Session {session_id} not found"
                })
            }
        except SessionLockedError:
            yield {
                "event": "error",
                "data": json.dumps({
                    "error": "session_locked",
                    "message": "Session already streaming"
                })
            }
        except Exception as e:
            logger.error(
                "stream_failed",
                session_id=session_id,
                error=str(e),
                exc_info=True
            )
            yield {
                "event": "error",
                "data": json.dumps({
                    "error": "stream_failed",
                    "message": str(e)
                })
            }

    return EventSourceResponse(event_generator())
```

---

## Technology Stack

### Revised Technology Choices

#### Backend

| Component | Technology | Change Reason |
|-----------|-----------|---------------|
| **Session Store** | Redis 7.0+ | **NEW** - Distributed session state |
| **Message Queue** | Redis Streams | **NEW** - Async conversation processing |
| **Object Storage** | MinIO (S3-compatible) | **NEW** - Export storage |
| **File Watching** | watchfiles | **NEW** - Hot-reload personas |
| **Circuit Breaker** | pybreaker | **NEW** - LLM API resilience |
| **Validation** | pydantic + jsonschema | **ENHANCED** - Schema validation |
| **Async I/O** | aiofiles | **NEW** - Non-blocking file operations |

#### Infrastructure

| Component | Technology | Change Reason |
|-----------|-----------|---------------|
| **Redis** | Redis 7.0+ | Session state, caching, message queue |
| **MinIO** | MinIO (self-hosted) | S3-compatible object storage |
| **Health Checks** | Docker healthcheck + FastAPI health endpoint | Proper orchestration |

---

## Deployment Architecture

### Refined Docker Compose

```yaml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      backend:
        condition: service_healthy
      frontend:
        condition: service_started
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    environment:
      - VITE_API_URL=/api
    depends_on:
      - backend
    restart: unless-stopped

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: >
      gunicorn app.main:app
      --workers 4
      --worker-class uvicorn.workers.UvicornWorker
      --bind 0.0.0.0:8000
      --timeout 120
      --graceful-timeout 30
      --max-requests 1000
      --max-requests-jitter 100
    environment:
      - MONGODB_URL=mongodb://mongodb:27017
      - REDIS_URL=redis://redis:6379/0
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=${MINIO_ACCESS_KEY}
      - MINIO_SECRET_KEY=${MINIO_SECRET_KEY}
      - LOG_LEVEL=INFO
      - ENVIRONMENT=production
    depends_on:
      mongodb:
        condition: service_healthy
      redis:
        condition: service_healthy
      minio:
        condition: service_healthy
    volumes:
      - ./personas:/app/personas:ro
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    restart: unless-stopped
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G

  mongodb:
    image: mongo:7.0
    environment:
      - MONGO_INITDB_DATABASE=agent_council
    volumes:
      - mongodb_data:/data/db
      - ./mongodb/init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD", "mongosh", "--eval", "db.adminCommand('ping')"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 20s
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: >
      redis-server
      --maxmemory 512mb
      --maxmemory-policy allkeys-lru
      --appendonly yes
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      - MINIO_ROOT_USER=${MINIO_ACCESS_KEY}
      - MINIO_ROOT_PASSWORD=${MINIO_SECRET_KEY}
    volumes:
      - minio_data:/data
    ports:
      - "9000:9000"
      - "9001:9001"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 30s
      timeout: 20s
      retries: 3
    restart: unless-stopped

  # Background worker for cleanup tasks
  worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: python -m app.worker
    environment:
      - MONGODB_URL=mongodb://mongodb:27017
      - REDIS_URL=redis://redis:6379/0
      - LOG_LEVEL=INFO
    depends_on:
      - mongodb
      - redis
    restart: unless-stopped

volumes:
  mongodb_data:
  redis_data:
  minio_data:
```

---

## Security & Reliability

### Circuit Breaker for LLM Calls

```python
from pybreaker import CircuitBreaker, CircuitBreakerError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

class LLMClientPool:
    """Connection pool with circuit breaker and retry logic"""

    def __init__(self, config: Settings):
        self.config = config

        # Circuit breaker for OpenRouter
        self.circuit_breaker = CircuitBreaker(
            fail_max=5,
            timeout_duration=60,
            exclude=[HTTPException],
            listeners=[self._on_circuit_open, self._on_circuit_close]
        )

        self._clients: dict[str, OpenAIChatCompletionClient] = {}

    def _on_circuit_open(self):
        logger.error("circuit_breaker_opened", service="openrouter")
        # Send alert

    def _on_circuit_close(self):
        logger.info("circuit_breaker_closed", service="openrouter")

    def get_client(self, model: str) -> OpenAIChatCompletionClient:
        """Get or create model client"""
        if model not in self._clients:
            self._clients[model] = OpenAIChatCompletionClient(
                model=model,
                api_key=self.config.openrouter_api_key,
                base_url=self.config.openrouter_base_url,
                timeout=30.0,
                max_retries=0  # We handle retries ourselves
            )

        return self._clients[model]

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
        before_sleep=lambda retry_state: logger.warning(
            "llm_call_retry",
            attempt=retry_state.attempt_number,
            error=str(retry_state.outcome.exception())
        )
    )
    async def call_llm(
        self,
        model: str,
        messages: List[dict],
        **kwargs
    ) -> dict:
        """
        Call LLM with circuit breaker and retry logic

        Raises:
            CircuitBreakerError: When circuit is open
            LLMCallError: When all retries exhausted
        """
        client = self.get_client(model)

        try:
            # Call through circuit breaker
            response = await self.circuit_breaker.call_async(
                client.create,
                messages=messages,
                **kwargs
            )

            return response

        except CircuitBreakerError:
            logger.error("llm_circuit_open", model=model)
            # Fallback to cheaper/faster model
            if model != self.config.fallback_model:
                logger.info("llm_fallback_triggered", fallback_model=self.config.fallback_model)
                return await self.call_llm(
                    self.config.fallback_model,
                    messages,
                    **kwargs
                )
            raise

        except Exception as e:
            logger.error(
                "llm_call_failed",
                model=model,
                error=str(e),
                exc_info=True
            )
            raise LLMCallError(f"LLM call failed: {str(e)}") from e
```

### Resource Limits & Monitoring

```python
class ResourceLimitMiddleware:
    """Enforce resource limits per session"""

    async def __call__(
        self,
        request: Request,
        call_next
    ):
        session_id = request.path_params.get('session_id')

        if session_id:
            state = await session_state_manager.get_state(session_id)

            # Check limits
            if state.total_tokens >= state.config.max_tokens:
                raise HTTPException(
                    status_code=429,
                    detail="Token limit exceeded"
                )

            if state.total_cost >= state.config.max_cost:
                raise HTTPException(
                    status_code=429,
                    detail="Cost limit exceeded"
                )

            duration = (datetime.utcnow() - state.started_at).total_seconds()
            if duration >= state.config.max_duration_seconds:
                raise HTTPException(
                    status_code=429,
                    detail="Time limit exceeded"
                )

        response = await call_next(request)
        return response
```

---

## Performance & Scalability

### Load Testing Targets

```python
# locustfile.py
from locust import HttpUser, task, between

class AgentCouncilUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        """Create session on user start"""
        response = self.client.post("/api/v1/sessions", json={
            "council_id": "jedi_council",
            "moderator_id": "markus_lanz",
            "user_question": "Should I switch careers?",
            "config": {
                "max_messages": 10,
                "max_tokens": 4000
            }
        })
        self.session_id = response.json()["session_id"]

    @task
    def stream_conversation(self):
        """Stream conversation"""
        with self.client.get(
            f"/api/v1/sessions/{self.session_id}/stream",
            stream=True,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                # Consume stream
                for line in response.iter_lines():
                    if line:
                        pass
                response.success()
            else:
                response.failure(f"Failed with status {response.status_code}")

# Performance targets
# - 100 concurrent users
# - < 5% error rate
# - P95 latency < 5s for stream start
# - P99 latency < 10s for stream start
```

---

## Implementation Roadmap

### Phase 1: Foundation (Week 1-2)

**Week 1:**
- [ ] Set up refined project structure
- [ ] Implement Redis session state management
- [ ] Create persona loading service with validation
- [ ] Implement MongoDB schema with individual messages
- [ ] Set up basic monitoring and logging

**Week 2:**
- [ ] Implement session lifecycle manager
- [ ] Create LLM client pool with circuit breaker
- [ ] Implement retry logic and error handling
- [ ] Set up background worker for cleanup
- [ ] Write unit tests for core components

### Phase 2: API Implementation (Week 3-4)

**Week 3:**
- [ ] Implement session creation endpoint
- [ ] Implement SSE streaming with resume capability
- [ ] Implement session status endpoints
- [ ] Add rate limiting middleware
- [ ] Add resource limit checks

**Week 4:**
- [ ] Implement message history endpoints
- [ ] Implement export functionality
- [ ] Add comprehensive error handling
- [ ] Integration tests for API
- [ ] API documentation (OpenAPI)

### Phase 3: Frontend & Integration (Week 5-6)

**Week 5:**
- [ ] React frontend setup with TypeScript
- [ ] Council and moderator selection UI
- [ ] SSE client with reconnection logic
- [ ] Real-time conversation display
- [ ] Error handling and user feedback

**Week 6:**
- [ ] Session configuration panel
- [ ] Export functionality
- [ ] Responsive design
- [ ] E2E testing
- [ ] Performance optimization

### Phase 4: Production Readiness (Week 7-8)

**Week 7:**
- [ ] Docker Compose setup with all services
- [ ] Health checks for all components
- [ ] Monitoring dashboards
- [ ] Load testing
- [ ] Security audit

**Week 8:**
- [ ] Documentation
- [ ] Deployment guide
- [ ] Runbook for operations
- [ ] Performance tuning
- [ ] Launch preparation

---

## Conclusion

This refined architecture addresses all critical production concerns:

✅ **Horizontal Scalability**: Redis-backed sessions enable multi-instance deployment
✅ **Reliability**: Circuit breakers, retries, and graceful degradation
✅ **State Management**: Distributed locks prevent race conditions
✅ **Resource Control**: Per-session limits prevent runaway costs
✅ **Observability**: Comprehensive logging and monitoring from day one
✅ **Maintainability**: Hot-reload personas, proper cleanup, clear error handling
✅ **Performance**: Individual message documents, caching, async I/O

The architecture is now production-ready while maintaining the POC's core functionality.
