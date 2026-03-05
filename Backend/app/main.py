from fastapi import FastAPI

# Support both run modes:
# - from Backend: `uvicorn app.main:app --reload`
# - from Backend/app: `uvicorn main:app --reload`
from app.routers import healthy, tasks
from app.db.base import Base
from app.db.session import engine
import app.models  # ensures model classes are imported and registered with Base metadata

# Wiring everything together in main.py is a common pattern in FastAPI projects.

# Temporary auto-create tables
Base.metadata.create_all(bind=engine)

# Create the FastAPI application instance.
# Title/version show up in docs (e.g., /docs and /openapi.json).
app = FastAPI(title="Tasks API", version="0.1.0")

# Register route groups (routers) with the main app.
app.include_router(healthy.router)
app.include_router(tasks.router)
