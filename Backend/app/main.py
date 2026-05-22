from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.base import Base
from app.db.session import engine
import app.models  # registers Task with SQLAlchemy metadata
from app.routers import healthy, tasks, ai

app = FastAPI(title="AI Task Management", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(healthy.router)
app.include_router(tasks.router)
app.include_router(ai.router)
