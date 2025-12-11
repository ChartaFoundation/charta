"""Configuration management using environment variables."""

import os
from functools import lru_cache
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database Configuration
    database_url: str = Field(
        default="postgresql://user:password@localhost:5432/charta_research",
        env="DATABASE_URL",
    )

    # Crawler Configuration
    crawler_rate_limit: float = Field(default=2.0, env="CRAWLER_RATE_LIMIT")
    crawler_timeout: int = Field(default=30, env="CRAWLER_TIMEOUT")
    crawler_retry_attempts: int = Field(default=3, env="CRAWLER_RETRY_ATTEMPTS")
    crawler_retry_delay: int = Field(default=5, env="CRAWLER_RETRY_DELAY")

    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: Optional[str] = Field(default=None, env="LOG_FILE")

    # AGA Source URLs
    aga_base_url: str = Field(
        default="https://architecture.digital.gov.au",
        env="AGA_BASE_URL",
    )
    aga_search_url: str = Field(
        default="https://architecture.digital.gov.au/search",
        env="AGA_SEARCH_URL",
    )

    # Austlii Configuration (future)
    austlii_base_url: str = Field(
        default="https://www.austlii.edu.au",
        env="AUSTLII_BASE_URL",
    )

    # Parliament Configuration (future)
    parliament_base_url: str = Field(
        default="https://www.aph.gov.au",
        env="PARLIAMENT_BASE_URL",
    )

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
