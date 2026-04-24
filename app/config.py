"""
Configuration Module
Load environment variables using python-dotenv
"""

import os

from dotenv import load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings from environment variables"""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    # MongoDB Configuration
    mongo_uri: str = "mongodb://localhost:27017"
    database_name: str = "hyperlocal_helper_db"

    # JWT Configuration
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Application Settings
    debug: bool = True
    app_name: str = "AI Hyperlocal Helper Backend"
    app_version: str = "1.0.0"

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug_value(cls, value: object) -> bool:
        """Accept a wider set of environment values for debug mode."""

        if isinstance(value, bool):
            return value

        if value is None:
            return True

        normalized = str(value).strip().lower()
        if normalized in {"1", "true", "yes", "on", "debug", "development", "dev"}:
            return True
        if normalized in {"0", "false", "no", "off", "release", "production", "prod"}:
            return False

        raise ValueError(
            "DEBUG must be one of: true/false, 1/0, dev/release, production/development"
        )


# Create global settings instance
settings = Settings()
