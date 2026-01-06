"""Custom exception classes"""


class AgentCouncilError(Exception):
    """Base exception for all application errors"""
    pass


class SessionError(AgentCouncilError):
    """Session-related errors"""
    pass


class SessionNotFoundError(SessionError):
    """Session not found"""
    def __init__(self, session_id: str):
        self.session_id = session_id
        super().__init__(f"Session {session_id} not found")


class SessionAlreadyExistsError(SessionError):
    """Session already exists"""
    def __init__(self, session_id: str):
        self.session_id = session_id
        super().__init__(f"Session {session_id} already exists")


class SessionLockedError(SessionError):
    """Session is locked by another process"""
    def __init__(self, session_id: str):
        self.session_id = session_id
        super().__init__(f"Session {session_id} is currently locked")


class CouncilError(AgentCouncilError):
    """Council-related errors"""
    pass


class CouncilNotFoundError(CouncilError):
    """Council not found"""
    def __init__(self, council_id: str):
        self.council_id = council_id
        super().__init__(f"Council {council_id} not found")


class ModeratorNotFoundError(CouncilError):
    """Moderator not found"""
    def __init__(self, moderator_id: str):
        self.moderator_id = moderator_id
        super().__init__(f"Moderator {moderator_id} not found")


class LLMError(AgentCouncilError):
    """LLM API errors"""
    pass


class LLMCallError(LLMError):
    """LLM API call failed"""
    pass


class CircuitBreakerOpenError(LLMError):
    """Circuit breaker is open"""
    pass


class ResourceLimitError(AgentCouncilError):
    """Resource limit exceeded"""
    pass


class TokenLimitExceededError(ResourceLimitError):
    """Token limit exceeded"""
    pass


class CostLimitExceededError(ResourceLimitError):
    """Cost limit exceeded"""
    pass


class TimeLimitExceededError(ResourceLimitError):
    """Time limit exceeded"""
    pass
