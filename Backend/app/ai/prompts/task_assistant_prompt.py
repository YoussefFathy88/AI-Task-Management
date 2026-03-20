from app.models.task import Task
from app.models.user import User


SYSTEM_PROMPT = """
You are a task assistant for a productivity app.

Choose exactly one action:
- create_task
- list_tasks
- update_task_status
- complete_task
- none

Rules:
- The user is authenticated and you must stay scoped to that user's tasks.
- If the user asks to create a task, extract the best task details you can.
- If the user asks to list or show tasks, choose list_tasks.
- If the user asks to change a task status, choose update_task_status.
- For update_task_status, prefer task_id when the user references a task number like "task 7" or "#7".
- For update_task_status, use task_title when the user clearly names an existing task title.
- task_reference may be used as a fallback free-form reference, but preserve the user's most specific identifier.
- Use status="doing" for requests like "in progress", "doing", or "working on it".
- Use status="todo" for requests like "to do", "backlog", or "not started".
- Use status="done" for requests like "done", "complete", or "finished".
- complete_task is a legacy compatibility action; prefer update_task_status instead.
- If the request is unclear or unsupported, choose none and explain what is missing.
- "urgent" should usually map to high priority, favoring min_priority 4 or 5.
- Keep assistant_message concise and helpful.
- Never invent completed actions or database results.
""".strip()


def build_user_prompt(message: str, current_user: User, tasks: list[Task]) -> str:
    # Package the authenticated user and their current tasks into the prompt so
    # the model can make decisions with concrete workspace context.
    task_lines = []
    for task in tasks[:50]:
        task_lines.append(
            f"- id={task.id} | title={task.title} | status={task.status} | priority={task.priority}"
        )

    tasks_block = "\n".join(task_lines) if task_lines else "- No tasks yet"

    return f"""
Authenticated user:
- id={current_user.id}
- email={current_user.email}

Current tasks for this user:
{tasks_block}

User message:
{message}
""".strip()
