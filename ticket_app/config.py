"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str
    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int
    allowed_origins: tuple[str, ...]


def load_settings() -> Settings:
    secret_from_env = os.getenv("JWT_SECRET_KEY")
    # Use ephemeral random key when running local tests without env var; never hardcode a fixed secret.
    jwt_secret = secret_from_env if secret_from_env else secrets.token_urlsafe(32)
    origins_raw = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    origins = tuple(item.strip() for item in origins_raw.split(",") if item.strip())
    return Settings(
        app_name="Secure Ticket API",
        database_url=os.getenv("DATABASE_URL", "sqlite:///./secure_tickets.db"),
        jwt_secret_key=jwt_secret,
        jwt_algorithm="HS256",
        access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")),
        allowed_origins=origins,
    )


settings = load_settings()
