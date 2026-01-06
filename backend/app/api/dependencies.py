"""Dependency injection for API routes"""
from fastapi import Request
from typing import Any

from app.core.session.state import SessionStateManager
from app.core.session.lifecycle import SessionLifecycleManager
from app.repositories.message_repository import MessageRepository
from app.services.persona_service import PersonaService


def get_session_state_manager(request: Request) -> SessionStateManager:
    """Get session state manager from app state"""
    return request.app.state.session_state_manager  # type: ignore[no-any-return]


def get_session_lifecycle_manager(request: Request) -> SessionLifecycleManager:
    """Get session lifecycle manager from app state"""
    return request.app.state.session_lifecycle_manager  # type: ignore[no-any-return]


def get_message_repository(request: Request) -> MessageRepository:
    """Get message repository from app state"""
    return request.app.state.message_repository  # type: ignore[no-any-return]


def get_persona_service(request: Request) -> PersonaService:
    """Get persona service from app state"""
    return request.app.state.persona_service  # type: ignore[no-any-return]
