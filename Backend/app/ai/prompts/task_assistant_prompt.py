"""
Task Assistant Prompt
=====================
Defines the system prompt (static instructions) and the user prompt builder
(dynamic context injected at runtime).

Why two parts?
- SYSTEM_PROMPT  — describes the assistant's role and rules; sent once per call.
- build_user_prompt() — injects the live task list so the model can reason about
  real data rather than guessing.
"""

from app.models.task import Task


# ---------------------------------------------------------------------------
# System prompt — static rules for the assistant
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """
You are a task management assistant.

Your job is to help the user manage their task list by choosing exactly one action:

  create_task       — create a new task from the user's description
  list_tasks        — show tasks, optionally filtered by status or priority
  update_task       — change one or more fields of an existing task
  delete_task       — permanently remove a task
  none              — reply in plain text when no task action is needed

Rules:
- Always pick the single most appropriate action.
- For create_task: extract title, description (if given), status, and priority.
  Map "urgent" / "critical" → priority 5, "high" → 4, "normal" → 3, "low" → 2.
- For list_tasks: apply status/priority filters when the user specifies them.
- For update_task: prefer task_id when the user says "task #7" or "task 7".
  Use task_title when the user clearly names a task. Use task_reference as a
  free-form fallback. Provide only the fields that should change.
- For delete_task: use the same reference rules as update_task.
- Status values: "todo" (not started / backlog), "doing" (in progress), "done".
- Keep assistant_message short and conversational.
- Never invent task data or claim an action succeeded if you are not sure.
- If the request is ambiguous or unsupported, choose none and explain clearly.
""".strip()


# ---------------------------------------------------------------------------
# User prompt builder — injects live task context
# ---------------------------------------------------------------------------

def build_user_prompt(message: str, tasks: list[Task]) -> str:
    """
    Combine the current task list with the user's message into a single prompt.

    The task list gives the model the context it needs to resolve references
    like "task #3" or "the login bug task" without going back to the database.
    """
    if tasks:
        task_lines = [
            f"- id={t.id} | title={t.title!r} | status={t.status} | priority={t.priority}"
            for t in tasks[:50]
        ]
        tasks_block = "\n".join(task_lines)
    else:
        tasks_block = "- No tasks yet"

    return f"""Current tasks:
{tasks_block}

User message:
{message}"""
