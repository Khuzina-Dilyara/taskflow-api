from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Role = Literal["operator", "admin"]
Status = Literal["open", "in_progress", "done"]
Priority = Literal["low", "medium", "high"]

COLOR_PATTERN = r"^#[0-9a-fA-F]{6}$"


class _Input(BaseModel):
    """Тело запроса: лишние поля (id, created_at и прочее) отклоняются."""

    model_config = ConfigDict(extra="forbid")


class _Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(_Input):
    email: EmailStr = Field(max_length=255)
    display_name: str = Field(min_length=1, max_length=255)
    role: Role = "operator"


class UserUpdate(_Input):
    email: EmailStr | None = Field(default=None, max_length=255)
    display_name: str | None = Field(default=None, min_length=1, max_length=255)
    role: Role | None = None


class UserRead(_Output):
    id: int
    email: EmailStr
    display_name: str
    role: Role
    created_at: datetime


class ProjectCreate(_Input):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None


class ProjectUpdate(_Input):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None


class ProjectRead(_Output):
    id: int
    name: str
    description: str | None
    created_at: datetime


class LabelCreate(_Input):
    name: str = Field(min_length=1, max_length=64)
    color: str = Field(default="#6b7280", pattern=COLOR_PATTERN)


class LabelUpdate(_Input):
    name: str | None = Field(default=None, min_length=1, max_length=64)
    color: str | None = Field(default=None, pattern=COLOR_PATTERN)


class LabelRead(_Output):
    id: int
    name: str
    color: str


class TaskCreate(_Input):
    project_id: int
    assignee_id: int | None = None
    label_id: int | None = None
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Status = "open"
    priority: Priority = "medium"


class TaskUpdate(_Input):
    project_id: int | None = None
    assignee_id: int | None = None
    label_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: Status | None = None
    priority: Priority | None = None


class TaskRead(_Output):
    id: int
    project_id: int
    assignee_id: int | None
    label_id: int | None
    title: str
    description: str | None
    status: Status
    priority: Priority
    created_at: datetime
    updated_at: datetime


class CommentCreate(_Input):
    task_id: int
    author_id: int
    body: str = Field(min_length=1)

    @field_validator("body")
    @classmethod
    def strip_body(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("body must not be blank")
        return value


class CommentUpdate(_Input):
    body: str | None = Field(default=None, min_length=1)

    @field_validator("body")
    @classmethod
    def strip_body(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("body must not be blank")
        return value


class CommentRead(_Output):
    id: int
    task_id: int
    author_id: int
    body: str
    created_at: datetime
