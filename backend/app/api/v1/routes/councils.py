"""Council API routes"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Any
import structlog

from app.schemas.responses import CouncilListResponse, CouncilResponse
from app.services.persona_service import PersonaService
from app.api.dependencies import get_persona_service
from app.utils.errors import CouncilNotFoundError

logger = structlog.get_logger()
router = APIRouter(prefix="/councils", tags=["councils"])


@router.get("", response_model=CouncilListResponse)
async def list_councils(
    persona_service: PersonaService = Depends(get_persona_service),
) -> CouncilListResponse:
    """List all available councils"""
    councils = persona_service.list_councils()

    return CouncilListResponse(
        councils=[CouncilResponse.from_council(c) for c in councils]
    )


@router.get("/{council_id}", response_model=CouncilResponse)
async def get_council(
    council_id: str,
    persona_service: PersonaService = Depends(get_persona_service),
) -> CouncilResponse:
    """Get detailed council information"""
    try:
        council = persona_service.get_council(council_id)
        return CouncilResponse.from_council(council)
    except CouncilNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
