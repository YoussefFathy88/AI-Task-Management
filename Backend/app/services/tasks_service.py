from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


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
    normalized_reference = reference.strip().casefold()
    if not normalized_reference:
        return None

    tasks = list_tasks(db, owner_id=owner_id, limit=100, offset=0)
    exact_match = next(
        (task for task in tasks if task.title.casefold() == normalized_reference),
        None,
    )
    if exact_match is not None:
        return exact_match

    contains_match = next(
        (task for task in tasks if normalized_reference in task.title.casefold()),
        None,
    )
    return contains_match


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
