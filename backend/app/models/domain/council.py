"""Council and moderator domain models"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class PersonaConfig(BaseModel):
    """Persona configuration from YAML"""
    name: str
    system_message: str


class CouncilMember(BaseModel):
    """Council member reference"""
    agent_id: str
    name: str
    persona_key: str


class Council(BaseModel):
    """Council domain model"""
    council_id: str
    name: str
    description: str
    members: List[CouncilMember]
    source_file: str
    file_hash: str
    created_at: datetime
    updated_at: datetime
    version: int = 1


class Moderator(BaseModel):
    """Moderator domain model"""
    moderator_id: str
    name: str
    description: str
    persona_key: str
    language: Optional[str] = None
    source_file: str
    file_hash: str
    created_at: datetime
    updated_at: datetime
    version: int = 1
