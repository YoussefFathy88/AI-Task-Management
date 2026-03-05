from fastapi import APIRouter

# APIRouter lets us group related endpoints together.
# `tags=["health"]` is mainly for API docs organization in Swagger UI.
router = APIRouter(tags=["health"])

@router.get("/health")
def health_check():
    # Very simple "liveness" endpoint.
    # If this route responds, the API process is running.
    return {"status": "ok"}
