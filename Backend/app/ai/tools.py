"""
AI Tools
========
Each function in this file is a "tool" — it takes a validated AI decision
payload and translates it into a real database operation via the task service.

The orchestrator calls `execute_ai_action()` which dispatches to the right
tool based on `decision.action`.

Flow:
    AiDecision  →  execute_ai_action()  →  tasks_service  →  AiActionResult
"""

from sqlalchemy.orm import Session

from app.ai.schemas import AiActionResult, AiActionType, AiDecision
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.services import tasks_service


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _to_out(task) -> TaskOut:
    """Convert an ORM Task object into the serialisable response schema."""
    return TaskOut.model_validate(task)


def _to_out_list(tasks) -> list[TaskOut]:
    return [TaskOut.model_validate(t) for t in tasks]


def _status_label(status: str) -> str:
    """Map internal status values to human-readable words for chat replies."""
    return {"todo": "to do", "doing": "in progress", "done": "done"}.get(status, status)


def _ambiguous_summary(tasks: list[TaskOut]) -> str:
    """Summarise the first few ambiguous matches so the user can clarify."""
    snippet = ", ".join(f'#{t.id} "{t.title}"' for t in tasks[:3])
    return f"Multiple tasks matched: {snippet}. Please be more specific."


def _resolve_or_fail(
    db: Session, action: AiActionType, task_id, task_title, task_reference
) -> tuple[AiActionResult | None, object]:
    """
    Try to resolve a single task from AI-supplied reference fields.
    Returns (error_result, None) when resolution fails,
    or (None, task_orm_object) when exactly one task is found.
    """
    resolution = tasks_service.resolve_task(
        db,
        task_id=task_id,
        task_title=task_title,
        reference=task_reference,
    )
    if resolution.status == "ambiguous":
        matches = _to_out_list(resolution.matches)
        return (
            AiActionResult(
                action=action,
                status="ambiguous",
                summary=_ambiguous_summary(matches),
                tasks=matches,
            ),
            None,
        )
    if resolution.task is None:
        return (
            AiActionResult(
                action=action,
                status="not_found",
                summary="No task matched that description.",
            ),
            None,
        )
    return None, resolution.task


# ---------------------------------------------------------------------------
# Individual tool functions (one per action type)
# ---------------------------------------------------------------------------

#---------------------------------------------------------------------------
# Tool: create a new task
#---------------------------------------------------------------------------
def _tool_create_task(db: Session, decision: AiDecision) -> AiActionResult:
    """Tool: create a brand-new task from the AI-extracted fields."""
    if decision.create_task is None:
        return AiActionResult(
            action=AiActionType.CREATE_TASK,
            status="failed",
            summary="The assistant could not build a valid task payload.",
        )
    task = tasks_service.create_task(
        db,
        TaskCreate(**decision.create_task.model_dump()),
    )
    return AiActionResult(
        action=AiActionType.CREATE_TASK,
        status="completed",
        summary=f'Task "{task.title}" created.',
        created_task=_to_out(task),
    )

#---------------------------------------------------------------------------
# Tool: list tasks with optional status / priority / title filters
#---------------------------------------------------------------------------

def _tool_list_tasks(db: Session, decision: AiDecision) -> AiActionResult:
    """Tool: fetch tasks with optional status / priority / title filters."""
    filters = decision.list_tasks
    tasks = tasks_service.list_tasks(
        db,
        status=filters.status if filters else None,
        limit=50,
        offset=0,
    )
    # Apply lightweight in-memory filters the DB query does not handle.
    if filters:
        if filters.min_priority is not None:
            tasks = [t for t in tasks if t.priority >= filters.min_priority]
        if filters.title_query:
            needle = filters.title_query.casefold()
            tasks = [t for t in tasks if needle in t.title.casefold()]

    return AiActionResult(
        action=AiActionType.LIST_TASKS,
        status="completed",
        summary=f"Found {len(tasks)} matching task(s).",
        tasks=_to_out_list(tasks),
    )

#---------------------------------------------------------------------------
# Tool: update a task by ID or title reference
#---------------------------------------------------------------------------

def _tool_update_task(db: Session, decision: AiDecision) -> AiActionResult:
    """
    Tool: update one or more fields of an existing task.
    Supports title, description, status, and priority in a single call.
    """
    payload = decision.update_task
    if payload is None:
        return AiActionResult(
            action=AiActionType.UPDATE_TASK,
            status="failed",
            summary="The assistant could not determine which task to update.",
        )

    error, task = _resolve_or_fail(
        db, AiActionType.UPDATE_TASK,
        payload.task_id, payload.task_title, payload.task_reference,
    )
    if error:
        return error

    # Build an update payload from only the fields the AI actually provided.
    updated = tasks_service.update_task(
        db,
        task,
        TaskUpdate(
            title=payload.title,
            description=payload.description,
            status=payload.status,
            priority=payload.priority,
        ),
    )
    return AiActionResult(
        action=AiActionType.UPDATE_TASK,
        status="completed",
        summary=f'Task "{updated.title}" updated.',
        updated_task=_to_out(updated),
    )

#---------------------------------------------------------------------------
# Tool: delete a task by ID or title reference
#---------------------------------------------------------------------------
def _tool_delete_task(db: Session, decision: AiDecision) -> AiActionResult:
    """Tool: permanently delete a task by ID or title reference."""
    payload = decision.delete_task
    if payload is None:
        return AiActionResult(
            action=AiActionType.DELETE_TASK,
            status="failed",
            summary="The assistant could not determine which task to delete.",
        )

    error, task = _resolve_or_fail(
        db, AiActionType.DELETE_TASK,
        payload.task_id, payload.task_title, payload.task_reference,
    )
    if error:
        return error

    snapshot = _to_out(task)   # capture before deletion
    tasks_service.delete_task(db, task)

    return AiActionResult(
        action=AiActionType.DELETE_TASK,
        status="completed",
        summary=f'Task "{snapshot.title}" deleted.',
        deleted_task=snapshot,
    )


# ---------------------------------------------------------------------------
# Main dispatcher — called by the orchestrator
# ---------------------------------------------------------------------------

# Maps each action type to the tool function that handles it.
_TOOL_MAP = {
    AiActionType.CREATE_TASK: _tool_create_task,
    AiActionType.LIST_TASKS:  _tool_list_tasks,
    AiActionType.UPDATE_TASK: _tool_update_task,
    AiActionType.DELETE_TASK: _tool_delete_task,
}

#---------------------------------------------------------------------------
# Main dispatcher — called by the orchestrator
#---------------------------------------------------------------------------

def execute_ai_action(db: Session, decision: AiDecision) -> AiActionResult:
    """
    Dispatch the AI decision to the appropriate tool function.
    Falls back to a no-op result for `NONE` (clarification responses).
    """
    tool = _TOOL_MAP.get(decision.action)
    if tool is None:
        # action == NONE: the assistant replied in plain text, no DB change.
        return AiActionResult(
            action=AiActionType.NONE,
            status="clarification_needed",
            summary="No task action was taken.",
        )
    return tool(db, decision)
