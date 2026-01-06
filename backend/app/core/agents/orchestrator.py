"""Agent orchestrator using AutoGen"""
import uuid
from typing import AsyncIterator, List, Optional, Any, Sequence
from datetime import datetime
import structlog

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import SelectorGroupChat
from autogen_agentchat.conditions import TextMentionTermination, MaxMessageTermination
from autogen_agentchat.messages import BaseChatMessage

from app.core.llm.client_pool import llm_client_pool
from app.models.domain.message import AgentMessage
from app.models.domain.session import SessionConfig
from app.services.persona_service import PersonaService

logger = structlog.get_logger()


class AgentOrchestrator:
    """Orchestrates multi-agent conversations using AutoGen"""

    def __init__(
        self,
        session_id: str,
        council_id: str,
        moderator_id: str,
        config: SessionConfig,
        persona_service: PersonaService,
    ):
        self.session_id = session_id
        self.council_id = council_id
        self.moderator_id = moderator_id
        self.config = config
        self.persona_service = persona_service

        self._agents_list: List[AssistantAgent] = []
        self.selector_group_chat: Optional[Any] = None  # type: ignore[misc]
        self.message_sequence = 0

    @property
    def agents(self) -> Sequence[AssistantAgent]:
        """Return agents as Sequence for covariance"""
        return self._agents_list

    async def initialize(self) -> None:
        """Initialize agents and group chat"""
        logger.info(
            "initializing_orchestrator",
            session_id=self.session_id,
            council_id=self.council_id,
            moderator_id=self.moderator_id,
        )

        # Get model client
        model_client = llm_client_pool.get_client(self.config.model)

        # Create council agents
        council = self.persona_service.get_council(self.council_id)

        for member in council.members:
            persona_config = self.persona_service.get_persona_config(
                council.source_file, member.persona_key
            )

            if not persona_config:
                raise ValueError(
                    f"Persona config not found for member '{member.agent_id}' "
                    f"in file '{council.source_file}' with key '{member.persona_key}'"
                )

            agent = AssistantAgent(
                name=persona_config.name.replace(" ", ""),
                model_client=model_client,
                system_message=persona_config.system_message,
            )
            self._agents_list.append(agent)

        # Validate at least one council agent was created
        if len(self._agents_list) == 0:
            raise ValueError(
                f"No council agents created for council '{self.council_id}'. "
                "Check persona configuration."
            )

        # Create moderator agent
        moderator = self.persona_service.get_moderator(self.moderator_id)
        moderator_persona = self.persona_service.get_persona_config(
            moderator.source_file, moderator.persona_key
        )

        if not moderator_persona:
            raise ValueError(
                f"Moderator persona config not found for '{self.moderator_id}' "
                f"in file '{moderator.source_file}' with key '{moderator.persona_key}'"
            )

        moderation_remark = """
Your role: Every time you are called, summarize the discussion until now.
Check if the mentioned opinions of other actors are aligned.
If yes, give a decision and summarize the main reasons for the decision.
Then terminate the discussion by mentioning TERMINATE.
If you are the first speaker and no other opinions are given, do not terminate.
"""

        moderator_agent = AssistantAgent(
            name="Moderator_" + moderator_persona.name.replace(" ", ""),
            model_client=model_client,
            system_message=moderator_persona.system_message + moderation_remark,
        )
        self._agents_list.append(moderator_agent)

        # Create termination conditions
        text_termination = TextMentionTermination("TERMINATE")
        max_messages_termination = MaxMessageTermination(max_messages=self.config.max_messages)
        termination = text_termination | max_messages_termination

        # Create selector prompt
        selector_prompt = """Select an agent to make a decision

{roles}

Current conversation context:
{history}

Read the above conversation, then select an agent from {participants} to give the next opinion.
Start with Moderator.

Only select one agent at a time. If you can't select the next agent, choose the moderator.
"""

        # Create SelectorGroupChat
        # Note: Cast to list for SelectorGroupChat which expects List[ChatAgent | Team]
        # AssistantAgent is a subtype of ChatAgent, so this is safe
        self.selector_group_chat = SelectorGroupChat(
            list(self._agents_list),  # type: ignore[arg-type]
            model_client=model_client,
            termination_condition=termination,
            selector_prompt=selector_prompt,
            allow_repeated_speaker=True,
        )

        logger.info(
            "orchestrator_initialized",
            session_id=self.session_id,
            agents_count=len(self.agents),
        )

    async def run_conversation(
        self,
        task: str,
    ) -> AsyncIterator[AgentMessage]:
        """
        Run conversation and stream messages

        Yields AgentMessage objects as they are generated
        """
        if not self.selector_group_chat:
            await self.initialize()

        # Assert for type checker - initialize() guarantees selector_group_chat is set
        assert self.selector_group_chat is not None, "selector_group_chat must be initialized"

        logger.info("starting_conversation", session_id=self.session_id, task=task[:100])

        try:
            # Run the group chat with streaming
            async for message in self.selector_group_chat.run_stream(task=task):
                logger.debug(
                    "received_stream_item",
                    session_id=self.session_id,
                    message_type=type(message).__name__,
                )

                # Only process BaseChatMessage objects (TextMessage, etc.), skip events and task results
                if isinstance(message, BaseChatMessage):
                    # Convert to AgentMessage
                    agent_message = self._convert_to_agent_message(message)
                    yield agent_message
                else:
                    logger.debug(
                        "skipping_non_message",
                        session_id=self.session_id,
                        item_type=type(message).__name__,
                    )

            logger.info("conversation_completed", session_id=self.session_id)

        except Exception as e:
            logger.error(
                "conversation_failed",
                session_id=self.session_id,
                error=str(e),
                exc_info=True,
            )
            raise

    def _convert_to_agent_message(self, chat_message: BaseChatMessage) -> AgentMessage:
        """Convert AutoGen ChatMessage to AgentMessage"""
        self.message_sequence += 1

        # Handle content that might be str or list
        content = chat_message.content
        if isinstance(content, list):
            # Join list items to string, skipping non-text content
            content = " ".join(str(item) for item in content if isinstance(item, str))

        return AgentMessage(
            message_id=str(uuid.uuid4()),
            session_id=self.session_id,
            sequence=self.message_sequence,
            source=chat_message.source,
            content=str(content),
            role="assistant",
            timestamp=datetime.utcnow(),
            tokens_used=None,  # TODO: Extract from response
            cost=None,
            model=self.config.model,
        )

    async def cleanup(self) -> None:
        """Cleanup resources"""
        logger.info("cleaning_up_orchestrator", session_id=self.session_id)
        # AutoGen cleanup if needed
        self._agents_list = []
        self.selector_group_chat = None
