from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"

class TaskBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: int = Field(..., ge=1, le=5)

class TaskCreate(TaskBase):
    pass

class Task(TaskBase):
    id: int
    owner_id: int

class TaskStatusUpdate(BaseModel):
    status: TaskStatus

class User(BaseModel):
    id: int
    role: str

class WSMessage(BaseModel):
    type: str
    text: Optional[str] = None
    room_id: Optional[str] = None
    username: Optional[str] = None
    detail: Optional[str] = None