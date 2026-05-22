"""
AI Schemas
==========
These Pydantic models serve two purposes:

1. They define the *structured output* shape that OpenAI must return.
   The model is instructed to fill exactly one action field at a time,
   so the backend can act on it without any string parsing.

2. They describe the API request / response contracts for the /ai/chat route.
"""

from enum import Enum

from pydantic import BaseModel, Field, model_validator

from app.schemas.task import TaskOut, TaskStatus


# ---------------------------------------------------------------------------
# Action type — what the AI decided to do
# ---------------------------------------------------------------------------

class AiActionType(str, Enum):
    CREATE_TASK = "create_task"
    LIST_TASKS  = "list_tasks"
    UPDATE_TASK = "update_task"   # covers title, description, priority, status
    DELETE_TASK = "delete_task"
    NONE        = "none"          # no task action; assistant replied in plain text


# ---------------------------------------------------------------------------
# Per-action payloads — one per action type
# ---------------------------------------------------------------------------

class TaskCreatePayload(BaseModel):
    """Fields the AI extracts when creating a new task."""
    title:       str         = Field(min_length=1, max_length=120)
    description: str | None  = Field(default=None, max_length=1000)
    status:      TaskStatus  = "todo"
    priority:    int         = Field(default=3, ge=1, le=5)


class TaskListFilterPayload(BaseModel):
    """Optional filters for listing tasks."""
    status:      TaskStatus | None = None
    min_priority: int | None       = Field(default=None, ge=1, le=5)
    title_query: str | None        = None


class TaskUpdatePayload(BaseModel):
    """
    Reference fields identify *which* task to change.
    Update fields carry the new values (all optional — only set ones apply).
    """
    # --- task reference (at least one required) ---
    task_id:        int | None = Field(default=None, ge=1)
    task_title:     str | None = Field(default=None, min_length=1, max_length=120)
    task_reference: str | None = Field(default=None, min_length=1, max_length=120)

    # --- fields to update ---
    title:       str | None      = Field(default=None, min_length=1, max_length=120)
    description: str | None      = Field(default=None, max_length=1000)
    status:      TaskStatus | None = None
    priority:    int | None      = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def require_task_reference(self) -> "TaskUpdatePayload":
        if self.task_id is None and not self.task_title and not self.task_reference:
            raise ValueError("Provide task_id, task_title, or task_reference to identify the task.")
        return self

    @model_validator(mode="after")
    def require_at_least_one_update(self) -> "TaskUpdatePayload":
        update_fields = (self.title, self.description, self.status, self.priority)
        if all(f is None for f in update_fields):
            raise ValueError("Provide at least one field to update.")
        return self


class TaskDeletePayload(BaseModel):
    """Reference fields that identify the task to delete."""
    task_id:        int | None = Field(default=None, ge=1)
    task_title:     str | None = Field(default=None, min_length=1, max_length=120)
    task_reference: str | None = Field(default=None, min_length=1, max_length=120)

    @model_validator(mode="after")
    def require_task_reference(self) -> "TaskDeletePayload":
        if self.task_id is None and not self.task_title and not self.task_reference:
            raise ValueError("Provide task_id, task_title, or task_reference to identify the task.")
        return self


# ---------------------------------------------------------------------------
# The top-level structured output the AI returns for every chat message
# ---------------------------------------------------------------------------

class AiDecision(BaseModel):
    """
    The single object OpenAI returns for every user message.

    - `action` tells the backend which operation to run.
    - `assistant_message` is shown to the user as the chat reply.
    - Only the payload field that matches `action` will be populated.
    """
    assistant_message: str           = Field(
        description="Short conversational reply shown to the user after the action runs."
    )
    action:      AiActionType
    create_task: TaskCreatePayload   | None = None
    list_tasks:  TaskListFilterPayload | None = None
    update_task: TaskUpdatePayload   | None = None
    delete_task: TaskDeletePayload   | None = None


# ---------------------------------------------------------------------------
# HTTP request / response models for the /ai/chat endpoint
# ---------------------------------------------------------------------------

class AiChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class AiActionResult(BaseModel):
    """What actually happened after the AI decision was executed."""
    action:        AiActionType
    status:        str   # "completed" | "failed" | "ambiguous" | "not_found" | "clarification_needed"
    summary:       str
    created_task:  TaskOut | None       = None
    updated_task:  TaskOut | None       = None
    deleted_task:  TaskOut | None       = None
    tasks:         list[TaskOut]        = Field(default_factory=list)


class AiChatResponse(BaseModel):
    assistant_message: str
    result:            AiActionResult
