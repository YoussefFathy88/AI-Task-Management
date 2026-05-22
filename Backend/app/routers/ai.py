from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.orchestrator import handle_ai_chat
from app.ai.schemas import AiChatRequest, AiChatResponse
from app.db.session import get_db

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/chat", response_model=AiChatResponse)
def chat_with_ai(payload: AiChatRequest, db: Session = Depends(get_db)):
    """
    Send a natural-language message and receive a structured AI response.

    The AI decides which task operation to perform (create / list / update /
    delete) and returns both a chat reply and the operation result.
    """
    try:
        return handle_ai_chat(db, payload.message)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
