from sqlalchemy.orm import Session

from app.ai.prompts.task_assistant_prompt import build_user_prompt
from app.ai.provider import OpenAIProvider
from app.ai.schemas import AiChatResponse
from app.ai.tools import execute_ai_action
from app.models.user import User
from app.services import tasks_service


def handle_ai_chat(db: Session, current_user: User, message: str) -> AiChatResponse:
    # Coordinate the full AI flow: gather user context, ask the model for a
    # structured decision, then execute the selected action through the tool layer.
    provider = OpenAIProvider()
    existing_tasks = tasks_service.list_tasks(
        db,
        owner_id=current_user.id,
        limit=50,
        offset=0,
    )
    user_prompt = build_user_prompt(message, current_user, existing_tasks)
    decision = provider.get_decision(user_prompt)
    result = execute_ai_action(db, current_user, decision)

    return AiChatResponse(
        assistant_message=decision.assistant_message,
        result=result,
    )
