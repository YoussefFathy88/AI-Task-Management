import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.base import Base
from app.db.session import engine
import app.models  # registers Task with SQLAlchemy metadata
from app.routers import healthy, tasks, ai


def _setup_ai_logging() -> None:
    """
    Attach a rotating-friendly FileHandler to the 'taskflow.ai' logger.

    The log file lives at  <project-root>/Logs/ai.log
    (mounted into the Docker container at /app/Logs/ai.log via docker-compose).
    """
    log_dir = Path(__file__).resolve().parents[1] / "Logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    handler = logging.FileHandler(log_dir / "ai.log", encoding="utf-8", mode="a")
    handler.setFormatter(logging.Formatter("%(message)s"))
    handler.setLevel(logging.DEBUG)

    logger = logging.getLogger("taskflow.ai")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False  # don't bubble up to the root logger
    if not logger.handlers:   # guard against double-registration on hot-reload
        logger.addHandler(handler)


_setup_ai_logging()

app = FastAPI(title="AI Task Management", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(healthy.router)
app.include_router(tasks.router)
app.include_router(ai.router)
