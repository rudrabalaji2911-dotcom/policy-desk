"""Twelve-factor configuration loaded from environment variables with early checks."""

import os
import secrets
from collections.abc import Mapping
from dataclasses import dataclass, fields

DEV_ONLY_SECRET = "dev-only-secret-change-me-before-production"
MIN_PROD_SECRET_CHARS = 32


@dataclass(frozen=True)
class Settings:
    """Application settings with safe development defaults."""

    env: str = "dev"
    secret_key: str = DEV_ONLY_SECRET
    database_path: str = "var/policydesk.db"
    llm_provider: str = "offline"
    llm_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"
    llm_api_url: str = ""
    embedding_provider: str = "offline"
    embedding_model: str = "gemini-embedding-2"
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5
    monthly_token_budget: int = 2_000_000
    rate_limit_per_minute: int = 30
    login_limit_per_minute: int = 10
    session_minutes: int = 30
    max_question_chars: int = 500
    max_body_bytes: int = 64_000
    cache_ttl_seconds: int = 300
    metrics_token: str = ""
    offline_delay_ms: int = 0

    @property
    def is_prod(self) -> bool:
        """True when running with production hardening enabled."""
        return self.env.lower() == "prod"


def _parse_value(raw: str, default: object, name: str) -> object:
    try:
        if isinstance(default, int):
            return int(raw)
        if isinstance(default, float):
            return float(raw)
    except ValueError as error:
        raise RuntimeError(f"Invalid setting for {name}.") from error
    return raw


def _validate(settings: Settings) -> None:
    if settings.is_prod and (
        len(settings.secret_key) < MIN_PROD_SECRET_CHARS
        or settings.secret_key == DEV_ONLY_SECRET
    ):
        raise RuntimeError("SECRET_KEY must be at least 32 characters in production.")
    if settings.llm_provider not in {"offline", "gemini", "openai"}:
        raise RuntimeError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")
    if settings.embedding_provider not in {"offline", "gemini"}:
        raise RuntimeError(f"Unknown EMBEDDING_PROVIDER: {settings.embedding_provider}")
    if (
        settings.llm_provider in {"gemini", "openai"} or settings.embedding_provider == "gemini"
    ) and not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY is required for the selected provider.")
    if settings.llm_provider == "openai" and not settings.llm_api_url:
        raise RuntimeError("LLM_API_URL is required for the openai provider.")


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read Settings from env (or os.environ) and fail early on bad values."""
    source = os.environ if env is None else env
    values: dict[str, object] = {}
    for item in fields(Settings):
        env_key = "APP_ENV" if item.name == "env" else item.name.upper()
        raw = source.get(env_key, "").strip()
        if raw:
            values[item.name] = _parse_value(raw, item.default, env_key)
    app_env = str(values.get("env", Settings.env)).lower()
    if "secret_key" not in values and app_env != "prod":
        # Generate a fresh per-process secret in dev so no shared secret is used.
        values["secret_key"] = secrets.token_urlsafe(48)
    settings = Settings(**values)  # type: ignore[arg-type]
    _validate(settings)
    return settings
