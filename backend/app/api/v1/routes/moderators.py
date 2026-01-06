"""Moderator API routes"""
from fastapi import APIRouter, Depends, HTTPException
import structlog

from app.schemas.responses import ModeratorListResponse, ModeratorResponse
from app.services.persona_service import PersonaService
from app.api.dependencies import get_persona_service
from app.utils.errors import ModeratorNotFoundError

logger = structlog.get_logger()
router = APIRouter(prefix="/moderators", tags=["moderators"])


@router.get("", response_model=ModeratorListResponse)
async def list_moderators(
    persona_service: PersonaService = Depends(get_persona_service),
) -> ModeratorListResponse:
    """List all available moderators"""
    moderators = persona_service.list_moderators()

    return ModeratorListResponse(
        moderators=[ModeratorResponse.from_moderator(m) for m in moderators]
    )


@router.get("/{moderator_id}", response_model=ModeratorResponse)
async def get_moderator(
    moderator_id: str,
    persona_service: PersonaService = Depends(get_persona_service),
) -> ModeratorResponse:
    """Get detailed moderator information"""
    try:
        moderator = persona_service.get_moderator(moderator_id)
        return ModeratorResponse.from_moderator(moderator)
    except ModeratorNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
