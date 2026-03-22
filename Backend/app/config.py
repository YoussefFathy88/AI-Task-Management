import os
from dataclasses import dataclass


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "development")
    debug: bool = _parse_bool(os.getenv("DEBUG"), default=False)
    ai_logging_enabled: bool = _parse_bool(os.getenv("AI_LOGGING_ENABLED"), default=False)
    ai_log_prompts: bool = _parse_bool(os.getenv("AI_LOG_PROMPTS"), default=False)


settings = Settings()
