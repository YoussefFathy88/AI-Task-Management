from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.task import TaskOut, TaskStatus


class AiActionType(str, Enum):
    CREATE_TASK = "create_task"
    LIST_TASKS = "list_tasks"
    COMPLETE_TASK = "complete_task"
    NONE = "none"


class TaskCreatePayload(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    status: TaskStatus = "todo"
    priority: int = Field(default=3, ge=1, le=5)


class TaskListFilterPayload(BaseModel):
    status: TaskStatus | None = None
    min_priority: int | None = Field(default=None, ge=1, le=5)
    title_query: str | None = None


class CompleteTaskPayload(BaseModel):
    task_reference: str = Field(min_length=1, max_length=120)


class AiDecision(BaseModel):
    assistant_message: str = Field(
        description="Short assistant response shown to the user after the action runs."
    )
    action: AiActionType
    create_task: TaskCreatePayload | None = None
    list_tasks: TaskListFilterPayload | None = None
    complete_task: CompleteTaskPayload | None = None


class AiChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class AiActionResult(BaseModel):
    action: AiActionType
    status: str
    summary: str
    created_task: TaskOut | None = None
    updated_task: TaskOut | None = None
    tasks: list[TaskOut] = Field(default_factory=list)


class AiChatResponse(BaseModel):
    assistant_message: str
    result: AiActionResult
