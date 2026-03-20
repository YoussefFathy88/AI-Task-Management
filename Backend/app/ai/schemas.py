from enum import Enum

from pydantic import BaseModel, Field, model_validator

from app.schemas.task import TaskOut, TaskStatus


class AiActionType(str, Enum):
    CREATE_TASK = "create_task"
    LIST_TASKS = "list_tasks"
    UPDATE_TASK_STATUS = "update_task_status"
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


class TaskStatusUpdatePayload(BaseModel):
    task_id: int | None = Field(default=None, ge=1)
    task_title: str | None = Field(default=None, min_length=1, max_length=120)
    task_reference: str | None = Field(default=None, min_length=1, max_length=120)
    status: TaskStatus

    @model_validator(mode="after")
    def validate_task_reference(self) -> "TaskStatusUpdatePayload":
        # Ensure every update request includes enough identifying information
        # for the backend to resolve which task should be changed.
        if self.task_id is None and not self.task_title and not self.task_reference:
            raise ValueError("At least one task reference field is required.")
        return self


class AiDecision(BaseModel):
    assistant_message: str = Field(
        description="Short assistant response shown to the user after the action runs."
    )
    action: AiActionType
    create_task: TaskCreatePayload | None = None
    list_tasks: TaskListFilterPayload | None = None
    update_task_status: TaskStatusUpdatePayload | None = None
    complete_task: TaskStatusUpdatePayload | None = None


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
