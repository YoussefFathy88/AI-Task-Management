"""
AI Orchestrator
===============
Coordinates the full AI chat pipeline in four steps:

    1. Load context  — fetch the current task list from the database.
    2. Build prompt  — package the tasks + user message into a single prompt.
    3. Get decision  — send the prompt to OpenAI; receive a structured AiDecision.
    4. Execute tool  — run the database operation the AI decided on.

Each step is instrumented with structured logging (see app/ai/ai_logger.py).
Every request gets a unique request ID so log entries can be correlated.
"""

from sqlalchemy.orm import Session

from app.ai import ai_logger
from app.ai.prompts.task_assistant_prompt import SYSTEM_PROMPT, build_user_prompt
from app.ai.provider import get_decision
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
    req_id = ai_logger.start_request(message)

    try:
        # ── Step 1 ── give the model visibility into the current workspace ──────
        existing_tasks = tasks_service.list_tasks(db, limit=50)
        ai_logger.log_step1_context(existing_tasks)

        # ── Step 2 ── combine task context and the user message into one prompt ─
        user_prompt = build_user_prompt(message, existing_tasks)
        ai_logger.log_step2_prompt(SYSTEM_PROMPT, user_prompt)

        # ── Step 3 ── call OpenAI; logging happens inside get_decision() ────────
        decision = get_decision(user_prompt)

        # ── Step 4 ── translate the AI decision into a real database operation ──
        result = execute_ai_action(db, decision)
        ai_logger.log_step4_action(result)

    except Exception as exc:
        ai_logger.log_pipeline_error("orchestrator", exc)
        raise

    finally:
        ai_logger.end_request(req_id)

    return AiChatResponse(
        assistant_message=decision.assistant_message,
        result=result,
    )
