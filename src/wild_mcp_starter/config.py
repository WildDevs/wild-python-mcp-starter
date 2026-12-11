from __future__ import annotations

import os
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, read from the process environment."""

    model_config = SettingsConfigDict(
        env_prefix="",
        case_sensitive=False,
        extra="ignore",
        env_file=None,
    )

    mcp_transport: Literal["stdio", "http"] = "stdio"
    mcp_http_host: str = Field(default="127.0.0.1", min_length=1)
    mcp_http_port: int = Field(default=3000, ge=1, le=65535)
    mcp_auth_token: str | None = None
    mcp_http_allowed_hosts: str = ""
    mcp_http_allowed_origins: str = ""
    mcp_rate_limit_max: int = Field(default=60, ge=1, le=100_000)
    mcp_rate_limit_window_ms: int = Field(default=60_000, ge=1_000)
    notes_dir: str = "./notes"
    mcp_http_allowlist: str = ""
    mcp_request_timeout_ms: int = Field(default=5_000, ge=100, le=120_000)
    mcp_max_output_bytes: int = Field(default=65_536, ge=1_024, le=1_048_576)
    mcp_max_request_body_bytes: int = Field(default=1_048_576, ge=1_024, le=8_388_608)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("mcp_auth_token", mode="before")
    @classmethod
    def empty_token_is_none(cls, value: object) -> object:
        if isinstance(value, str) and value.strip() == "":
            return None
        return value

    @field_validator("mcp_auth_token")
    @classmethod
    def token_min_length(cls, value: str | None) -> str | None:
        if value is not None and len(value) < 32:
            raise ValueError("MCP_AUTH_TOKEN must contain at least 32 characters")
        return value

    @property
    def allowed_hosts(self) -> tuple[str, ...]:
        return _split_list(self.mcp_http_allowed_hosts)

    @property
    def allowed_origins(self) -> tuple[str, ...]:
        return _split_list(self.mcp_http_allowed_origins)

    @property
    def http_allowlist(self) -> tuple[str, ...]:
        return _split_list(self.mcp_http_allowlist)


def _split_list(value: str) -> tuple[str, ...]:
    return tuple(entry.strip().lower() for entry in value.split(",") if entry.strip())


def load_settings(env: dict[str, str] | None = None) -> Settings:
    """Load and validate settings, raising a readable error on bad values."""

    if env is not None:
        return Settings.model_validate(env)
    return Settings()


def load_from_environ() -> Settings:
    return load_settings({key: value for key, value in os.environ.items()})
