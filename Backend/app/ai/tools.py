from sqlalchemy.orm import Session

from app.ai.schemas import AiActionResult, AiActionType, AiDecision
from app.models.user import User
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.services import tasks_service


def _filter_tasks_for_ai(tasks, min_priority: int | None, title_query: str | None):
    filtered = tasks
    if min_priority is not None:
        filtered = [task for task in filtered if task.priority >= min_priority]
    if title_query:
        needle = title_query.casefold()
        filtered = [task for task in filtered if needle in task.title.casefold()]
    return filtered


def _to_task_out(task) -> TaskOut:
    return TaskOut.model_validate(task)


def _to_task_out_list(tasks) -> list[TaskOut]:
    return [TaskOut.model_validate(task) for task in tasks]


def execute_ai_action(db: Session, current_user: User, decision: AiDecision) -> AiActionResult:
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

    if decision.action == AiActionType.COMPLETE_TASK:
        if decision.complete_task is None:
            return AiActionResult(
                action=decision.action,
                status="failed",
                summary="The assistant could not determine which task to complete.",
            )

        task = tasks_service.find_task_for_owner_by_reference(
            db,
            owner_id=current_user.id,
            reference=decision.complete_task.task_reference,
        )
        if task is None:
            return AiActionResult(
                action=decision.action,
                status="not_found",
                summary="No matching task was found for that request.",
            )

        updated = tasks_service.update_task(db, task, TaskUpdate(status="done"))
        return AiActionResult(
            action=decision.action,
            status="completed",
            summary=f'Task "{updated.title}" marked as done.',
            updated_task=_to_task_out(updated),
        )

    return AiActionResult(
        action=AiActionType.NONE,
        status="clarification_needed",
        summary="No task action was taken.",
    )
