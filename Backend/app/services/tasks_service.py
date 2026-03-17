import re
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


@dataclass
class TaskResolutionResult:
    task: Task | None
    matches: list[Task]
    status: str


def _normalize_task_text(value: str) -> str:
    normalized = value.casefold().strip()
    normalized = normalized.strip("\"'`()[]{}.,:;!?")
    normalized = normalized.replace("&", " and ")
    normalized = normalized.replace("-", " ")
    normalized = re.sub(r"[^a-z0-9\s#]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def _candidate_references(reference: str | None, task_title: str | None) -> list[str]:
    candidates: list[str] = []
    for raw_value in (task_title, reference):
        if not raw_value:
            continue

        normalized = _normalize_task_text(raw_value)
        if normalized:
            candidates.append(normalized)

        stripped = re.sub(r"^task\s+#?\s*", "", normalized).strip()
        if stripped and stripped != normalized:
            candidates.append(stripped)

    # Preserve order while removing duplicates.
    return list(dict.fromkeys(candidates))


def _extract_candidate_ids(task_id: int | None, reference: str | None, task_title: str | None) -> list[int]:
    ids: list[int] = []
    if task_id is not None:
        ids.append(task_id)

    for raw_value in (reference, task_title):
        if not raw_value:
            continue

        for match in re.findall(r"(?:^|(?<=\s)|#)(\d+)(?=$|\s)", raw_value):
            ids.append(int(match))

        for match in re.findall(r"\btask\s*#?\s*(\d+)\b", raw_value, flags=re.IGNORECASE):
            ids.append(int(match))

    return list(dict.fromkeys(ids))


def create_task(db: Session, payload: TaskCreate, owner_id: int) -> Task:
    task = Task(**payload.model_dump(), owner_id=owner_id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks(
    db: Session,
    owner_id: int,
    status: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Task]:
    q = db.query(Task).filter(Task.owner_id == owner_id)
    if status:
        q = q.filter(Task.status == status)

    return q.order_by(Task.id.desc()).limit(limit).offset(offset).all()


def get_task_for_owner(db: Session, task_id: int, owner_id: int) -> Task | None:
    return (
        db.query(Task)
        .filter(Task.id == task_id, Task.owner_id == owner_id)
        .first()
    )


def find_task_for_owner_by_reference(db: Session, owner_id: int, reference: str) -> Task | None:
    result = resolve_task_for_owner(
        db,
        owner_id=owner_id,
        reference=reference,
    )
    return result.task


def resolve_task_for_owner(
    db: Session,
    owner_id: int,
    task_id: int | None = None,
    task_title: str | None = None,
    reference: str | None = None,
) -> TaskResolutionResult:
    candidate_ids = _extract_candidate_ids(task_id, reference, task_title)
    for candidate_id in candidate_ids:
        task = get_task_for_owner(db, candidate_id, owner_id)
        if task is not None:
            return TaskResolutionResult(task=task, matches=[task], status="resolved")

    tasks = (
        db.query(Task)
        .filter(Task.owner_id == owner_id)
        .order_by(Task.id.desc())
        .all()
    )
    candidates = _candidate_references(reference, task_title)
    if not candidates:
        return TaskResolutionResult(task=None, matches=[], status="not_found")

    normalized_titles = {
        task.id: _normalize_task_text(task.title)
        for task in tasks
    }

    exact_matches: list[Task] = []
    for candidate in candidates:
        current_matches = [
            task for task in tasks if normalized_titles[task.id] == candidate
        ]
        if len(current_matches) == 1:
            return TaskResolutionResult(task=current_matches[0], matches=current_matches, status="resolved")
        if current_matches:
            exact_matches.extend(current_matches)

    if exact_matches:
        deduped = list({task.id: task for task in exact_matches}.values())
        return TaskResolutionResult(task=None, matches=deduped, status="ambiguous")

    partial_matches: list[Task] = []
    for candidate in candidates:
        if len(candidate) < 3:
            continue

        current_matches = [
            task
            for task in tasks
            if candidate in normalized_titles[task.id] or normalized_titles[task.id] in candidate
        ]
        if len(current_matches) == 1:
            return TaskResolutionResult(task=current_matches[0], matches=current_matches, status="resolved")
        if current_matches:
            partial_matches.extend(current_matches)

    if partial_matches:
        deduped = list({task.id: task for task in partial_matches}.values())
        return TaskResolutionResult(task=None, matches=deduped, status="ambiguous")

    return TaskResolutionResult(task=None, matches=[], status="not_found")


def update_task(db: Session, task: Task, payload: TaskUpdate) -> Task:
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(task, k, v)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
