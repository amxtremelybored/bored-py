# app/core/config.py
from functools import lru_cache
from typing import List

from pydantic import AnyUrl, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    PROJECT_NAME: str = "bored-py"
    API_V1_PREFIX: str = "/api"

    # DB
    DATABASE_URL: AnyUrl = Field(
        ...,
        description=(
            "SQLAlchemy-style DB URL, e.g. "
            "postgresql+psycopg2://user:pass@localhost:5432/bored"
        ),
    )

    # Firebase
    FIREBASE_PROJECT_ID: str = Field(..., description="Firebase project id")
    FIREBASE_CLIENT_EMAIL: str = Field(
        ..., description="Firebase service account client email"
    )
    FIREBASE_PRIVATE_KEY: str = Field(
        ...,
        description=(
            "Firebase service account private key "
            "(escape newlines as \\n in .env)"
        ),
    )

    # CORS (optional)
    BACKEND_CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["*"])

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Optional global singleton if you want to import just `settings`
settings = get_settings()