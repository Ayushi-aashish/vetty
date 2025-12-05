"""Application configuration management."""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "Cryptocurrency Market API"
    app_version: str = "1.0.0"
    debug: bool = False

    jwt_secret_key: str = os.getenv(
        "SESSION_SECRET", "dev-secret-key-change-in-production"
    )
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 60

    coingecko_base_url: str = "https://api.coingecko.com/api/v3"
    coingecko_timeout: int = 30

    default_page_size: int = 10
    max_page_size: int = 100

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
