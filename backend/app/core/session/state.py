"""Redis-backed session state management"""
import json
import uuid
from datetime import datetime, timedelta
from typing import Optional, Any
import redis.asyncio as aioredis
import structlog

from app.models.domain.session import SessionState, SessionStatus, SessionConfig
from app.utils.errors import (
    SessionNotFoundError,
    SessionAlreadyExistsError,
    SessionLockedError,
)

logger = structlog.get_logger()


class SessionStateManager:
    """Redis-backed session state management with atomic operations"""

    def __init__(self, redis_client: aioredis.Redis, session_ttl: int = 3600):
        self.redis = redis_client
        self.session_ttl = session_ttl

    async def create_session(
        self,
        session_id: str,
        council_id: str,
        moderator_id: str,
        user_question: str,
        config: SessionConfig,
    ) -> SessionState:
        """Create new session with atomic operation"""
        now = datetime.utcnow()
        state = SessionState(
            session_id=session_id,
            status=SessionStatus.INITIALIZING,
            council_id=council_id,
            moderator_id=moderator_id,
            user_question=user_question,
            config=config,
            created_at=now,
            expires_at=now + timedelta(seconds=self.session_ttl),
        )

        key = f"session:{session_id}"

        # Atomic set if not exists
        success = await self.redis.set(
            key,
            self._serialize(state),
            ex=self.session_ttl,
            nx=True,  # Only set if doesn't exist
        )

        if not success:
            raise SessionAlreadyExistsError(session_id)

        logger.info(
            "session_created",
            session_id=session_id,
            council_id=council_id,
            moderator_id=moderator_id,
        )

        return state

    async def get_state(self, session_id: str) -> SessionState:
        """Get session state"""
        key = f"session:{session_id}"
        data = await self.redis.get(key)

        if not data:
            raise SessionNotFoundError(session_id)

        return self._deserialize(data)

    async def update_state(self, session_id: str, **updates: Any) -> SessionState:
        """Atomic state update using optimistic locking"""
        key = f"session:{session_id}"
        max_retries = 5

        for attempt in range(max_retries):
            try:
                # Watch key for changes
                async with self.redis.pipeline(transaction=True) as pipe:
                    await pipe.watch(key)

                    # Get current state
                    current_data = await self.redis.get(key)
                    if not current_data:
                        raise SessionNotFoundError(session_id)

                    state = self._deserialize(current_data)

                    # Apply updates
                    for field, value in updates.items():
                        if hasattr(state, field):
                            setattr(state, field, value)

                    # Update with transaction
                    pipe.multi()  # type: ignore[no-untyped-call]
                    pipe.set(key, self._serialize(state), ex=self.session_ttl)
                    await pipe.execute()

                    logger.debug(
                        "session_state_updated",
                        session_id=session_id,
                        updates=list(updates.keys()),
                    )

                    return state

            except aioredis.WatchError:
                # Retry if concurrent modification detected
                if attempt == max_retries - 1:
                    raise
                continue

        raise Exception(f"Failed to update session {session_id} after {max_retries} retries")

    async def acquire_lock(self, session_id: str, timeout: int = 30) -> Optional[str]:
        """Acquire distributed lock on session"""
        lock_token = str(uuid.uuid4())
        lock_key = f"session:{session_id}:lock"

        success = await self.redis.set(
            lock_key,
            lock_token,
            ex=timeout,
            nx=True,
        )

        if success:
            logger.debug("session_lock_acquired", session_id=session_id, lock_token=lock_token)
            return lock_token
        else:
            logger.warning("session_lock_failed", session_id=session_id)
            return None

    async def release_lock(self, session_id: str, lock_token: str) -> bool:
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

        result = await self.redis.eval(lua_script, 1, lock_key, lock_token)  # type: ignore[misc]
        released = bool(result == 1)

        if released:
            logger.debug("session_lock_released", session_id=session_id)
        else:
            logger.warning("session_lock_release_failed", session_id=session_id)

        return released

    async def increment_counters(
        self,
        session_id: str,
        messages: int = 0,
        tokens: int = 0,
        cost: float = 0.0,
    ) -> None:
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

    async def delete_session(self, session_id: str) -> None:
        """Delete session and related keys"""
        keys = [
            f"session:{session_id}",
            f"session:{session_id}:lock",
            f"session:{session_id}:counters",
        ]
        await self.redis.delete(*keys)
        logger.info("session_deleted", session_id=session_id)

    def _serialize(self, state: SessionState) -> str:
        """Serialize state to JSON"""
        return state.model_dump_json()

    def _deserialize(self, data: bytes) -> SessionState:
        """Deserialize JSON to state"""
        return SessionState.model_validate_json(data)
