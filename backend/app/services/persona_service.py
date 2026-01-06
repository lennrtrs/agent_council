"""Persona service for loading and managing councils and moderators"""
import hashlib
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
import aiofiles
import structlog

from app.models.domain.council import Council, Moderator, CouncilMember, PersonaConfig
from app.utils.errors import CouncilNotFoundError, ModeratorNotFoundError
from datetime import datetime

logger = structlog.get_logger()


class PersonaService:
    """Service for managing persona configurations"""

    def __init__(self, personas_directory: str = "personas"):
        self.personas_dir = Path(personas_directory)
        self._councils: Dict[str, Council] = {}
        self._moderators: Dict[str, Moderator] = {}
        self._persona_configs: Dict[str, Dict[str, PersonaConfig]] = {}

    async def initialize(self) -> None:
        """Load all personas on startup"""
        logger.info("initializing_persona_service", directory=str(self.personas_dir))

        # Load councils
        councils_dir = self.personas_dir / "councils"
        if councils_dir.exists():
            await self._load_councils(councils_dir)

        # Load moderators
        moderators_dir = self.personas_dir / "moderators"
        if moderators_dir.exists():
            await self._load_moderators(moderators_dir)

        # Validate that personas were loaded
        if len(self._councils) == 0:
            raise ValueError(
                f"No councils loaded from {councils_dir}. "
                "Check that YAML files exist and are properly formatted."
            )
        if len(self._moderators) == 0:
            raise ValueError(
                f"No moderators loaded from {moderators_dir}. "
                "Check that YAML files exist and are properly formatted."
            )

        logger.info(
            "persona_service_initialized",
            councils_count=len(self._councils),
            moderators_count=len(self._moderators),
        )

    async def _load_councils(self, councils_dir: Path) -> None:
        """Load all council YAML files"""
        for yaml_file in councils_dir.glob("*.yaml"):
            try:
                data = await self._load_yaml_file(yaml_file)
                file_hash = await self._calculate_file_hash(yaml_file)

                # Extract council ID from filename
                council_id = yaml_file.stem

                # Parse members
                members = []
                persona_configs = {}

                for key, value in data.items():
                    members.append(
                        CouncilMember(
                            agent_id=key,
                            name=value["name"],
                            persona_key=key,
                        )
                    )
                    persona_configs[key] = PersonaConfig(
                        name=value["name"],
                        system_message=value["system_message"],
                    )

                # Create council
                council = Council(
                    council_id=council_id,
                    name=f"Council of {council_id.replace('_', ' ').title()}",
                    description=f"Council loaded from {yaml_file.name}",
                    members=members,
                    source_file=str(yaml_file),
                    file_hash=file_hash,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )

                self._councils[council_id] = council
                self._persona_configs[str(yaml_file)] = persona_configs

                logger.info(
                    "council_loaded",
                    council_id=council_id,
                    members_count=len(members),
                )

            except Exception as e:
                logger.error(
                    "council_load_failed",
                    file=str(yaml_file),
                    error=str(e),
                    exc_info=True,
                )

    async def _load_moderators(self, moderators_dir: Path) -> None:
        """Load all moderator YAML files"""
        for yaml_file in moderators_dir.glob("*.yaml"):
            try:
                data = await self._load_yaml_file(yaml_file)
                file_hash = await self._calculate_file_hash(yaml_file)

                persona_configs = {}

                for key, value in data.items():
                    moderator = Moderator(
                        moderator_id=key,
                        name=value["name"],
                        description=value.get("system_message", "")[:200],
                        persona_key=key,
                        language=value.get("language"),
                        source_file=str(yaml_file),
                        file_hash=file_hash,
                        created_at=datetime.utcnow(),
                        updated_at=datetime.utcnow(),
                    )

                    self._moderators[key] = moderator
                    persona_configs[key] = PersonaConfig(
                        name=value["name"],
                        system_message=value["system_message"],
                    )

                self._persona_configs[str(yaml_file)] = persona_configs

                logger.info(
                    "moderators_loaded",
                    file=yaml_file.name,
                    count=len(data),
                )

            except Exception as e:
                logger.error(
                    "moderator_load_failed",
                    file=str(yaml_file),
                    error=str(e),
                    exc_info=True,
                )

    async def _load_yaml_file(self, file_path: Path) -> Dict[str, Any]:
        """Load YAML file asynchronously"""
        async with aiofiles.open(file_path, "r", encoding="utf-8") as f:
            content = await f.read()
            result: Dict[str, Any] = yaml.safe_load(content)
            return result

    async def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of file"""
        async with aiofiles.open(file_path, "rb") as f:
            content = await f.read()
            return hashlib.sha256(content).hexdigest()

    def get_council(self, council_id: str) -> Council:
        """Get council by ID"""
        council = self._councils.get(council_id)
        if not council:
            raise CouncilNotFoundError(council_id)
        return council

    def get_moderator(self, moderator_id: str) -> Moderator:
        """Get moderator by ID"""
        moderator = self._moderators.get(moderator_id)
        if not moderator:
            raise ModeratorNotFoundError(moderator_id)
        return moderator

    def list_councils(self) -> List[Council]:
        """List all councils"""
        return list(self._councils.values())

    def list_moderators(self) -> List[Moderator]:
        """List all moderators"""
        return list(self._moderators.values())

    def get_persona_config(self, source_file: str, persona_key: str) -> Optional[PersonaConfig]:
        """Get persona configuration"""
        file_configs = self._persona_configs.get(source_file, {})
        return file_configs.get(persona_key)
