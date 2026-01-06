"""Message repository for MongoDB operations"""
from typing import List, Optional, Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from datetime import datetime
import structlog

from app.models.domain.message import AgentMessage

logger = structlog.get_logger()


class MessageRepository:
    """Repository for message persistence"""

    def __init__(self, db: AsyncIOMotorDatabase[Any]) -> None:
        self.collection = db["messages"]

    async def initialize(self) -> None:
        """Create indexes"""
        await self.collection.create_index([("session_id", 1), ("sequence", 1)])
        await self.collection.create_index([("timestamp", -1)])
        await self.collection.create_index(
            [("session_id", 1)],
            expireAfterSeconds=2592000,  # 30 days TTL
        )
        logger.info("message_repository_initialized")

    async def save_message(self, message: AgentMessage) -> str:
        """Save message to database"""
        document = message.model_dump()
        document["_id"] = message.message_id

        result = await self.collection.insert_one(document)

        logger.debug(
            "message_saved",
            message_id=message.message_id,
            session_id=message.session_id,
            sequence=message.sequence,
        )

        return str(result.inserted_id)

    async def get_messages(
        self,
        session_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> List[AgentMessage]:
        """Get messages for a session"""
        cursor = self.collection.find(
            {"session_id": session_id}
        ).sort("sequence", 1).skip(skip).limit(limit)

        messages = []
        async for doc in cursor:
            doc.pop("_id", None)
            messages.append(AgentMessage(**doc))

        return messages

    async def get_messages_after(
        self,
        session_id: str,
        last_message_id: str,
    ) -> List[AgentMessage]:
        """Get messages after a specific message ID"""
        # First, get the sequence number of the last message
        last_msg = await self.collection.find_one(
            {"session_id": session_id, "message_id": last_message_id}
        )

        if not last_msg:
            return []

        # Get all messages with higher sequence numbers
        cursor = self.collection.find(
            {
                "session_id": session_id,
                "sequence": {"$gt": last_msg["sequence"]},
            }
        ).sort("sequence", 1)

        messages = []
        async for doc in cursor:
            doc.pop("_id", None)
            messages.append(AgentMessage(**doc))

        return messages

    async def get_message_count(self, session_id: str) -> int:
        """Get total message count for session"""
        return await self.collection.count_documents({"session_id": session_id})

    async def get_latest_sequence(self, session_id: str) -> int:
        """Get the latest sequence number for a session"""
        result = await self.collection.find_one(
            {"session_id": session_id},
            sort=[("sequence", -1)],
        )

        return result["sequence"] if result else 0
