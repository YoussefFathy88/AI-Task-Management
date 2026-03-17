from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, Literal

TaskStatus = Literal["todo", "doing", "done"]

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: TaskStatus = "todo"
    priority: int = Field(default=3, ge=1, le=5)

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[TaskStatus] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)

class TaskOut(TaskCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
