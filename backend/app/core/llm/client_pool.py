"""LLM client pool with circuit breaker and retry logic"""
from typing import Dict, Any, List
from pybreaker import CircuitBreaker
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
import structlog

from autogen_ext.models.openai import OpenAIChatCompletionClient

from app.config import settings
from app.utils.errors import LLMCallError, CircuitBreakerOpenError

logger = structlog.get_logger()


class LLMClientPool:
    """Connection pool with circuit breaker and retry logic"""

    def __init__(self) -> None:
        # Circuit breaker for OpenRouter
        self.circuit_breaker = CircuitBreaker(
            fail_max=settings.circuit_breaker_fail_max,
            reset_timeout=settings.circuit_breaker_timeout,
            listeners=[self._on_circuit_open, self._on_circuit_close],
        )

        self._clients: Dict[str, OpenAIChatCompletionClient] = {}

        # Model info for AutoGen - dictionary format expected by OpenAIChatCompletionClient
        self.model_info = {
            "vision": False,
            "function_calling": True,
            "json_output": True,
            "family": "unknown",
            "structured_output": False,
            "multiple_system_messages": None,
        }

    def _on_circuit_open(self) -> None:
        """Called when circuit breaker opens"""
        logger.error("circuit_breaker_opened", service="openrouter")

    def _on_circuit_close(self) -> None:
        """Called when circuit breaker closes"""
        logger.info("circuit_breaker_closed", service="openrouter")

    def get_client(self, model: str) -> OpenAIChatCompletionClient:
        """Get or create model client"""
        if model not in self._clients:
            self._clients[model] = OpenAIChatCompletionClient(
                model=model,
                api_key=settings.openrouter_api_key,
                base_url=settings.openrouter_base_url,
                model_info=self.model_info,
                # timeout=settings.openrouter_timeout,
                # max_retries=0,  # We handle retries ourselves
            )

            logger.info("llm_client_created", model=model)

        return self._clients[model]

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
    )
    async def call_llm(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        **kwargs: Any,
    ) -> Any:
        """
        Call LLM with circuit breaker and retry logic

        Raises:
            CircuitBreakerOpenError: When circuit is open
            LLMCallError: When all retries exhausted
        """
        client = self.get_client(model)

        try:
            # Note: circuit_breaker.call doesn't support async directly
            # For now, we'll call directly and handle errors
            response = await client.create(messages=messages, **kwargs)
            return response

        except Exception as e:
            logger.error(
                "llm_call_failed",
                model=model,
                error=str(e),
                exc_info=True,
            )

            # Check circuit breaker state
            if self.circuit_breaker.current_state == "open":
                raise CircuitBreakerOpenError("LLM circuit breaker is open")

            # Record failure
            self.circuit_breaker.call(lambda: None)

            raise LLMCallError(f"LLM call failed: {str(e)}") from e


# Global client pool instance
llm_client_pool = LLMClientPool()
