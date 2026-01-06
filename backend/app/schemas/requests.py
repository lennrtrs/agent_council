"""API request schemas"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional

from app.models.domain.session import SessionConfig


class CreateSessionRequest(BaseModel):
    """Request to create a new session"""

    council_id: str = Field(..., min_length=1, max_length=100)
    moderator_id: str = Field(..., min_length=1, max_length=100)
    user_question: str = Field(..., min_length=10, max_length=2000)
    config: Optional[SessionConfig] = None

    @field_validator("user_question")
    @classmethod
    def validate_question(cls, v: str) -> str:
        # Remove excessive whitespace
        v = " ".join(v.split())

        # Basic content validation
        if len(v.split()) < 3:
            raise ValueError("Question too short, needs at least 3 words")

        return v
