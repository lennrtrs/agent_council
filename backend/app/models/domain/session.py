"""Session domain models"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from datetime import datetime
from enum import Enum


class SessionStatus(str, Enum):
    """Session lifecycle states"""
    INITIALIZING = "initializing"
    ACTIVE = "active"
    STREAMING = "streaming"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TERMINATED = "terminated"


class SessionConfig(BaseModel):
    """Session configuration"""
    model: Optional[str] = None
    max_messages: int = Field(default=10, ge=1, le=50)
    max_tokens: int = Field(default=4000, ge=100, le=10000)
    max_cost: float = Field(default=0.10, ge=0.01, le=1.0)
    max_duration_seconds: int = Field(default=300, ge=30, le=600)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

    @field_validator("model", mode="before")
    @classmethod
    def set_default_model(cls, v: Optional[str]) -> str:
        """Use default model from settings if not provided"""
        if v is None:
            from app.config import settings
            return settings.default_model
        return v


class SessionState(BaseModel):
    """Session state stored in Redis"""
    session_id: str
    status: SessionStatus
    council_id: str
    moderator_id: str
    user_question: str

    config: SessionConfig

    # Runtime state
    message_count: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0

    # Streaming state
    last_message_id: Optional[str] = None
    current_speaker: Optional[str] = None

    # Lifecycle timestamps
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    expires_at: datetime

    # Error handling
    error_count: int = 0
    last_error: Optional[str] = None

    # Concurrency control
    lock_token: Optional[str] = None
    locked_until: Optional[datetime] = None


class Session(BaseModel):
    """Session domain model"""
    session_id: str
    council_id: str
    moderator_id: str
    user_question: str
    config: SessionConfig
    status: SessionStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class SessionStats(BaseModel):
    """Session statistics"""
    session_id: str
    message_count: int
    total_tokens: int
    total_cost: float
    duration_seconds: Optional[float] = None
    agent_participation: dict[str, int] = Field(default_factory=dict)
