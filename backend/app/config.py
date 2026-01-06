"""Application configuration"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Application
    app_name: str = "Agent Council API"
    environment: Literal["development", "production"] = "development"
    log_level: str = "INFO"
    debug: bool = False

    # API
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8080"]

    # MongoDB
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_database: str = "agent_council"
    mongodb_max_pool_size: int = 50
    mongodb_min_pool_size: int = 10

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_max_connections: int = 50
    redis_session_ttl: int = 3600  # 1 hour

    # OpenRouter LLM API
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_timeout: int = 30
    fallback_model: str = "x-ai/grok-4-fast"

    # Session defaults
    default_model: str = "x-ai/grok-4-fast"
    default_max_messages: int = 10
    default_max_tokens: int = 4000
    default_max_cost: float = 0.10
    default_max_duration_seconds: int = 300
    default_temperature: float = 0.7

    # Circuit breaker
    circuit_breaker_fail_max: int = 5
    circuit_breaker_timeout: int = 60

    # Rate limiting
    rate_limit_sessions_per_minute: int = 10

    # Personas
    personas_directory: str = "personas"


settings = Settings()
