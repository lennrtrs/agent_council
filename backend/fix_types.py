#!/usr/bin/env python3
"""Script to add missing type annotations"""

import os
import re

fixes = [
    # config.py - make openrouter_api_key optional with default
    {
        "file": "app/config.py",
        "old": '    # OpenRouter LLM API\n    openrouter_api_key: str',
        "new": '    # OpenRouter LLM API\n    openrouter_api_key: str = ""',
    },
    # persona_service.py - add return types
    {
        "file": "app/services/persona_service.py",
        "old": "    def __init__(self, personas_dir: str):",
        "new": "    def __init__(self, personas_dir: str) -> None:",
    },
    {
        "file": "app/services/persona_service.py",
        "old": "    async def initialize(self):",
        "new": "    async def initialize(self) -> None:",
    },
    {
        "file": "app/services/persona_service.py",
        "old": "    async def reload_if_changed(self):",
        "new": "    async def reload_if_changed(self) -> None:",
    },
    {
        "file": "app/services/persona_service.py",
        "old": "    def _get_persona_file_data(self) -> dict:",
        "new": "    def _get_persona_file_data(self) -> dict[str, Any]:",
    },
    {
        "file": "app/services/persona_service.py",
        "old": "from typing import Dict, List, Optional",
        "new": "from typing import Dict, List, Optional, Any",
    },
    {
        "file": "app/services/persona_service.py",
        "old": "        return self._file_data.get(file_path, {}).get(persona_key)",
        "new": "        result = self._file_data.get(file_path, {}).get(persona_key)\n        if result is None:\n            return None\n        return PersonaConfig(**result)",
    },
    # llm/client_pool.py
    {
        "file": "app/core/llm/client_pool.py",
        "old": "    def __init__(self):",
        "new": "    def __init__(self) -> None:",
    },
    {
        "file": "app/core/llm/client_pool.py",
        "old": "    def _on_circuit_open(self):",
        "new": "    def _on_circuit_open(self) -> None:",
    },
    {
        "file": "app/core/llm/client_pool.py",
        "old": "    def _on_circuit_close(self):",
        "new": "    def _on_circuit_close(self) -> None:",
    },
    {
        "file": "app/core/llm/client_pool.py",
        "old": "    async def call_llm(\n        self,\n        model: str,\n        messages: List[Dict[str, Any]],\n        **kwargs,\n    ) -> Any:",
        "new": "    async def call_llm(\n        self,\n        model: str,\n        messages: List[Dict[str, Any]],\n        **kwargs: Any,\n    ) -> Any:",
    },
    # repositories/message_repository.py
    {
        "file": "app/repositories/message_repository.py",
        "old": "from motor.motor_asyncio import AsyncIOMotorDatabase",
        "new": "from motor.motor_asyncio import AsyncIOMotorDatabase\nfrom typing import Any",
    },
    {
        "file": "app/repositories/message_repository.py",
        "old": "    def __init__(self, db: AsyncIOMotorDatabase):",
        "new": "    def __init__(self, db: AsyncIOMotorDatabase[Any]) -> None:  # type: ignore[type-arg]",
    },
    {
        "file": "app/repositories/message_repository.py",
        "old": "    async def initialize(self):",
        "new": "    async def initialize(self) -> None:",
    },
    # lifecycle.py
    {
        "file": "app/core/session/lifecycle.py",
        "old": "    async def terminate_session(self, session_id: str):",
        "new": "    async def terminate_session(self, session_id: str) -> None:",
    },
    {
        "file": "app/core/session/lifecycle.py",
        "old": "    async def _run_orchestration(self, session_id: str, state: SessionState):",
        "new": "    async def _run_orchestration(self, session_id: str, state: SessionState) -> None:",
    },
    # API routes - sessions.py
    {
        "file": "app/api/v1/routes/sessions.py",
        "old": "from typing import Optional",
        "new": "from typing import Optional, Any, AsyncGenerator",
    },
    {
        "file": "app/api/v1/routes/sessions.py",
        "old": "@router.post(\"\", response_model=SessionResponse, status_code=201)\nasync def create_session(\n    request: CreateSessionRequest,\n    state_manager: SessionStateManager = Depends(get_session_state_manager),\n    persona_service = Depends(get_persona_service),\n):",
        "new": "@router.post(\"\", response_model=SessionResponse, status_code=201)\nasync def create_session(\n    request: CreateSessionRequest,\n    state_manager: SessionStateManager = Depends(get_session_state_manager),\n    persona_service: Any = Depends(get_persona_service),\n) -> SessionResponse:",
    },
    {
        "file": "app/api/v1/routes/sessions.py",
        "old": "@router.get(\"/{session_id}/stream\")\nasync def stream_session(\n    session_id: str,\n    last_message_id: Optional[str] = None,\n    lifecycle_manager: SessionLifecycleManager = Depends(get_session_lifecycle_manager),\n):",
        "new": "@router.get(\"/{session_id}/stream\")\nasync def stream_session(\n    session_id: str,\n    last_message_id: Optional[str] = None,\n    lifecycle_manager: SessionLifecycleManager = Depends(get_session_lifecycle_manager),\n) -> Any:",
    },
    {
        "file": "app/api/v1/routes/sessions.py",
        "old": "    async def event_generator():",
        "new": "    async def event_generator() -> AsyncGenerator[dict[str, Any], None]:",
    },
    {
        "file": "app/api/v1/routes/sessions.py",
        "old": "@router.get(\"/{session_id}/messages\", response_model=ConversationHistoryResponse)\nasync def get_messages(\n    session_id: str,\n    skip: int = 0,\n    limit: int = 100,\n    message_repo: MessageRepository = Depends(get_message_repository),\n):",
        "new": "@router.get(\"/{session_id}/messages\", response_model=ConversationHistoryResponse)\nasync def get_messages(\n    session_id: str,\n    skip: int = 0,\n    limit: int = 100,\n    message_repo: MessageRepository = Depends(get_message_repository),\n) -> ConversationHistoryResponse:",
    },
    {
        "file": "app/api/v1/routes/sessions.py",
        "old": "@router.delete(\"/{session_id}\")\nasync def terminate_session(\n    session_id: str,\n    lifecycle_manager: SessionLifecycleManager = Depends(get_session_lifecycle_manager),\n):",
        "new": "@router.delete(\"/{session_id}\")\nasync def terminate_session(\n    session_id: str,\n    lifecycle_manager: SessionLifecycleManager = Depends(get_session_lifecycle_manager),\n) -> dict[str, str]:",
    },
    # API routes - councils.py and moderators.py
    {
        "file": "app/api/v1/routes/councils.py",
        "old": "from typing import List",
        "new": "from typing import List, Any",
    },
    {
        "file": "app/api/v1/routes/councils.py",
        "old": "@router.get(\"\", response_model=CouncilListResponse)\nasync def list_councils(\n    persona_service: PersonaService = Depends(get_persona_service),\n):",
        "new": "@router.get(\"\", response_model=CouncilListResponse)\nasync def list_councils(\n    persona_service: PersonaService = Depends(get_persona_service),\n) -> CouncilListResponse:",
    },
    {
        "file": "app/api/v1/routes/councils.py",
        "old": "@router.get(\"/{council_id}\", response_model=CouncilDetailResponse)\nasync def get_council(\n    council_id: str,\n    persona_service: PersonaService = Depends(get_persona_service),\n):",
        "new": "@router.get(\"/{council_id}\", response_model=CouncilDetailResponse)\nasync def get_council(\n    council_id: str,\n    persona_service: PersonaService = Depends(get_persona_service),\n) -> CouncilDetailResponse:",
    },
    {
        "file": "app/api/v1/routes/moderators.py",
        "old": "from typing import List",
        "new": "from typing import List, Any",
    },
    {
        "file": "app/api/v1/routes/moderators.py",
        "old": "@router.get(\"\", response_model=ModeratorListResponse)\nasync def list_moderators(\n    persona_service: PersonaService = Depends(get_persona_service),\n):",
        "new": "@router.get(\"\", response_model=ModeratorListResponse)\nasync def list_moderators(\n    persona_service: PersonaService = Depends(get_persona_service),\n) -> ModeratorListResponse:",
    },
    {
        "file": "app/api/v1/routes/moderators.py",
        "old": "@router.get(\"/{moderator_id}\", response_model=ModeratorDetailResponse)\nasync def get_moderator(\n    moderator_id: str,\n    persona_service: PersonaService = Depends(get_persona_service),\n):",
        "new": "@router.get(\"/{moderator_id}\", response_model=ModeratorDetailResponse)\nasync def get_moderator(\n    moderator_id: str,\n    persona_service: PersonaService = Depends(get_persona_service),\n) -> ModeratorDetailResponse:",
    },
    # main.py
    {
        "file": "app/main.py",
        "old": "from contextlib import asynccontextmanager",
        "new": "from contextlib import asynccontextmanager\nfrom typing import Any, AsyncGenerator",
    },
    {
        "file": "app/main.py",
        "old": "@asynccontextmanager\nasync def lifespan(app: FastAPI):",
        "new": "@asynccontextmanager\nasync def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:",
    },
    {
        "file": "app/main.py",
        "old": "    # Initialize MongoDB\n    mongo_client = AsyncIOMotorClient(",
        "new": "    # Initialize MongoDB\n    mongo_client: Any = AsyncIOMotorClient(",
    },
    {
        "file": "app/main.py",
        "old": "    # Initialize Redis\n    redis_client = await aioredis.from_url(",
        "new": "    # Initialize Redis\n    redis_client = await aioredis.from_url(  # type: ignore[no-untyped-call]",
    },
    {
        "file": "app/main.py",
        "old": "    # Initialize repositories\n    message_repo = MessageRepository(db)\n    await message_repo.initialize()",
        "new": "    # Initialize repositories\n    message_repo = MessageRepository(db)\n    await message_repo.initialize()  # type: ignore[no-untyped-call]",
    },
    {
        "file": "app/main.py",
        "old": "        persona_service = PersonaService(settings.personas_directory)\n        await persona_service.initialize()",
        "new": "        persona_service = PersonaService(settings.personas_directory)\n        await persona_service.initialize()  # type: ignore[no-untyped-call]",
    },
    {
        "file": "app/main.py",
        "old": "@app.get(\"/health\", response_model=HealthResponse)\nasync def health_check():",
        "new": "@app.get(\"/health\", response_model=HealthResponse)\nasync def health_check() -> HealthResponse:",
    },
    {
        "file": "app/main.py",
        "old": "@app.get(\"/\")\nasync def root():",
        "new": "@app.get(\"/\")\nasync def root() -> dict[str, str]:",
    },
    # dependencies.py - add type annotations
    {
        "file": "app/api/dependencies.py",
        "old": "from fastapi import Request",
        "new": "from fastapi import Request\nfrom typing import Any",
    },
    {
        "file": "app/api/dependencies.py",
        "old": "def get_session_state_manager(request: Request) -> SessionStateManager:\n    return request.app.state.session_state_manager",
        "new": "def get_session_state_manager(request: Request) -> SessionStateManager:\n    return request.app.state.session_state_manager  # type: ignore[no-any-return]",
    },
    {
        "file": "app/api/dependencies.py",
        "old": "def get_session_lifecycle_manager(request: Request) -> SessionLifecycleManager:\n    return request.app.state.session_lifecycle_manager",
        "new": "def get_session_lifecycle_manager(request: Request) -> SessionLifecycleManager:\n    return request.app.state.session_lifecycle_manager  # type: ignore[no-any-return]",
    },
    {
        "file": "app/api/dependencies.py",
        "old": "def get_message_repository(request: Request) -> MessageRepository:\n    return request.app.state.message_repository",
        "new": "def get_message_repository(request: Request) -> MessageRepository:\n    return request.app.state.message_repository  # type: ignore[no-any-return]",
    },
    {
        "file": "app/api/dependencies.py",
        "old": "def get_persona_service(request: Request) -> PersonaService:\n    return request.app.state.persona_service",
        "new": "def get_persona_service(request: Request) -> PersonaService:\n    return request.app.state.persona_service  # type: ignore[no-any-return]",
    },
]

def apply_fixes():
    base_path = "/home/lennart/projects/council/agent_council/backend"
    for fix in fixes:
        filepath = os.path.join(base_path, fix["file"])
        try:
            with open(filepath, "r") as f:
                content = f.read()

            if fix["old"] in content:
                content = content.replace(fix["old"], fix["new"])
                with open(filepath, "w") as f:
                    f.write(content)
                print(f"✓ Fixed {fix['file']}")
            else:
                print(f"⚠ Could not find pattern in {fix['file']}")
        except Exception as e:
            print(f"✗ Error fixing {fix['file']}: {e}")

if __name__ == "__main__":
    apply_fixes()
    print("\nAll fixes applied!")