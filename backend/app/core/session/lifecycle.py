"""Session lifecycle management"""
from typing import AsyncIterator, Dict, List, Any
from datetime import datetime
import structlog

from app.core.session.state import SessionStateManager
from app.core.agents.orchestrator import AgentOrchestrator
from app.repositories.message_repository import MessageRepository
from app.services.persona_service import PersonaService
from app.models.domain.message import AgentMessage
from app.models.domain.session import SessionState, SessionStatus
from app.utils.errors import SessionLockedError, SessionNotFoundError

logger = structlog.get_logger()


class SessionLifecycleManager:
    """Manages complete session lifecycle with proper cleanup"""

    def __init__(
        self,
        state_manager: SessionStateManager,
        message_repo: MessageRepository,
        persona_service: PersonaService,
    ):
        self.state_manager = state_manager
        self.message_repo = message_repo
        self.persona_service = persona_service
        self._active_orchestrators: Dict[str, AgentOrchestrator] = {}

    async def start_session(self, session_id: str) -> AsyncIterator[AgentMessage]:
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
        state = None

        try:
            # 1. Acquire session lock
            lock_token = await self.state_manager.acquire_lock(session_id, timeout=300)
            if not lock_token:
                raise SessionLockedError(session_id)

            # 2. Get session state
            state = await self.state_manager.get_state(session_id)

            # 3. Update state to STREAMING
            state = await self.state_manager.update_state(
                session_id,
                status=SessionStatus.STREAMING,
                started_at=datetime.utcnow(),
            )

            # 4. Create orchestrator
            orchestrator = AgentOrchestrator(
                session_id=session_id,
                council_id=state.council_id,
                moderator_id=state.moderator_id,
                config=state.config,
                persona_service=self.persona_service,
            )

            await orchestrator.initialize()
            self._active_orchestrators[session_id] = orchestrator

            # 5. Stream conversation with message persistence
            async for message in orchestrator.run_conversation(task=state.user_question):
                # Persist message immediately
                await self.message_repo.save_message(message)

                # Update state counters
                await self.state_manager.increment_counters(
                    session_id,
                    messages=1,
                    tokens=message.tokens_used or 0,
                    cost=message.cost or 0.0,
                )

                # Update current state
                await self.state_manager.update_state(
                    session_id,
                    last_message_id=message.message_id,
                    current_speaker=message.source,
                )

                yield message

            # 6. Mark as completed
            await self.state_manager.update_state(
                session_id,
                status=SessionStatus.COMPLETED,
                completed_at=datetime.utcnow(),
            )

            logger.info("session_completed", session_id=session_id)

        except Exception as e:
            logger.error(
                "session_failed",
                session_id=session_id,
                error=str(e),
                exc_info=True,
            )

            if state:
                await self.state_manager.update_state(
                    session_id,
                    status=SessionStatus.FAILED,
                    error_count=state.error_count + 1,
                    last_error=str(e),
                )

            raise

        finally:
            # 7. Cleanup
            if session_id in self._active_orchestrators:
                await self._active_orchestrators[session_id].cleanup()
                del self._active_orchestrators[session_id]

            if lock_token:
                await self.state_manager.release_lock(session_id, lock_token)

    async def get_messages_after(self, session_id: str, last_message_id: str) -> List[Any]:
        """Get messages after a specific message (for resume)"""
        return await self.message_repo.get_messages_after(session_id, last_message_id)

    async def terminate_session(self, session_id: str) -> None:
        """Terminate an active session"""
        # Update state
        await self.state_manager.update_state(
            session_id,
            status=SessionStatus.TERMINATED,
            completed_at=datetime.utcnow(),
        )

        # Cleanup orchestrator if active
        if session_id in self._active_orchestrators:
            await self._active_orchestrators[session_id].cleanup()
            del self._active_orchestrators[session_id]

        logger.info("session_terminated", session_id=session_id)
