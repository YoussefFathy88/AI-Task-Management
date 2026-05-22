from app.schemas.task import TaskCreate, TaskUpdate
from app.services import tasks_service


def test_create_task_persists_in_db(db_session):
    payload = TaskCreate(title="Write tests", description="first pytest service test", priority=3)
    task = tasks_service.create_task(db_session, payload)

    assert task.id is not None
    assert task.title == "Write tests"
    assert task.priority == 3


def test_get_task_returns_existing_task(db_session):
    created = tasks_service.create_task(db_session, TaskCreate(title="Test task", priority=2))
    fetched = tasks_service.get_task(db_session, created.id)

    assert fetched is not None
    assert fetched.id == created.id
    assert fetched.title == "Test task"


def test_get_task_returns_none_when_missing(db_session):
    result = tasks_service.get_task(db_session, 999)
    assert result is None


def test_update_task_changes_fields(db_session):
    task = tasks_service.create_task(db_session, TaskCreate(title="Old title", priority=2))
    updated = tasks_service.update_task(db_session, task, TaskUpdate(title="New title", status="done"))

    assert updated.title == "New title"
    assert updated.status == "done"


def test_delete_task_removes_it(db_session):
    task = tasks_service.create_task(db_session, TaskCreate(title="To be deleted", priority=1))
    task_id = task.id
    tasks_service.delete_task(db_session, task)

    assert tasks_service.get_task(db_session, task_id) is None


def test_list_tasks_with_status_filter(db_session):
    tasks_service.create_task(db_session, TaskCreate(title="Todo task", status="todo", priority=3))
    tasks_service.create_task(db_session, TaskCreate(title="Done task", status="done", priority=3))

    todo_tasks = tasks_service.list_tasks(db_session, status="todo")
    assert all(t.status == "todo" for t in todo_tasks)


def test_resolve_task_by_id(db_session):
    task = tasks_service.create_task(db_session, TaskCreate(title="Resolve me", priority=3))
    result = tasks_service.resolve_task(db_session, task_id=task.id)

    assert result.status == "resolved"
    assert result.task is not None
    assert result.task.id == task.id


def test_resolve_task_by_title(db_session):
    tasks_service.create_task(db_session, TaskCreate(title="Fix login bug", priority=4))
    result = tasks_service.resolve_task(db_session, task_title="fix login bug")

    assert result.status == "resolved"
    assert result.task is not None
    assert "login" in result.task.title.lower()
