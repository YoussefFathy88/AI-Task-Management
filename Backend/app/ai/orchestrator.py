"""
AI Orchestrator
===============
Coordinates the full AI chat pipeline in four steps:

    1. Load context  — fetch the current task list from the database.
    2. Build prompt  — package the tasks + user message into a single prompt.
    3. Get decision  — send the prompt to OpenAI; receive a structured AiDecision.
    4. Execute tool  — run the database operation the AI decided on.

This file is intentionally short.  Each step lives in its own module so the
architecture is easy to follow and extend.
"""

from sqlalchemy.orm import Session

from app.ai.prompts.task_assistant_prompt import build_user_prompt
from app.ai.provider import ai_provider
from app.ai.schemas import AiChatResponse
from app.ai.tools import execute_ai_action
from app.services import tasks_service


def handle_ai_chat(db: Session, message: str) -> AiChatResponse:
    """
    Entry point for the /ai/chat route.

    Args:
        db:      SQLAlchemy session (injected by FastAPI).
        message: Raw text typed by the user.

    Returns:
        AiChatResponse with the assistant's reply and the action result.
    """
    # Step 1 — give the model visibility into the current workspace.
    existing_tasks = tasks_service.list_tasks(db, limit=50)

    # Step 2 — combine task context and the user message into one prompt.
    user_prompt = build_user_prompt(message, existing_tasks)

    # Step 3 — call OpenAI; the response is a validated AiDecision object.
    decision = ai_provider.get_decision(user_prompt)

    # Step 4 — translate the AI decision into a real database operation.
    result = execute_ai_action(db, decision)

    return AiChatResponse(
        assistant_message=decision.assistant_message,
        result=result,
    )
