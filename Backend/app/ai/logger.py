import json
import logging
from pathlib import Path
from typing import Any

from app.config import settings


_LOGGER_NAME = "taskflow.ai"
_LOG_FILE_PATH = Path(__file__).resolve().parents[2] / "Logs" / "ai.log"


def _get_ai_logger() -> logging.Logger:
    logger = logging.getLogger(_LOGGER_NAME)

    if not logger.handlers:
        _LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(_LOG_FILE_PATH, encoding="utf-8")
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%H:%M:%S",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        logger.propagate = False

    logger.setLevel(logging.INFO if settings.ai_logging_enabled else logging.CRITICAL)
    return logger


def ai_logging_enabled() -> bool:
    return settings.ai_logging_enabled


def log_ai_step(step: str, **details: Any) -> None:
    if not ai_logging_enabled():
        return

    logger = _get_ai_logger()
    serialized_details = {
        key: value
        for key, value in details.items()
        if value is not None
    }

    separator = "=" * 88

    if serialized_details:
        pretty_payload = json.dumps(
            serialized_details,
            default=str,
            ensure_ascii=True,
            indent=2,
            sort_keys=True,
        )
        logger.info("%s\n%s\nSTEP: %s\nDETAILS:\n%s\n%s", separator, separator, step, pretty_payload, separator)
        return

    logger.info("%s\n%s\nSTEP: %s\n%s", separator, separator, step, separator)
