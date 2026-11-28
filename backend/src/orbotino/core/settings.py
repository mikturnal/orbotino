from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import AnyHttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="forbid",
        hide_input_in_errors=True,
        env_ignore_empty=True,
    )

    @model_validator(mode="after")
    def _check_spotify_pair(self) -> Self:
        if (self.spotify_client_id is None) != (self.spotify_client_secret is None):
            raise ValueError(
                "SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET must both be set or both be empty"
            )
        return self

    orbotino_env: Literal["development", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: str = "sqlite+aiosqlite:///./data/orbotino.db"
    public_base_url: AnyHttpUrl = AnyHttpUrl("http://127.0.0.1:8420")

    secret_key: SecretStr
    token_encryption_key: SecretStr

    twitch_client_id: str
    twitch_client_secret: SecretStr
    twitch_bot_id: str
    twitch_owner_id: str

    discord_token: SecretStr | None = None

    spotify_client_id: str | None = None
    spotify_client_secret: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]
