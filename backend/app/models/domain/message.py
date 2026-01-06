"""Message domain models"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AgentMessage(BaseModel):
    """Agent message model"""
    message_id: str
    session_id: str
    sequence: int
    source: str
    content: str
    role: str = "assistant"
    timestamp: datetime
    tokens_used: Optional[int] = None
    cost: Optional[float] = None
    model: str
    latency_ms: Optional[int] = None
    retry_count: int = 0
    error: Optional[str] = None
