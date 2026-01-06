"""API response schemas"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.models.domain.session import SessionStatus
from app.models.domain.council import Council, Moderator, CouncilMember
from app.models.domain.message import AgentMessage


class CouncilMemberResponse(BaseModel):
    """Council member response"""

    agent_id: str
    name: str


class CouncilResponse(BaseModel):
    """Council response"""

    council_id: str
    name: str
    description: str
    member_count: int
    members: List[CouncilMemberResponse]

    @classmethod
    def from_council(cls, council: Council) -> "CouncilResponse":
        return cls(
            council_id=council.council_id,
            name=council.name,
            description=council.description,
            member_count=len(council.members),
            members=[
                CouncilMemberResponse(agent_id=m.agent_id, name=m.name)
                for m in council.members
            ],
        )


class CouncilListResponse(BaseModel):
    """List of councils"""

    councils: List[CouncilResponse]


class ModeratorResponse(BaseModel):
    """Moderator response"""

    moderator_id: str
    name: str
    description: str
    language: Optional[str] = None

    @classmethod
    def from_moderator(cls, moderator: Moderator) -> "ModeratorResponse":
        return cls(
            moderator_id=moderator.moderator_id,
            name=moderator.name,
            description=moderator.description,
            language=moderator.language,
        )


class ModeratorListResponse(BaseModel):
    """List of moderators"""

    moderators: List[ModeratorResponse]


class SessionResponse(BaseModel):
    """Session creation response"""

    session_id: str
    status: SessionStatus
    created_at: datetime
    stream_url: str


class SessionDetailsResponse(BaseModel):
    """Session details response"""

    session_id: str
    council_id: str
    moderator_id: str
    status: SessionStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    message_count: int
    total_tokens: int
    total_cost: float


class MessageResponse(BaseModel):
    """Message response"""

    message_id: str
    source: str
    content: str
    timestamp: datetime
    sequence: int

    @classmethod
    def from_message(cls, message: AgentMessage) -> "MessageResponse":
        return cls(
            message_id=message.message_id,
            source=message.source,
            content=message.content,
            timestamp=message.timestamp,
            sequence=message.sequence,
        )


class ConversationHistoryResponse(BaseModel):
    """Conversation history response"""

    session_id: str
    messages: List[MessageResponse]
    total_messages: int
    total_tokens: int


class HealthResponse(BaseModel):
    """Health check response"""

    status: str
    mongodb: bool
    redis: bool
    timestamp: datetime
