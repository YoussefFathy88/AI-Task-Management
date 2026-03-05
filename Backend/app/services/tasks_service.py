from sqlalchemy.orm import Session
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate

def create_task(db: Session, payload: TaskCreate) -> Task:
    task = Task(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

from sqlalchemy.orm import Session
from app.models.task import Task

def list_tasks(
    db: Session,
    status: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Task]:
    q = db.query(Task)
    if status:
        q = q.filter(Task.status == status)

    return (
        q.order_by(Task.id.desc())
         .limit(limit)
         .offset(offset)
         .all()
    )

def get_task(db: Session, task_id: int) -> Task | None:
    return db.get(Task, task_id)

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