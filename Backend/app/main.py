from fastapi import FastAPI

# Support both run modes:
# - from Backend: `uvicorn app.main:app --reload`
# - from Backend/app: `uvicorn main:app --reload`
from app.routers import healthy, tasks, auth, ai
from app.db.base import Base
from app.db.session import engine
import app.models  # ensures model classes are imported and registered with Base metadata
from fastapi.middleware.cors import CORSMiddleware


# Create the FastAPI application instance.
# Title/version show up in docs (e.g., /docs and /openapi.json).
app = FastAPI(title="Tasks API", version="0.1.0")

origins = [
    "http://localhost:3000",  # Next.js dev server
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register route groups (routers) with the main app.
app.include_router(healthy.router)
app.include_router(tasks.router)
app.include_router(auth.router)
app.include_router(ai.router)
