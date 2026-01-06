"""Session API routes"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sse_starlette.sse import EventSourceResponse
from typing import Optional, Any, AsyncGenerator
import structlog
import json

from app.schemas.requests import CreateSessionRequest
from app.schemas.responses import SessionResponse, ConversationHistoryResponse, MessageResponse
from app.models.domain.session import SessionConfig
from app.core.session.state import SessionStateManager
from app.core.session.lifecycle import SessionLifecycleManager
from app.repositories.message_repository import MessageRepository
from app.api.dependencies import (
    get_session_state_manager,
    get_session_lifecycle_manager,
    get_message_repository,
    get_persona_service,
)
from app.utils.errors import (
    CouncilNotFoundError,
    ModeratorNotFoundError,
    SessionNotFoundError,
    SessionLockedError,
)

logger = structlog.get_logger()
router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    request: CreateSessionRequest,
    state_manager: SessionStateManager = Depends(get_session_state_manager),
    persona_service: Any = Depends(get_persona_service),
) -> SessionResponse:
    """Create a new conversation session"""
    session_id = str(uuid.uuid4())

    logger.info(
        "create_session_request",
        session_id=session_id,
        council_id=request.council_id,
        moderator_id=request.moderator_id,
    )

    try:
        # Validate council and moderator exist
        persona_service.get_council(request.council_id)
        persona_service.get_moderator(request.moderator_id)

        # Create session state
        config = request.config or SessionConfig()

        state = await state_manager.create_session(
            session_id=session_id,
            council_id=request.council_id,
            moderator_id=request.moderator_id,
            user_question=request.user_question,
            config=config,
        )

        return SessionResponse(
            session_id=state.session_id,
            status=state.status,
            created_at=state.created_at,
            stream_url=f"/api/v1/sessions/{state.session_id}/stream",
        )

    except CouncilNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ModeratorNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("create_session_failed", session_id=session_id, error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to create session")


@router.get("/{session_id}/stream")
async def stream_session(
    session_id: str,
    last_message_id: Optional[str] = None,
    lifecycle_manager: SessionLifecycleManager = Depends(get_session_lifecycle_manager),
) -> Any:
    """
    Stream conversation with Server-Sent Events

    Supports resumption via last_message_id parameter
    """

    async def event_generator() -> AsyncGenerator[dict[str, Any], None]:
        try:
            # Check if resuming
            if last_message_id:
                logger.info(
                    "resuming_stream",
                    session_id=session_id,
                    last_message_id=last_message_id,
                )

                # Send missed messages first
                missed = await lifecycle_manager.get_messages_after(session_id, last_message_id)

                for msg in missed:
                    yield {
                        "event": "message",
                        "data": msg.model_dump_json(),
                        "id": msg.message_id,
                        "retry": 10000,
                    }

            # Stream new messages
            async for message in lifecycle_manager.start_session(session_id):
                yield {
                    "event": "message",
                    "data": message.model_dump_json(),
                    "id": message.message_id,
                    "retry": 10000,
                }

            # Completion event
            yield {
                "event": "complete",
                "data": json.dumps({"status": "completed"}),
            }

        except SessionNotFoundError:
            yield {
                "event": "error",
                "data": json.dumps(
                    {
                        "error": "session_not_found",
                        "message": f"Session {session_id} not found",
                    }
                ),
            }
        except SessionLockedError:
            yield {
                "event": "error",
                "data": json.dumps(
                    {"error": "session_locked", "message": "Session already streaming"}
                ),
            }
        except Exception as e:
            logger.error("stream_failed", session_id=session_id, error=str(e), exc_info=True)
            yield {
                "event": "error",
                "data": json.dumps({"error": "stream_failed", "message": str(e)}),
            }

    return EventSourceResponse(event_generator())


@router.get("/{session_id}/messages", response_model=ConversationHistoryResponse)
async def get_messages(
    session_id: str,
    skip: int = 0,
    limit: int = 100,
    message_repo: MessageRepository = Depends(get_message_repository),
) -> ConversationHistoryResponse:
    """Get conversation history"""
    messages = await message_repo.get_messages(session_id, skip=skip, limit=limit)
    total = await message_repo.get_message_count(session_id)

    return ConversationHistoryResponse(
        session_id=session_id,
        messages=[MessageResponse.from_message(m) for m in messages],
        total_messages=total,
        total_tokens=sum(m.tokens_used or 0 for m in messages),
    )


@router.delete("/{session_id}")
async def terminate_session(
    session_id: str,
    lifecycle_manager: SessionLifecycleManager = Depends(get_session_lifecycle_manager),
) -> dict[str, str]:
    """Terminate an active session"""
    try:
        await lifecycle_manager.terminate_session(session_id)
        return {"status": "terminated"}
    except SessionNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("terminate_failed", session_id=session_id, error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to terminate session")
