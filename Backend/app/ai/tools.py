from sqlalchemy.orm import Session

from app.ai.schemas import AiActionResult, AiActionType, AiDecision
from app.models.user import User
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.services import tasks_service


def _filter_tasks_for_ai(tasks, min_priority: int | None, title_query: str | None):
    # Apply extra in-memory filtering after the DB query so the AI can express
    # lightweight list conditions without expanding the task service API.
    filtered = tasks
    if min_priority is not None:
        filtered = [task for task in filtered if task.priority >= min_priority]
    if title_query:
        needle = title_query.casefold()
        filtered = [task for task in filtered if needle in task.title.casefold()]
    return filtered


def _to_task_out(task) -> TaskOut:
    # Normalize ORM objects into the API schema the frontend already expects.
    return TaskOut.model_validate(task)


def _to_task_out_list(tasks) -> list[TaskOut]:
    # Convert a list of ORM task objects into serializable response models.
    return [TaskOut.model_validate(task) for task in tasks]


def _humanize_status(status: str) -> str:
    # Translate internal status values into wording that reads naturally in chat.
    return {
        "todo": "to do",
        "doing": "in progress",
        "done": "done",
    }.get(status, status)


def _format_match_list(tasks: list[TaskOut]) -> str:
    # Summarize ambiguous matches so the assistant can ask for clarification.
    return ", ".join(f'#{task.id} "{task.title}"' for task in tasks[:3])


def execute_ai_action(db: Session, current_user: User, decision: AiDecision) -> AiActionResult:
    # Map the validated AI decision onto the real task domain service while
    # keeping ownership rules and response shapes consistent.
    if decision.action == AiActionType.CREATE_TASK:
        if decision.create_task is None:
            return AiActionResult(
                action=decision.action,
                status="failed",
                summary="The assistant could not build a valid task payload.",
            )

        task = tasks_service.create_task(
            db,
            TaskCreate(**decision.create_task.model_dump()),
            owner_id=current_user.id,
        )
        return AiActionResult(
            action=decision.action,
            status="completed",
            summary=f'Task "{task.title}" created successfully.',
            created_task=_to_task_out(task),
        )

    if decision.action == AiActionType.LIST_TASKS:
        filters = decision.list_tasks
        tasks = tasks_service.list_tasks(
            db,
            owner_id=current_user.id,
            status=filters.status if filters else None,
            limit=50,
            offset=0,
        )
        filtered = _filter_tasks_for_ai(
            tasks,
            min_priority=filters.min_priority if filters else None,
            title_query=filters.title_query if filters else None,
        )
        return AiActionResult(
            action=decision.action,
            status="completed",
            summary=f"Found {len(filtered)} matching task(s).",
            tasks=_to_task_out_list(filtered),
        )

    if decision.action in {AiActionType.UPDATE_TASK_STATUS, AiActionType.COMPLETE_TASK}:
        payload = decision.update_task_status
        if payload is None and decision.complete_task is not None:
            payload = decision.complete_task.model_copy(update={"status": "done"})

        if payload is None:
            return AiActionResult(
                action=decision.action,
                status="failed",
                summary="The assistant could not determine which task to update.",
            )

        resolution = tasks_service.resolve_task_for_owner(
            db,
            owner_id=current_user.id,
            task_id=payload.task_id,
            task_title=payload.task_title,
            reference=payload.task_reference,
        )
        if resolution.status == "ambiguous":
            matches = _to_task_out_list(resolution.matches)
            return AiActionResult(
                action=decision.action,
                status="ambiguous",
                summary=f"Multiple matching tasks were found: {_format_match_list(matches)}.",
                tasks=matches,
            )

        if resolution.task is None:
            return AiActionResult(
                action=decision.action,
                status="not_found",
                summary="No matching task was found for that request.",
            )

        updated = tasks_service.update_task(db, resolution.task, TaskUpdate(status=payload.status))
        return AiActionResult(
            action=AiActionType.UPDATE_TASK_STATUS,
            status="completed",
            summary=f'Task "{updated.title}" marked as {_humanize_status(updated.status)}.',
            updated_task=_to_task_out(updated),
        )

    return AiActionResult(
        action=AiActionType.NONE,
        status="clarification_needed",
        summary="No task action was taken.",
    )
