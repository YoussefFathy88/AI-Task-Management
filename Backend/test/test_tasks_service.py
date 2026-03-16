# backend/tests/test_tasks_service.py
from app.schemas.task import TaskCreate
from app.services.tasks_service import create_task, get_task

# testing service layer
def test_create_task_persists_in_db(db_session):
    payload = TaskCreate(
        title="Write tests",
        description="first pytest service test",
        priority=3,
    )

    task = create_task(db_session, payload)

    assert task.id is not None
    assert task.title == "Write tests"
    assert task.priority == 3

def test_get_task_returns_existing_task(db_session):

    payload = TaskCreate(
        title="Test task",
        description="testing get",
        priority=2,
    )

    created = create_task(db_session, payload)

    fetched = get_task(db_session, created.id)

    assert fetched.id == created.id
    assert fetched.title == "Test task"

# Testing None cases too.
def test_get_task_returns_none_when_missing(db_session):
    result = get_task(db_session, 999)
    assert result is None